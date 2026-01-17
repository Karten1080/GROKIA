#!/usr/bin/env python3
"""
Grok Terminal Pro - Application Desktop
Point d'entrée principal

Lancez cette application avec: python main.py
Ou créez un exécutable avec: python build.py
"""

import sys
import os

# Ajouter le dossier racine au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.ui import run_app

if __name__ == "__main__":
    run_app()
