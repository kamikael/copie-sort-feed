"""
Modèles de données pour l'analyseur Instagram.

Ce module définit les structures de données utilisées dans l'application.
La classe Video représente une vidéo Instagram avec toutes ses métadonnées.

Auteur: Instagram Analyzer
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Video:
    """
    Représente une vidéo Instagram avec ses statistiques.
    
    Utilise @dataclass pour générer automatiquement __init__, __repr__, etc.
    Cela rend le code plus propre et plus facile à maintenir.
    
    Attributes:
        url: Lien direct vers la vidéo Instagram
        views: Nombre de vues de la vidéo
        likes: Nombre de likes
        comments: Nombre de commentaires
        date: Date de publication
        description: Légende/description de la vidéo (optionnel)
        duration: Durée en secondes (optionnel, pour extension future)
    """
    url: str
    views: int
    likes: int
    comments: int
    date: datetime
    description: Optional[str] = None
    duration: Optional[int] = None  # En secondes, pour extension future
    
    def to_dict(self) -> dict:
        """
        Convertit la vidéo en dictionnaire pour l'export CSV.
        
        Returns:
            dict: Dictionnaire avec toutes les données de la vidéo
        """
        return {
            "url": self.url,
            "views": self.views,
            "likes": self.likes,
            "comments": self.comments,
            "date": self.date.strftime("%Y-%m-%d %H:%M:%S"),
            "description": self.description or "",
            "duration": self.duration or ""
        }
    
    def __str__(self) -> str:
        """Représentation lisible de la vidéo."""
        return f"Video({self.views} vues, {self.likes} likes) - {self.url}"
