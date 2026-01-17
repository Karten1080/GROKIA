#!/usr/bin/env python3
"""
Script de compilation pour créer l'exécutable .exe
Utilise PyInstaller pour packager l'application

Usage:
    python build.py
"""

import subprocess
import sys
import os
import shutil
from pathlib import Path

# Configuration
APP_NAME = "GrokTerminalPro"
MAIN_SCRIPT = "main.py"
ICON_PATH = None  # Mettre le chemin vers une icône .ico si disponible

def check_dependencies():
    """Vérifie que PyInstaller est installé."""
    try:
        import PyInstaller
        print("✓ PyInstaller trouvé")
        return True
    except ImportError:
        print("✗ PyInstaller non trouvé. Installation...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        return True

def clean_build_folders():
    """Nettoie les dossiers de build précédents."""
    folders = ["build", "dist", f"{APP_NAME}.spec"]
    for folder in folders:
        path = Path(folder)
        if path.exists():
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            print(f"✓ Nettoyé: {folder}")

def create_executable():
    """Crée l'exécutable avec PyInstaller."""
    print("\n📦 Création de l'exécutable...")
    
    # Commande PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", APP_NAME,
        "--onefile",           # Un seul fichier .exe
        "--windowed",          # Pas de console Windows
        "--noconfirm",         # Pas de confirmation
        "--clean",             # Nettoyer le cache
        # Ajouter les données
        "--add-data", f"app{os.pathsep}app",
        "--add-data", f"data{os.pathsep}data",
        # Imports cachés nécessaires
        "--hidden-import", "customtkinter",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "yfinance",
        "--hidden-import", "pandas",
        "--hidden-import", "pytz",
        # Collecter les packages complets
        "--collect-all", "customtkinter",
        "--collect-all", "yfinance",
    ]
    
    # Ajouter l'icône si disponible
    if ICON_PATH and Path(ICON_PATH).exists():
        cmd.extend(["--icon", ICON_PATH])
    
    # Script principal
    cmd.append(MAIN_SCRIPT)
    
    print(f"Commande: {' '.join(cmd)}")
    print("\n⏳ Compilation en cours (cela peut prendre quelques minutes)...\n")
    
    result = subprocess.run(cmd, capture_output=False)
    
    if result.returncode == 0:
        exe_path = Path("dist") / f"{APP_NAME}.exe"
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"\n✅ SUCCÈS! Exécutable créé:")
            print(f"   📁 {exe_path.absolute()}")
            print(f"   📊 Taille: {size_mb:.1f} MB")
            return True
    
    print("\n❌ Erreur lors de la création de l'exécutable")
    return False

def create_spec_file():
    """Crée un fichier .spec personnalisé pour plus de contrôle."""
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-
# Fichier de configuration PyInstaller pour {APP_NAME}

import os
from pathlib import Path

block_cipher = None

# Chemins
ROOT = Path(SPECPATH)
APP_DIR = ROOT / "app"
DATA_DIR = ROOT / "data"

a = Analysis(
    ['{MAIN_SCRIPT}'],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(APP_DIR), 'app'),
        (str(DATA_DIR), 'data'),
    ],
    hiddenimports=[
        'customtkinter',
        'PIL',
        'PIL._tkinter_finder',
        'yfinance',
        'pandas',
        'pandas._libs.tslibs.timedeltas',
        'pandas._libs.tslibs.nattype',
        'pandas._libs.tslibs.np_datetime',
        'pytz',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='{APP_NAME}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Pas de fenêtre console
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
'''
    
    spec_path = Path(f"{APP_NAME}.spec")
    spec_path.write_text(spec_content, encoding='utf-8')
    print(f"✓ Fichier spec créé: {spec_path}")
    return spec_path

def main():
    """Point d'entrée principal."""
    print("=" * 60)
    print(f"  🚀 Build {APP_NAME}")
    print("=" * 60)
    
    # Vérifier qu'on est dans le bon dossier
    if not Path(MAIN_SCRIPT).exists():
        print(f"❌ Erreur: {MAIN_SCRIPT} non trouvé!")
        print("   Assurez-vous d'exécuter ce script depuis le dossier racine du projet.")
        sys.exit(1)
    
    # Étapes de build
    print("\n📋 Étape 1: Vérification des dépendances")
    check_dependencies()
    
    print("\n📋 Étape 2: Nettoyage des builds précédents")
    clean_build_folders()
    
    print("\n📋 Étape 3: Création de l'exécutable")
    success = create_executable()
    
    if success:
        print("\n" + "=" * 60)
        print("  ✅ BUILD TERMINÉ AVEC SUCCÈS!")
        print("=" * 60)
        print(f"\n  L'exécutable se trouve dans: dist/{APP_NAME}.exe")
        print("  Vous pouvez le copier n'importe où et l'exécuter!")
        print("\n  💡 Conseil: Copiez aussi le dossier 'data' à côté de l'exe")
        print("     si vous voulez modifier la liste des tickers.\n")
    else:
        print("\n" + "=" * 60)
        print("  ❌ ÉCHEC DU BUILD")
        print("=" * 60)
        sys.exit(1)

if __name__ == "__main__":
    main()
