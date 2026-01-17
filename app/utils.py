"""
Utilitaires pour l'application Grok Terminal Pro
"""

from datetime import datetime
import pytz
from typing import Tuple


def get_market_status() -> Tuple[bool, str, float, str]:
    """
    Détermine le statut du marché américain (NYSE).
    
    Returns:
        Tuple (is_open, message, progress_percent, color)
    """
    # Fuseau horaire de New York
    ny_tz = pytz.timezone('America/New_York')
    now = datetime.now(ny_tz)
    
    day = now.weekday()  # 0=Lundi, 6=Dimanche
    hour = now.hour
    minute = now.minute
    total_minutes = hour * 60 + minute
    
    open_minutes = 9 * 60 + 30   # 9h30
    close_minutes = 16 * 60      # 16h00
    total_trading_minutes = close_minutes - open_minutes
    
    # Week-end
    if day >= 5:  # Samedi ou Dimanche
        return False, "Marché fermé (Week-end)", 100, "#f59e0b"
    
    # Avant ouverture
    if total_minutes < open_minutes:
        diff = open_minutes - total_minutes
        h = diff // 60
        m = diff % 60
        return False, f"Pré-ouverture. Ouvre dans {h}h {m}m", 0, "#f59e0b"
    
    # Après fermeture
    if total_minutes >= close_minutes:
        return False, "Marché fermé. Réouverture demain 9h30", 100, "#f59e0b"
    
    # Marché ouvert
    diff = close_minutes - total_minutes
    h = diff // 60
    m = diff % 60
    progress = ((total_minutes - open_minutes) / total_trading_minutes) * 100
    return True, f"Marché ouvert. Ferme dans {h}h {m}m", progress, "#10b981"


def format_number(value, decimals: int = 2) -> str:
    """Formate un nombre avec séparateurs de milliers."""
    if value is None:
        return "-"
    try:
        if isinstance(value, float):
            return f"{value:,.{decimals}f}"
        return f"{value:,}"
    except (ValueError, TypeError):
        return str(value)


def format_currency(value) -> str:
    """Formate une valeur en devise."""
    if value is None:
        return "-"
    try:
        if value >= 1e12:
            return f"{value/1e12:.2f}T$"
        if value >= 1e9:
            return f"{value/1e9:.2f}B$"
        if value >= 1e6:
            return f"{value/1e6:.2f}M$"
        return f"{value:,.0f}$"
    except (ValueError, TypeError):
        return str(value)


def format_percent(value) -> str:
    """Formate une valeur en pourcentage."""
    if value is None:
        return "-"
    try:
        sign = "+" if value > 0 else ""
        return f"{sign}{value:.2f}%"
    except (ValueError, TypeError):
        return str(value)


def get_score_color(score: int) -> Tuple[str, str]:
    """
    Retourne les couleurs pour un score donné.
    
    Returns:
        Tuple (couleur_texte, couleur_fond)
    """
    if score >= 9:
        return "#10b981", "#1a3a2e"  # Vert
    elif score >= 8:
        return "#34d399", "#1e3d32"  # Vert clair
    elif score >= 7:
        return "#fbbf24", "#3d3520"  # Jaune
    elif score >= 5:
        return "#f59e0b", "#3d2f1a"  # Orange
    else:
        return "#ef4444", "#3d1f1f"  # Rouge


def get_change_color(change: float) -> str:
    """Retourne la couleur pour un changement de prix."""
    if change > 0:
        return "#10b981"  # Vert
    elif change < 0:
        return "#ef4444"  # Rouge
    else:
        return "#9ca3af"  # Gris
