"""
Module d'export des données vers Excel.

Ce module gère la génération du fichier Excel final
contenant les statistiques des vidéos filtrées.

Auteur: Instagram Analyzer
"""

from typing import List, Optional
from pathlib import Path
from datetime import datetime

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    raise ImportError(
        "La bibliothèque 'openpyxl' est requise. "
        "Installez-la avec: pip install openpyxl"
    )

from models import Video
from utils import logger


def export_to_excel(
    videos: List[Video],
    output_file: str = "instagram_videos.xlsx",
    columns: Optional[List[str]] = None
) -> bool:
    """
    Exporte une liste de vidéos vers un fichier Excel.
    
    Args:
        videos: Liste de vidéos à exporter
        output_file: Chemin du fichier Excel de sortie
        columns: Liste des colonnes à inclure (None = toutes)
    
    Returns:
        True si l'export réussit, False sinon
    
    Example:
        >>> success = export_to_excel(videos, "output.xlsx", ["url", "views", "likes"])
        >>> if success:
        ...     print("Export réussi!")
    """
    if not videos:
        logger.warning("Aucune vidéo à exporter")
        return False
    
    # Colonnes par défaut
    default_columns = ["url", "views", "likes", "comments", "date", "description"]
    export_columns = columns if columns else default_columns
    
    # Mapping des noms de colonnes en français pour l'en-tête
    column_headers = {
        "url": "URL",
        "views": "Vues",
        "likes": "Likes",
        "comments": "Commentaires",
        "date": "Date de publication",
        "description": "Description"
    }
    
    try:
        # Création du répertoire parent si nécessaire
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Créer un nouveau classeur Excel
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Vidéos Instagram"
        
        # Styles pour l'en-tête
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_alignment = Alignment(horizontal="center", vertical="center")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Écrire l'en-tête
        for col_idx, col_name in enumerate(export_columns, start=1):
            cell = sheet.cell(row=1, column=col_idx)
            cell.value = column_headers.get(col_name, col_name)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = border
        
        # Écrire les données
        for row_idx, video in enumerate(videos, start=2):
            video_dict = video.to_dict()
            
            for col_idx, col_name in enumerate(export_columns, start=1):
                cell = sheet.cell(row=row_idx, column=col_idx)
                value = video_dict.get(col_name, "")
                
                # Formatage spécial pour la date
                if col_name == "date" and isinstance(value, datetime):
                    cell.value = value.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    cell.value = value
                
                # Alignement des nombres à droite
                if col_name in ["views", "likes", "comments"]:
                    cell.alignment = Alignment(horizontal="right")
                
                cell.border = border
        
        # Ajuster automatiquement la largeur des colonnes
        for col_idx, col_name in enumerate(export_columns, start=1):
            column_letter = get_column_letter(col_idx)
            
            # Définir des largeurs optimales selon le type de colonne
            if col_name == "url":
                sheet.column_dimensions[column_letter].width = 50
            elif col_name == "description":
                sheet.column_dimensions[column_letter].width = 60
            elif col_name == "date":
                sheet.column_dimensions[column_letter].width = 20
            elif col_name in ["views", "likes", "comments"]:
                sheet.column_dimensions[column_letter].width = 15
            else:
                sheet.column_dimensions[column_letter].width = 12
        
        # Figer la première ligne (en-tête)
        sheet.freeze_panes = "A2"
        
        # Sauvegarder le fichier
        workbook.save(output_file)
        
        logger.info(f"Export réussi: {len(videos)} vidéos → {output_file}")
        return True
        
    except IOError as e:
        logger.error(f"Erreur d'écriture du fichier: {e}")
        return False
    except Exception as e:
        logger.error(f"Erreur inattendue lors de l'export: {e}")
        return False


def generate_summary(videos: List[Video]) -> str:
    """
    Génère un résumé statistique des vidéos.
    
    Utile pour afficher un aperçu dans le terminal
    avant l'export Excel.
    
    Args:
        videos: Liste de vidéos à résumer
    
    Returns:
        Chaîne formatée avec les statistiques
    """
    if not videos:
        return "Aucune vidéo à résumer"
    
    total_views = sum(v.views for v in videos)
    total_likes = sum(v.likes for v in videos)
    total_comments = sum(v.comments for v in videos)
    
    avg_views = total_views / len(videos)
    avg_likes = total_likes / len(videos)
    avg_comments = total_comments / len(videos)
    
    max_views_video = max(videos, key=lambda v: v.views)
    max_likes_video = max(videos, key=lambda v: v.likes)
    
    summary = f"""
╔══════════════════════════════════════════════════════════════╗
║                    RÉSUMÉ DE L'ANALYSE                       ║
╠══════════════════════════════════════════════════════════════╣
║  Nombre de vidéos analysées: {len(videos):<30} ║
╠══════════════════════════════════════════════════════════════╣
║  VUES                                                        ║
║  - Total:     {total_views:>15,}                              ║
║  - Moyenne:   {avg_views:>15,.0f}                              ║
║  - Max:       {max_views_video.views:>15,} ({max_views_video.url[-30:]})
╠══════════════════════════════════════════════════════════════╣
║  LIKES                                                       ║
║  - Total:     {total_likes:>15,}                              ║
║  - Moyenne:   {avg_likes:>15,.0f}                              ║
╠══════════════════════════════════════════════════════════════╣
║  COMMENTAIRES                                                ║
║  - Total:     {total_comments:>15,}                           ║
║  - Moyenne:   {avg_comments:>15,.0f}                           ║
╚══════════════════════════════════════════════════════════════╝
"""
    return summary