"""
Configuration de l'analyseur Instagram.

Ce module centralise tous les paramètres configurables de l'application.
Modifiez ces valeurs pour personnaliser l'analyse sans toucher au code.

Auteur: Instagram Analyzer
"""

# ===== CONFIGURATION DU COMPTE =====
# Nom d'utilisateur Instagram à analyser (sans le @)
USERNAME = "jellognv"
# Nombre maximum de vidéos à récupérer
MAX_VIDEOS = 80

# ===== FILTRES =====
# Dictionnaire de filtres à appliquer sur les vidéos
# Clés possibles : min_views, max_views, min_likes, max_likes, min_comments, max_comments
FILTERS = {
    "min_views": 100000,      # Minimum de vues requis
    # "max_views": 1000000, # Maximum de vues (décommenter si besoin)
     #"min_likes": 1000,     # Minimum de likes
}

# ===== RÈGLES DE TRI =====
# Configuration du tri des résultats
SORT_RULES = {
    "key": "views",     # Critère de tri : "views", "likes", "comments", "date"
    "reverse": True,    # True = décroissant (plus grand en premier)
    "top_n": None,        # Nombre de vidéos à garder après tri (None = toutes)
}

# ===== EXPORT =====
# Nom du fichier CSV de sortie
OUTPUT_FILE = "instagram_videos_analysis.xlsx"

# Colonnes à inclure dans le CSV
EXCEL_COLUMNS = ["url", "views", "likes", "comments", "date", "description"]
