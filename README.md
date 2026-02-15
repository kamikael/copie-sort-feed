# Analyseur de Vidéos Instagram

Application Python pour analyser les vidéos publiques d'un créateur Instagram.

## 📁 Structure du projet

```
instagram_analyzer/
├── main.py          # Point d'entrée principal
├── config.py        # Configuration (username, filtres, tri)
├── scraper.py       # Récupération des vidéos Instagram
├── filters.py       # Filtrage et tri des vidéos
├── exporter.py      # Export CSV
├── models.py        # Classe Video
├── utils.py         # Fonctions utilitaires
├── requirements.txt # Dépendances Python
└── README.md        # Documentation
```

## 🚀 Installation

1. Créez un environnement virtuel (recommandé) :
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

2. Installez les dépendances :
```bash
pip install -r requirements.txt
```

## ⚙️ Configuration

Modifiez `config.py` selon vos besoins :

```python
USERNAME = "nom_du_createur"  # Sans le @
MAX_VIDEOS = 50               # Nombre max de vidéos

FILTERS = {
    "min_views": 1000,        # Minimum de vues
}

SORT_RULES = {
    "key": "views",           # Tri par vues
    "reverse": True,          # Décroissant
    "top_n": 10,              # Top 10 seulement
}
```

## ▶️ Exécution

```bash
python main.py
```

## 📊 Résultat

Un fichier CSV est généré avec les colonnes :
- URL de la vidéo
- Nombre de vues
- Nombre de likes
- Nombre de commentaires
- Date de publication
- Description

## ⚠️ Note importante

Le module `scraper.py` contient actuellement une **simulation**.
Pour une utilisation réelle, vous devez implémenter votre propre
méthode de récupération des données :

- **API Instagram Graph** (officielle, nécessite compte Business)
- **Bibliothèque instaloader** (`pip install instaloader`)
- **Services tiers** (Apify, RapidAPI)

## 📝 Licence

Usage personnel et éducatif uniquement.
Respectez les conditions d'utilisation d'Instagram.
