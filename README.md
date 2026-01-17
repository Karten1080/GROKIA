# 📊 Grok Terminal Pro

Application desktop de surveillance de marché et d'analyse financière.

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-green.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)

## ✨ Fonctionnalités

- 📈 **Scan de marché en temps réel** - Récupère les données de Yahoo Finance
- 🎯 **Scores d'analyse IA** - Évaluation prédéfinie des actions
- 🌙 **Interface moderne Dark Mode** - Design professionnel avec CustomTkinter
- ⏰ **Statut du marché** - Affichage en temps réel de l'état du NYSE
- 📊 **Données financières** - P/E, dividendes, capitalisation, historique
- 💻 **Application portable** - Compilable en .exe standalone

## 🚀 Installation

### Prérequis
- Python 3.9 ou supérieur
- pip (gestionnaire de packages Python)

### Installation des dépendances

```bash
# Cloner ou télécharger le projet
cd GrokRevolutApp

# Installer les dépendances
pip install -r requirements.txt
```

## 💻 Utilisation

### Lancer l'application

```bash
python main.py
```

### Créer l'exécutable (.exe)

```bash
python build.py
```

L'exécutable sera créé dans le dossier `dist/GrokTerminalPro.exe`.

## 📁 Structure du projet

```
GrokRevolutApp/
├── main.py              # Point d'entrée principal
├── build.py             # Script de compilation en .exe
├── requirements.txt     # Dépendances Python
├── README.md           # Documentation
├── app/                # Code source de l'application
│   ├── __init__.py
│   ├── config.py       # Configuration et constantes
│   ├── scanner.py      # Module de scan Yahoo Finance
│   ├── ui.py           # Interface graphique CustomTkinter
│   └── utils.py        # Fonctions utilitaires
├── data/               # Données
│   └── revolut_list.csv  # Liste des tickers à analyser
└── dist/               # Exécutable compilé (après build)
    └── GrokTerminalPro.exe
```

## ⚙️ Configuration

### Modifier la liste des actions

Éditez le fichier `data/revolut_list.csv` :

```csv
Ticker
AAPL
MSFT
GOOGL
TSLA
```

### Personnaliser les scores

Modifiez le dictionnaire `STOCK_SCORES` dans `app/config.py` pour ajouter vos propres analyses.

## 🎨 Captures d'écran

L'application présente :
- Une barre de statut du marché avec progression en temps réel
- Des cartes d'actions avec prix, variation et score
- Une fenêtre de détail avec graphiques et analyses

## 🔧 Dépannage

### L'application ne démarre pas
```bash
# Vérifier que toutes les dépendances sont installées
pip install -r requirements.txt --force-reinstall
```

### Erreur "No module named 'app'"
Assurez-vous de lancer `python main.py` depuis le dossier racine du projet.

### Les données ne se chargent pas
- Vérifiez votre connexion Internet
- Yahoo Finance peut temporairement bloquer les requêtes trop fréquentes

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 🙏 Crédits

- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Interface graphique moderne
- [yfinance](https://github.com/ranaroussi/yfinance) - Données financières Yahoo
- [PyInstaller](https://pyinstaller.org/) - Création d'exécutables

---

**Développé avec ❤️ pour les investisseurs**
