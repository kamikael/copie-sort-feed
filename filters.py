"""
Module de filtrage et tri des vidéos.

Ce module applique les filtres et règles de tri définis dans config.py.
Il permet de réduire la liste des vidéos selon différents critères.

Auteur: Instagram Analyzer
"""

from typing import List, Dict, Any, Optional, Callable
from models import Video
from utils import logger


def apply_filters(videos: List[Video], filters: Dict[str, Any]) -> List[Video]:
    """
    Applique les filtres sur une liste de vidéos.
    
    Filtres supportés :
    - min_views / max_views : Filtrer par nombre de vues
    - min_likes / max_likes : Filtrer par nombre de likes
    - min_comments / max_comments : Filtrer par nombre de commentaires
    
    Args:
        videos: Liste de vidéos à filtrer
        filters: Dictionnaire de filtres {critère: valeur}
    
    Returns:
        Liste de vidéos filtrées
    
    Example:
        >>> filtered = apply_filters(videos, {"min_views": 1000, "max_likes": 50000})
    """
    if not filters:
        logger.info("Aucun filtre appliqué")
        return videos
    
    filtered = videos.copy()
    initial_count = len(filtered)
    
    # Définition des règles de filtrage
    filter_rules: Dict[str, Callable[[Video], bool]] = {
        "min_views": lambda v: v.views >= filters.get("min_views", 0),
        "max_views": lambda v: v.views <= filters.get("max_views", float("inf")),
        "min_likes": lambda v: v.likes >= filters.get("min_likes", 0),
        "max_likes": lambda v: v.likes <= filters.get("max_likes", float("inf")),
        "min_comments": lambda v: v.comments >= filters.get("min_comments", 0),
        "max_comments": lambda v: v.comments <= filters.get("max_comments", float("inf")),
    }
    
    # Application de chaque filtre actif
    for filter_name, filter_value in filters.items():
        if filter_name in filter_rules:
            filtered = [v for v in filtered if filter_rules[filter_name](v)]
            logger.debug(f"Filtre {filter_name}={filter_value}: {len(filtered)} vidéos restantes")
    
    logger.info(f"Filtres appliqués: {initial_count} → {len(filtered)} vidéos")
    return filtered


def apply_sort(
    videos: List[Video],
    sort_key: str = "views",
    reverse: bool = True,
    top_n: Optional[int] = None
) -> List[Video]:
    """
    Trie une liste de vidéos selon un critère.
    
    Args:
        videos: Liste de vidéos à trier
        sort_key: Attribut de tri ("views", "likes", "comments", "date")
        reverse: True pour tri décroissant, False pour croissant
        top_n: Nombre de vidéos à garder (None = toutes)
    
    Returns:
        Liste de vidéos triées
    
    Example:
        >>> sorted_videos = apply_sort(videos, "likes", reverse=True, top_n=10)
    """
    if not videos:
        return []
    
    # Mapping des clés de tri vers les attributs Video
    sort_keys = {
        "views": lambda v: v.views,
        "likes": lambda v: v.likes,
        "comments": lambda v: v.comments,
        "date": lambda v: v.date,
    }
    
    # Vérification de la clé de tri
    if sort_key not in sort_keys:
        logger.warning(f"Clé de tri invalide '{sort_key}', utilisation de 'views'")
        sort_key = "views"
    
    # Tri de la liste
    sorted_videos = sorted(videos, key=sort_keys[sort_key], reverse=reverse)
    
    # Limitation du nombre de résultats
    if top_n is not None and top_n > 0:
        sorted_videos = sorted_videos[:top_n]
        logger.info(f"Top {top_n} vidéos sélectionnées (tri par {sort_key})")
    else:
        logger.info(f"Vidéos triées par {sort_key} ({'décroissant' if reverse else 'croissant'})")
    
    return sorted_videos


def filter_and_sort(
    videos: List[Video],
    filters: Dict[str, Any],
    sort_rules: Dict[str, Any]
) -> List[Video]:
    """
    Applique filtres ET tri en une seule fonction.
    
    C'est la fonction principale à utiliser depuis main.py.
    Elle combine apply_filters() et apply_sort().
    
    Args:
        videos: Liste de vidéos source
        filters: Dictionnaire de filtres
        sort_rules: Configuration de tri {"key": str, "reverse": bool, "top_n": int}
    
    Returns:
        Liste finale de vidéos filtrées et triées
    
    Example:
        >>> result = filter_and_sort(
        ...     videos,
        ...     filters={"min_views": 1000},
        ...     sort_rules={"key": "views", "reverse": True, "top_n": 10}
        ... )
    """
    # Étape 1 : Filtrage
    filtered = apply_filters(videos, filters)
    
    # Étape 2 : Tri
    sorted_videos = apply_sort(
        filtered,
        sort_key=sort_rules.get("key", "views"),
        reverse=sort_rules.get("reverse", True),
        top_n=sort_rules.get("top_n")
    )
    
    return sorted_videos
