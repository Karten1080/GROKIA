"""
Configuration de l'application Grok Terminal Pro
"""

import os
from pathlib import Path

# Chemins de l'application
APP_DIR = Path(__file__).parent
ROOT_DIR = APP_DIR.parent
DATA_DIR = ROOT_DIR / "data"

# Fichier CSV des tickers
TICKERS_FILE = DATA_DIR / "revolut_list.csv"

# Liste de tickers par défaut si le fichier n'existe pas
DEFAULT_TICKERS = ["UNH", "LMT", "RTX", "CVS", "ABBV", "AMT", "NEE", "SHW", "CME", "ICE"]

# Configuration de l'interface
WINDOW_TITLE = "Grok Terminal Pro"
WINDOW_SIZE = "1400x900"
MIN_WIDTH = 1100
MIN_HEIGHT = 700

# Thème de couleurs (Dark Mode Pro)
COLORS = {
    "bg_app": "#0a0e17",
    "bg_secondary": "#111827",
    "bg_card": "#1a1f2e",
    "bg_card_hover": "#252d3d",
    "border": "#2d3748",
    "text_primary": "#f9fafb",
    "text_secondary": "#9ca3af",
    "text_muted": "#6b7280",
    "accent_blue": "#3b82f6",
    "accent_green": "#10b981",
    "accent_red": "#ef4444",
    "accent_orange": "#f59e0b",
    "accent_purple": "#8b5cf6",
}

# Scores et analyses prédéfinis (pour la démo)
STOCK_SCORES = {
    "UNH": {"score": 10, "analysis": "Titan de la santé - UnitedHealth domine l'assurance maladie US avec Optum, une machine à cash diversifiée dans les services de santé."},
    "LMT": {"score": 9, "analysis": "Défense Elite - Lockheed Martin est le leader mondial de l'aérospatiale et défense avec des contrats gouvernementaux massifs et stables."},
    "RTX": {"score": 8, "analysis": "Aéro-Défense - Raytheon combine moteurs d'avions (Pratt & Whitney) et systèmes de défense. Carnet de commandes colossal."},
    "CVS": {"score": 7, "analysis": "Santé intégrée - CVS Health combine pharmacies, assurance (Aetna) et cliniques. Transformation vers les soins de santé intégrés."},
    "ABBV": {"score": 8, "analysis": "Pharma Value - AbbVie post-Humira se diversifie avec Skyrizi et Rinvoq. Dividende aristocrate généreux."},
    "AMT": {"score": 9, "analysis": "Tours 5G - American Tower possède 220k+ tours télécom mondiales. Infrastructure critique pour la connectivité mobile."},
    "NEE": {"score": 8, "analysis": "Énergie Propre - NextEra Energy est le plus grand producteur mondial d'énergie éolienne et solaire. Leader de la transition énergétique."},
    "SHW": {"score": 9, "analysis": "Peinture Premium - Sherwin-Williams domine le marché de la peinture pro. Pricing power exceptionnel et récurrence."},
    "CME": {"score": 9, "analysis": "Bourse des dérivés - CME Group opère les plus grands marchés de futures au monde. Monopole naturel très rentable."},
    "ICE": {"score": 8, "analysis": "Infrastructure Financière - Intercontinental Exchange possède NYSE et des plateformes de données. Revenus récurrents élevés."},
}

# === CRITÈRES DE SCORING VALUE AUTOMATIQUE ===
# Ces critères sont utilisés par Grok pour évaluer automatiquement chaque action

VALUE_CRITERIA = {
    # PEG Ratio - Prix vs Croissance
    "peg": {
        "excellent": 1.0,      # < 1 = Sous-évalué (+3 points)
        "good": 1.5,           # 1-1.5 = Fair value (+1 point)
        "bad": 1.5,            # > 1.5 = Trop cher (-1 point)
    },
    # ROE - Rentabilité des capitaux propres
    "roe": {
        "excellent": 20,       # > 20% = Excellent (+2 points)
        "good": 15,            # > 15% = Bon (+1 point)
    },
    # Free Cash Flow
    "fcf": {
        "positive": True,      # FCF positif = +1 point
    },
    # Dette
    "debt_to_equity": {
        "low": 0.5,            # < 0.5 = Faible dette (+1 point)
        "high": 1.5,           # > 1.5 = Trop de dette (-1 point)
    },
    # Prix bradé (discount from 52w high)
    "discount": {
        "very_cheap": 30,      # > 30% = Très bradé (+2 points)
        "cheap": 20,           # > 20% = Bradé (+1 point)
    },
    # Marge bénéficiaire
    "profit_margin": {
        "excellent": 20,       # > 20% = Excellent (+1 point)
        "good": 10,            # > 10% = Bon (+0.5 point)
    },
    # Dividende
    "dividend": {
        "good": 2.0,           # > 2% = Bon dividende (+1 point)
    },
    # Croissance des bénéfices
    "earnings_growth": {
        "positive": 0,         # > 0% = Croissance (+1 point)
    },
}

# Configuration du logging
LOG_FILE = ROOT_DIR / "app.log"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
