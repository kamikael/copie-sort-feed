"""
Fonctions utilitaires pour l'analyseur Instagram.

Ce module contient des fonctions réutilisables dans toute l'application :
- Gestion des logs
- Conversion de dates
- Formatage de nombres
- Autres helpers

Auteur: Instagram Analyzer
"""

import logging
from datetime import datetime
from typing import Optional

# Configuration du logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    Crée un logger configuré pour un module.
    
    Args:
        name: Nom du module (généralement __name__)
        level: Niveau de log (DEBUG, INFO, WARNING, ERROR)
    
    Returns:
        Logger configuré
    """
    log = logging.getLogger(name)
    log.setLevel(level)
    return log


def parse_instagram_date(date_string: str) -> Optional[datetime]:
    """
    Convertit une chaîne de date Instagram en objet datetime.
    
    Instagram peut utiliser différents formats de date.
    Cette fonction essaie plusieurs formats courants.
    
    Args:
        date_string: Date au format texte
    
    Returns:
        datetime ou None si la conversion échoue
    """
    formats = [
        "%Y-%m-%dT%H:%M:%S.%fZ",  # ISO format avec microsecondes
        "%Y-%m-%dT%H:%M:%SZ",     # ISO format sans microsecondes
        "%Y-%m-%d %H:%M:%S",      # Format standard
        "%Y-%m-%d",               # Date seule
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
    
    logger.warning(f"Impossible de parser la date: {date_string}")
    return None


def format_number(number: int) -> str:
    """
    Formate un grand nombre pour l'affichage (ex: 1.2M, 45K).
    
    Args:
        number: Nombre à formater
    
    Returns:
        Chaîne formatée
    """
    if number >= 1_000_000:
        return f"{number / 1_000_000:.1f}M"
    elif number >= 1_000:
        return f"{number / 1_000:.1f}K"
    return str(number)


def clean_text(text: str, max_length: int = 100) -> str:
    """
    Nettoie un texte pour l'export CSV (retire retours à la ligne, limite longueur).
    
    Args:
        text: Texte à nettoyer
        max_length: Longueur maximale (tronque si dépassé)
    
    Returns:
        Texte nettoyé
    """
    if not text:
        return ""
    
    # Remplace les retours à la ligne par des espaces
    cleaned = text.replace("\n", " ").replace("\r", " ")
    
    # Supprime les espaces multiples
    cleaned = " ".join(cleaned.split())
    
    # Tronque si nécessaire
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length - 3] + "..."
    
    return cleaned


def validate_username(username: str) -> bool:
    """
    Vérifie qu'un nom d'utilisateur Instagram est valide.
    
    Règles Instagram :
    - 1 à 30 caractères
    - Lettres, chiffres, points et underscores uniquement
    
    Args:
        username: Nom d'utilisateur à valider
    
    Returns:
        True si valide, False sinon
    """
    import re
    
    if not username or len(username) > 30:
        return False
    
    pattern = r'^[a-zA-Z0-9._]+$'
    return bool(re.match(pattern, username))
