#!/usr/bin/env python3
"""
Point d'entrée principal de l'analyseur Instagram.

Ce script orchestre l'ensemble du processus :
1. Chargement de la configuration
2. Scraping des vidéos
3. Filtrage et tri
4. Export Excel

Usage:
    python main.py

Auteur: Instagram Analyzer
"""

import sys
from datetime import datetime

# Import des modules locaux
import config
from scraper import scrape_instagram_videos
from filters import filter_and_sort
from exporter import export_to_excel, generate_summary
from utils import logger, validate_username


def main() -> int:
    """
    Fonction principale qui orchestre l'analyse.
    
    Returns:
        0 si succès, 1 si erreur
    """
    print("=" * 60)
    print("       ANALYSEUR DE VIDÉOS INSTAGRAM")
    print("=" * 60)
    print()
    
    # ===== ÉTAPE 1 : Validation de la configuration =====
    logger.info("Chargement de la configuration...")
    
    username = config.USERNAME
    max_videos = config.MAX_VIDEOS
    filters = config.FILTERS
    sort_rules = config.SORT_RULES
    output_file = config.OUTPUT_FILE
    
    # Validation du username
    if not validate_username(username):
        logger.error(f"Username invalide: '{username}'")
        print("Veuillez configurer un username valide dans config.py")
        return 1
    
    print(f"Compte cible: @{username}")
    print(f"Vidéos max: {max_videos}")
    print(f"Filtres: {filters}")
    print(f"Tri: {sort_rules}")
    print()
    
    # ===== ÉTAPE 2 : Scraping des vidéos =====
    logger.info("Démarrage du scraping...")
    
    try:
        videos = scrape_instagram_videos(username, max_videos)
    except Exception as e:
        logger.error(f"Erreur lors du scraping: {e}")
        return 1
    
    if not videos:
        logger.warning("Aucune vidéo récupérée")
        print("Aucune vidéo trouvée pour ce compte.")
        return 0
    
    print(f"✓ {len(videos)} vidéos récupérées")
    print()
    
    # ===== ÉTAPE 3 : Filtrage et tri =====
    logger.info("Application des filtres et du tri...")
    
    filtered_videos = filter_and_sort(videos, filters, sort_rules)
    
    if not filtered_videos:
        logger.warning("Aucune vidéo ne correspond aux filtres")
        print("Aucune vidéo ne correspond aux critères de filtrage.")
        return 0
    
    print(f"✓ {len(filtered_videos)} vidéos après filtrage")
    print()
    
    # ===== ÉTAPE 4 : Affichage du résumé =====
    summary = generate_summary(filtered_videos)
    print(summary)
    
    # ===== ÉTAPE 5 : Export Excel =====
    logger.info("Export vers Excel...")
    
    success = export_to_excel(
        filtered_videos,
        output_file,
        config.EXCEL_COLUMNS
    )
    
    if success:
        print(f"✓ Données exportées vers: {output_file}")
        print()
        print("=" * 60)
        print("       ANALYSE TERMINÉE AVEC SUCCÈS")
        print("=" * 60)
        return 0
    else:
        logger.error("Échec de l'export Excel")
        return 1


if __name__ == "__main__":
    """
    Point d'entrée du script.
    
    Exécute la fonction main() et retourne le code de sortie approprié.
    Code 0 = succès, Code 1 = erreur
    """
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nInterruption utilisateur (Ctrl+C)")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Erreur fatale: {e}")
        sys.exit(1)