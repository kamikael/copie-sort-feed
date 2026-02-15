"""
Module de scraping pour récupérer UNIQUEMENT les Reels Instagram.

ATTENTION : Ce module utilise des techniques de scraping web.
Instagram peut bloquer les requêtes excessives.
Utilisez de manière responsable et respectez les conditions d'utilisation.

Auteur: Instagram Analyzer
Version: 2.0 - Reels Only
"""

import os
import time
import random
from typing import List, Optional
from datetime import datetime
from pathlib import Path
# from dotenv import load_dotenv
# load_dotenv()
try:
    import instaloader
except ImportError:
    raise ImportError(
        "La bibliothèque 'instaloader' est requise. "
        "Installez-la avec: pip install instaloader"
    )

from models import Video
from utils import logger, parse_instagram_date, clean_text


class InstagramScraper:
    """
    Classe pour récupérer les Reels publics d'un compte Instagram.
    
    Cette implémentation cible spécifiquement l'onglet "Réels" du profil,
    excluant les posts vidéo classiques, IGTV et carrousels.
    """
    
    BASE_URL = "https://www.instagram.com"
    SESSION_FILE = "instagram_session"
    
    def __init__(self, username: str):
        """
        Initialise le scraper pour un compte Instagram.
        
        Args:
            username: Nom d'utilisateur Instagram (sans le @)
        """
        self.username = username
        
        user_agent = os.getenv(
            "IG_USER_AGENT",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        self.loader = instaloader.Instaloader(
            download_videos=False,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False,
            compress_json=False,
            quiet=True,
            user_agent=user_agent
        )
        
        logger.debug(f"User-Agent utilisé: {user_agent[:50]}...")
        self._setup_session()
    
    def _setup_session(self):
        """Configure la session Instagram pour éviter les erreurs 403."""
        session_loaded = False
        
        if self._load_existing_session():
            logger.info("Session Instagram chargée avec succès")
            session_loaded = True
        else:
            logger.info("Aucune session existante trouvée")
            
            if self._login_with_credentials():
                logger.info("Connexion Instagram réussie")
                time.sleep(random.uniform(90, 180))  # 1m30 à 3 min
                self._save_session()
                session_loaded = True
            else:
                logger.warning(
                    "Impossible de se connecter à Instagram. "
                    "Continuer en mode public (peut causer des erreurs 403)."
                )
        
        if session_loaded:
            logger.info("Scraping avec session authentifiée (moins de risques de blocage)")
        else:
            logger.warning("Scraping en mode public (risques de blocage accrus)")
    
    def _load_existing_session(self) -> bool:
        """Tente de charger une session Instagram existante."""
        try:
            ig_username = os.getenv("IG_USERNAME")
            if not ig_username:
                logger.debug("Variable IG_USERNAME non définie")
                return False
            
            session_file = Path(f"{self.SESSION_FILE}")
            if not session_file.exists():
                logger.debug(f"Fichier de session non trouvé: {session_file}")
                return False
            
            self.loader.load_session_from_file(ig_username, filename=self.SESSION_FILE)
            
            if self.loader.context.username:
                logger.info(f"Session chargée pour @{self.loader.context.username}")
                return True
            
            return False
        
        except FileNotFoundError:
            logger.debug("Fichier de session non trouvé")
            return False
        
        except Exception as e:
            logger.debug(f"Échec du chargement de la session: {e}")
            return False
    
    def _login_with_credentials(self) -> bool:
        """Tente de se connecter à Instagram avec les identifiants fournis."""
        try:
            ig_username = os.getenv("IG_USERNAME")
            ig_password = os.getenv("IG_PASSWORD")
            
            if not ig_username or not ig_password:
                logger.debug(
                    "Variables d'environnement IG_USERNAME et/ou IG_PASSWORD non définies."
                )
                return False
            
            logger.info(f"Tentative de connexion à Instagram avec @{ig_username}...")
            self.loader.login(ig_username, ig_password)
            
            if self.loader.context.username:
                logger.info(f"Connexion réussie en tant que @{self.loader.context.username}")
                return True
            
            return False
        
        except instaloader.exceptions.BadCredentialsException:
            logger.error("Identifiants Instagram invalides.")
            return False
        
        except instaloader.exceptions.TwoFactorAuthRequiredException:
            logger.error("Authentification à deux facteurs (2FA) requise.")
            return False
        
        except instaloader.exceptions.ConnectionException as e:
            logger.error(f"Erreur de connexion lors du login: {e}")
            return False
        
        except Exception as e:
            logger.error(f"Erreur inattendue lors du login: {e}")
            return False
    
    def _save_session(self):
        """Sauvegarde la session Instagram actuelle."""
        try:
            if not self.loader.context.username:
                logger.warning("Aucune session active à sauvegarder")
                return
            
            self.loader.save_session_to_file(filename=self.SESSION_FILE)
            logger.info(f"Session sauvegardée dans '{self.SESSION_FILE}'")
        
        except Exception as e:
            logger.warning(f"Impossible de sauvegarder la session: {e}")
    
    def _random_delay(self, min_seconds: float = 1.0, max_seconds: float = 3.0):
        """Ajoute un délai aléatoire pour éviter la détection."""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def _is_reel(self, post) -> bool:
        """
        Détermine si un post est un Reel de l'onglet Réels.
        
        Critères Instagram pour identifier un Reel :
        - post.is_video doit être True
        - post.typename doit être "GraphVideo" 
        - post.product_type doit être "clips"
        
        Args:
            post: Objet Post d'Instaloader
        
        Returns:
            True si c'est un Reel, False sinon
        """
        try:
            # Vérifie que c'est une vidéo
            if not post.is_video:
                return False
            
            # Le product_type "clips" identifie les Reels
            # Contrairement aux vidéos classiques (feed, igtv)
            if hasattr(post, 'product_type') and post.product_type == "clips":
                return True
            
            # Fallback : vérifier le typename si product_type n'est pas disponible
            # Les Reels ont typename = "GraphVideo" mais ce n'est pas suffisant seul
            if hasattr(post, 'typename') and post.typename == "GraphVideo":
                # Double vérification : les Reels n'ont généralement pas de title
                # (contrairement aux IGTV qui en ont un)
                if not hasattr(post, 'title') or not post.title:
                    return True
            
            return False
        
        except Exception as e:
            logger.debug(f"Erreur lors de la vérification du type de post: {e}")
            return False
    
    def fetch_videos(self, max_videos: int = 50) -> List[Video]:
        """
        Récupère UNIQUEMENT les Reels du compte Instagram.
        
        Cette méthode cible spécifiquement l'onglet "Réels" du profil,
        excluant les posts vidéo classiques, IGTV et carrousels.
        
        Args:
            max_videos: Nombre maximum de Reels à récupérer
        
        Returns:
            Liste d'objets Video contenant uniquement des Reels
        """
        logger.info(f"🎬 Récupération des REELS pour @{self.username}...")
        
        videos = []
        posts_examined = 0
        reels_found = 0
        skipped_posts = 0
        
        try:
            logger.info("⏳ Pause avant chargement du profil (anti-ban)")
            time.sleep(random.uniform(10, 20))

            profile = instaloader.Profile.from_username(
                self.loader.context, 
                self.username
            )
            
            if profile.is_private:
                logger.error(f"❌ Le compte @{self.username} est privé.")
                return videos
            
            logger.info(f"✅ Profil trouvé: {profile.full_name} (@{profile.username})")
            logger.info(f"📊 Posts totaux: {profile.mediacount}")
            logger.info(f"🎯 Mode: REELS ONLY (product_type='clips')")
            
            # Parcourt les posts du profil
            for post in profile.get_posts():
                posts_examined += 1
                # ⏳ micro-pause humaine
                self._random_delay(0.8, 1.5)
                
                # Arrêt si limite atteinte
                if reels_found >= max_videos:
                    logger.info(f"🎯 Limite de {max_videos} Reels atteinte")
                    break
                
                # FILTRE CRITIQUE : Ne garder QUE les Reels
                if not self._is_reel(post):
                    skipped_posts += 1
                    
                    # Log détaillé du type de contenu skip
                    post_type = "Carrousel" if post.typename == "GraphSidecar" else \
                                "Photo" if not post.is_video else \
                                "Vidéo feed/IGTV"
                    logger.debug(f"⏭️  Post {posts_examined} skip ({post_type})")
                    continue
                
                # C'est un Reel, on le traite
                try:
                    # URL au format Reel (pas /p/ mais /reel/)
                    post_url = f"https://www.instagram.com/reel/{post.shortcode}/"
                    
                    # Extraction des métriques
                    views = post.video_view_count if post.video_view_count else 0
                    likes = post.likes
                    comments = post.comments
                    date = post.date_utc
                    
                    description = ""
                    if post.caption:
                        description = clean_text(post.caption)
                    
                    # Création de l'objet Video
                    video = Video(
                        url=post_url,
                        views=views,
                        likes=likes,
                        comments=comments,
                        date=date,
                        description=description
                    )
                    
                    videos.append(video)
                    reels_found += 1
                    
                    logger.info(
                        f"✅ Reel {reels_found}/{max_videos} | "
                        f"{views:,} vues | {likes:,} likes | "
                        f"Posté: {date.strftime('%Y-%m-%d')}"
                    )
                    
                    # Délai anti-ban uniquement si on continue
                    if reels_found < max_videos:
                        self._random_delay(1.5, 3.0)
                
                except Exception as e:
                    logger.warning(f"⚠️  Erreur traitement Reel: {e}")
                    continue
            
            # Résumé final
            logger.info(f"\n{'='*60}")
            logger.info(f"📊 RÉSUMÉ DU SCRAPING")
            logger.info(f"{'='*60}")
            logger.info(f"Posts examinés     : {posts_examined}")
            logger.info(f"Reels récupérés    : {reels_found}")
            logger.info(f"Posts ignorés      : {skipped_posts}")
            logger.info(f"{'='*60}\n")
            
            if reels_found == 0:
                logger.warning(
                    "⚠️  Aucun Reel trouvé. Vérifiez que le compte a bien des Reels "
                    "dans l'onglet Réels."
                )
            
        except instaloader.exceptions.ProfileNotExistsException:
            logger.error(f"❌ Le compte @{self.username} n'existe pas.")
        
        except instaloader.exceptions.ConnectionException as e:
            logger.error(f"❌ Erreur de connexion à Instagram: {e}")
        
        except instaloader.exceptions.QueryReturnedNotFoundException:
            logger.error(f"❌ Le compte @{self.username} est introuvable.")
        
        except instaloader.exceptions.TooManyRequestsException:
            logger.error(
                "❌ Trop de requêtes (rate limit). "
                "Attendez 15-30 minutes avant de réessayer."
            )
        
        except Exception as e:
            logger.error(f"❌ Erreur inattendue: {e}")
        
        return videos
    
    def fetch_video_details(self, video_url: str) -> Optional[Video]:
        """
        Récupère les détails d'un Reel spécifique.
        
        Args:
            video_url: URL du Reel Instagram
        
        Returns:
            Objet Video ou None si échec
        """
        logger.info(f"Récupération des détails: {video_url}")
        
        try:
            shortcode = video_url.rstrip('/').split('/')[-1]
            post = instaloader.Post.from_shortcode(self.loader.context, shortcode)
            
            if not post.is_video:
                logger.warning("❌ L'URL ne correspond pas à une vidéo.")
                return None
            
            if not self._is_reel(post):
                logger.warning("⚠️  Cette vidéo n'est pas un Reel (IGTV ou vidéo feed)")
            
            video = Video(
                url=video_url,
                views=post.video_view_count if post.video_view_count else 0,
                likes=post.likes,
                comments=post.comments,
                date=post.date_utc,
                description=clean_text(post.caption) if post.caption else ""
            )
            
            return video
        
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération: {e}")
            return None


def scrape_instagram_videos(username: str, max_videos: int = 50) -> List[Video]:
    """
    Fonction wrapper pour scraper les Reels d'un compte Instagram.
    
    Args:
        username: Nom d'utilisateur Instagram
        max_videos: Nombre maximum de Reels
    
    Returns:
        Liste d'objets Video (Reels uniquement)
    
    Example:
        >>> reels = scrape_instagram_videos("creator_name", max_videos=30)
        >>> print(f"Récupéré {len(reels)} Reels")
    """
    scraper = InstagramScraper(username)
    return scraper.fetch_videos(max_videos)