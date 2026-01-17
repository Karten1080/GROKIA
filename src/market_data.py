import yfinance as yf
import pandas as pd

def get_financial_fundamentals(ticker: str):
    """
    Récupère les données fondamentales pour une action donnée.
    Retourne None si l'action n'est pas trouvée ou manque de données critiques.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        # On filtre : Il nous faut au moins le ratio P/E et le secteur
        if 'trailingPE' not in info or info['trailingPE'] is None:
            return None
        
        return {
            "symbol": ticker,
            "name": info.get("longName", ticker),
            "sector": info.get('sector', 'Unknown'),
            "pe_ratio": round(info['trailingPE'], 2),
            "beta": info.get('beta', 1.0), # Volatilité
            "dividend_yield": info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0,
            "profit_margins": info.get('profitMargins', 0)
        }
    except Exception as e:
        print(f"Erreur lors de la répucération pour {ticker}: {e}")
        return None
    
def load_tickers(csv_path: str):
    """Charge la liste des tickers depuis le fichier CSV"""
    df = pd.read_csv(csv_path)
    return df['Ticker'].tolist()