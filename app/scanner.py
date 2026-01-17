"""
Module de scan du marché - Récupération des données financières via yfinance
Avec scoring automatique Value Investing par Grok AI
"""

import yfinance as yf
import pandas as pd
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from .config import TICKERS_FILE, DEFAULT_TICKERS, STOCK_SCORES, VALUE_CRITERIA

logger = logging.getLogger(__name__)


def load_tickers() -> List[str]:
    """Charge la liste des tickers depuis le fichier CSV ou retourne les défauts."""
    try:
        if TICKERS_FILE.exists():
            df = pd.read_csv(TICKERS_FILE)
            tickers = df['Ticker'].tolist()
            logger.info(f"Chargé {len(tickers)} tickers depuis {TICKERS_FILE}")
            return tickers
    except Exception as e:
        logger.error(f"Erreur lecture CSV: {e}")
    
    logger.info("Utilisation des tickers par défaut")
    return DEFAULT_TICKERS


def clean_financial_number(num) -> int:
    """Nettoie et convertit les nombres financiers."""
    if pd.isna(num) or num is None:
        return 0
    try:
        return int(num)
    except (ValueError, TypeError):
        return 0


def format_market_cap(mcap: int) -> str:
    """Formate la capitalisation boursière."""
    if mcap >= 1e12:
        return f"{mcap/1e12:.2f} T$"
    elif mcap >= 1e9:
        return f"{mcap/1e9:.2f} B$"
    elif mcap >= 1e6:
        return f"{mcap/1e6:.2f} M$"
    else:
        return f"{mcap:,.0f} $"


def calculate_value_score(data: Dict) -> Tuple[int, str, List[str]]:
    """
    Calcule automatiquement un score Value basé sur les critères Grok.
    
    Returns:
        Tuple[score (0-10), analyse générée, liste des points positifs/négatifs]
    """
    score = 5  # Score de base
    reasons = []
    positives = []
    negatives = []
    
    # === PEG RATIO ===
    peg = data.get("peg_ratio", 0)
    if peg > 0:
        if peg < VALUE_CRITERIA["peg"]["excellent"]:
            score += 3
            positives.append(f"PEG {peg:.2f} < 1 = SOUS-ÉVALUÉ 🎯")
        elif peg <= VALUE_CRITERIA["peg"]["good"]:
            score += 1
            positives.append(f"PEG {peg:.2f} = Fair value")
        elif peg > VALUE_CRITERIA["peg"]["bad"]:
            score -= 1
            negatives.append(f"PEG {peg:.2f} > 1.5 = Trop cher ⚠️")
    
    # === ROE (Rentabilité des capitaux) ===
    roe = data.get("roe", 0)
    if roe >= VALUE_CRITERIA["roe"]["excellent"]:
        score += 2
        positives.append(f"ROE {roe:.1f}% = Rentabilité exceptionnelle 🏆")
    elif roe >= VALUE_CRITERIA["roe"]["good"]:
        score += 1
        positives.append(f"ROE {roe:.1f}% = Bonne rentabilité")
    elif roe < 10 and roe > 0:
        negatives.append(f"ROE {roe:.1f}% = Rentabilité faible")
    
    # === FREE CASH FLOW ===
    fcf = data.get("free_cash_flow_raw", 0)
    if fcf > 0:
        score += 1
        positives.append(f"Free Cash Flow positif 💸")
    elif fcf < 0:
        score -= 1
        negatives.append(f"Free Cash Flow négatif ⚠️")
    
    # === DETTE ===
    total_debt = data.get("total_debt_raw", 0)
    total_cash = data.get("total_cash_raw", 0)
    mcap = data.get("market_cap_raw", 1)
    
    if mcap > 0:
        debt_ratio = total_debt / mcap if mcap else 0
        if debt_ratio < 0.3:
            score += 1
            positives.append(f"Faible endettement (dette/cap < 30%)")
        elif debt_ratio > 0.7:
            score -= 1
            negatives.append(f"Endettement élevé (dette/cap > 70%) ⚠️")
    
    # Cash > Dette = Trésor de guerre
    if total_cash > total_debt:
        score += 1
        positives.append(f"Plus de cash que de dette 🏧")
    
    # === PRIX BRADÉ ===
    discount = data.get("discount_from_high", 0)
    if discount >= VALUE_CRITERIA["discount"]["very_cheap"]:
        score += 2
        positives.append(f"-{discount:.0f}% vs 52w high = TRÈS BRADÉ 🔥")
    elif discount >= VALUE_CRITERIA["discount"]["cheap"]:
        score += 1
        positives.append(f"-{discount:.0f}% vs 52w high = Bradé 💰")
    
    # === MARGE BÉNÉFICIAIRE ===
    margin = data.get("profit_margin", 0)
    if margin >= VALUE_CRITERIA["profit_margin"]["excellent"]:
        score += 1
        positives.append(f"Marge nette {margin:.0f}% = Excellent 💎")
    elif margin >= VALUE_CRITERIA["profit_margin"]["good"]:
        positives.append(f"Marge nette {margin:.0f}% = Correct")
    elif margin < 5 and margin > 0:
        negatives.append(f"Marge nette faible ({margin:.0f}%)")
    
    # === DIVIDENDE ===
    div = data.get("dividend_yield", 0)
    if div >= VALUE_CRITERIA["dividend"]["good"]:
        score += 1
        positives.append(f"Dividende {div:.2f}% 💵")
    
    # === CROISSANCE ===
    growth = data.get("earnings_growth", 0)
    if growth > VALUE_CRITERIA["earnings_growth"]["positive"]:
        score += 1
        positives.append(f"Croissance bénéfices +{growth:.0f}% 📈")
    elif growth < -10:
        score -= 1
        negatives.append(f"Bénéfices en baisse {growth:.0f}% 📉")
    
    # Limiter le score entre 1 et 10
    score = max(1, min(10, score))
    
    # Générer l'analyse automatique
    if score >= 9:
        verdict = "🏆 EXCELLENT - Action value exceptionnelle!"
    elif score >= 7:
        verdict = "✅ BON - Bonne opportunité value"
    elif score >= 5:
        verdict = "⚖️ NEUTRE - À surveiller"
    elif score >= 3:
        verdict = "⚠️ ATTENTION - Plusieurs signaux négatifs"
    else:
        verdict = "❌ ÉVITER - Trop de risques"
    
    # Construire l'analyse
    analysis_parts = [verdict]
    if positives:
        analysis_parts.append("Points forts: " + ", ".join(positives[:3]))
    if negatives:
        analysis_parts.append("Points faibles: " + ", ".join(negatives[:2]))
    
    analysis = " | ".join(analysis_parts)
    
    return score, analysis, positives + negatives


def get_stock_data(symbol: str) -> Optional[Dict]:
    """
    Récupère les données d'une action spécifique.
    Retourne None si les données critiques sont manquantes.
    """
    try:
        logger.debug(f"Analyse de {symbol}...")
        stock = yf.Ticker(symbol)
        info = stock.info
        
        # Vérification que nous avons des données valides
        if not info or 'currentPrice' not in info:
            # Essayer avec regularMarketPrice
            price = info.get('regularMarketPrice', info.get('previousClose', 0))
            if not price:
                logger.warning(f"{symbol}: Pas de prix trouvé. Ignoré.")
                return None
        else:
            price = info.get('currentPrice', 0)
        
        prev_close = info.get('regularMarketPreviousClose', info.get('previousClose', price))
        change = ((price - prev_close) / prev_close) * 100 if prev_close else 0.0
        
        # Récupération des données financières historiques
        chart_data = []
        try:
            financials = stock.financials
            if financials is not None and not financials.empty:
                years = financials.columns[::-1]  # Ordre chronologique
                for date in list(years)[:4]:  # 4 dernières années
                    try:
                        rev = clean_financial_number(
                            financials.loc['Total Revenue', date] if 'Total Revenue' in financials.index else 0
                        )
                        net = clean_financial_number(
                            financials.loc['Net Income', date] if 'Net Income' in financials.index else 0
                        )
                        margin = round((net / rev) * 100, 2) if rev > 0 else 0
                        
                        chart_data.append({
                            "year": str(date.year),
                            "revenue": rev,
                            "net_income": net,
                            "net_margin": margin
                        })
                    except Exception as e:
                        logger.debug(f"Erreur parsing année {date} pour {symbol}: {e}")
        except Exception as e:
            logger.debug(f"Pas de données financières pour {symbol}: {e}")
        
        # Capitalisation boursière
        mcap = info.get('marketCap', 0)
        mcap_str = format_market_cap(mcap)
        
        # Score et analyse IA
        stock_info = STOCK_SCORES.get(symbol, {"score": 7, "analysis": "Analyse en cours..."})
        
        # P/E Ratio
        pe_ratio = info.get('trailingPE', info.get('forwardPE', 0))
        pe_ratio = round(pe_ratio, 2) if pe_ratio else 0
        
        # Dividende (yfinance retourne parfois en % parfois en décimal)
        div_yield = info.get('dividendYield', 0)
        if div_yield:
            # Si > 1, c'est déjà en pourcentage, sinon on multiplie
            div_yield = round(div_yield, 2) if div_yield > 1 else round(div_yield * 100, 2)
        else:
            div_yield = 0
        
        # Beta (volatilité)
        beta = info.get('beta', 1.0)
        beta = round(beta, 2) if beta else 1.0
        
        # Free Cash Flow
        free_cash_flow = info.get('freeCashflow', 0)
        fcf_str = format_market_cap(free_cash_flow) if free_cash_flow else "N/A"
        
        # Dette totale
        total_debt = info.get('totalDebt', 0)
        debt_str = format_market_cap(total_debt) if total_debt else "N/A"
        
        # Cash disponible
        total_cash = info.get('totalCash', 0)
        cash_str = format_market_cap(total_cash) if total_cash else "N/A"
        
        # Dette nette (Debt - Cash)
        net_debt = total_debt - total_cash if total_debt and total_cash else 0
        net_debt_str = format_market_cap(abs(net_debt)) if net_debt else "N/A"
        if net_debt < 0:
            net_debt_str = f"-{net_debt_str}"  # Cash > Debt = position nette positive
        
        # Debt to Equity Ratio
        debt_to_equity = info.get('debtToEquity', 0)
        debt_to_equity = round(debt_to_equity / 100, 2) if debt_to_equity else 0  # yfinance le donne en %
        
        # ROE (Return on Equity) - Rentabilité des capitaux propres
        roe = info.get('returnOnEquity', 0)
        if roe:
            roe = round(roe, 2) if roe > 1 else round(roe * 100, 2)
        else:
            roe = 0
        
        # ROA (Return on Assets)
        roa = info.get('returnOnAssets', 0)
        if roa:
            roa = round(roa, 2) if roa > 1 else round(roa * 100, 2)
        else:
            roa = 0
        
        # PEG Ratio (P/E / Croissance) - essayer pegRatio puis trailingPegRatio
        peg_ratio = info.get('pegRatio') or info.get('trailingPegRatio') or 0
        peg_ratio = round(peg_ratio, 2) if peg_ratio else 0
        
        # Croissance des bénéfices
        earnings_growth = info.get('earningsGrowth', info.get('earningsQuarterlyGrowth', 0))
        if earnings_growth:
            earnings_growth = round(earnings_growth, 2) if abs(earnings_growth) > 1 else round(earnings_growth * 100, 2)
        else:
            earnings_growth = 0
        
        # Revenue Growth
        revenue_growth = info.get('revenueGrowth', 0)
        if revenue_growth:
            revenue_growth = round(revenue_growth, 2) if abs(revenue_growth) > 1 else round(revenue_growth * 100, 2)
        else:
            revenue_growth = 0
        
        # Price to Book (pour déterminer si prix bradé)
        price_to_book = info.get('priceToBook', 0)
        price_to_book = round(price_to_book, 2) if price_to_book else 0
        
        # Distance au plus haut 52 semaines (% en dessous)
        high_52 = info.get('fiftyTwoWeekHigh', price)
        discount_from_high = round(((high_52 - price) / high_52) * 100, 2) if high_52 else 0
        
        # Profit Margin (yfinance peut retourner en décimal ou en %)
        profit_margin = info.get('profitMargins', 0)
        if profit_margin:
            profit_margin = round(profit_margin, 2) if profit_margin > 1 else round(profit_margin * 100, 2)
        else:
            profit_margin = 0
        
        # Operating Margin
        operating_margin = info.get('operatingMargins', 0)
        if operating_margin:
            operating_margin = round(operating_margin, 2) if operating_margin > 1 else round(operating_margin * 100, 2)
        else:
            operating_margin = 0
        
        # Current Ratio (actifs courants / passifs courants)
        current_ratio = info.get('currentRatio', 0)
        current_ratio = round(current_ratio, 2) if current_ratio else 0
        
        # Total Cash Raw pour le scoring
        total_cash_raw = total_cash
        
        data = {
            "symbol": symbol,
            "name": info.get('shortName', info.get('longName', symbol)),
            "price": round(price, 2),
            "change_percent": round(change, 2),
            "prev_close": round(prev_close, 2),
            "market_cap": mcap_str,
            "market_cap_raw": mcap,
            "pe_ratio": pe_ratio,
            "dividend_yield": div_yield,
            "beta": beta,
            "sector": info.get('sector', 'N/A'),
            "industry": info.get('industry', 'N/A'),
            "chart_data": chart_data,
            "fifty_two_week_high": round(info.get('fiftyTwoWeekHigh', 0), 2),
            "fifty_two_week_low": round(info.get('fiftyTwoWeekLow', 0), 2),
            "volume": info.get('volume', 0),
            "avg_volume": info.get('averageVolume', 0),
            # Nouvelles métriques
            "free_cash_flow": fcf_str,
            "free_cash_flow_raw": free_cash_flow,
            "total_debt": debt_str,
            "total_debt_raw": total_debt,
            "total_cash": cash_str,
            "total_cash_raw": total_cash_raw,
            "net_debt": net_debt_str,
            "debt_to_equity": debt_to_equity,
            "current_ratio": current_ratio,
            "roe": roe,
            "roa": roa,
            "peg_ratio": peg_ratio,
            "earnings_growth": earnings_growth,
            "revenue_growth": revenue_growth,
            "price_to_book": price_to_book,
            "discount_from_high": discount_from_high,
            "profit_margin": profit_margin,
            "operating_margin": operating_margin,
        }
        
        # === SCORING AUTOMATIQUE GROK ===
        # Calculer le score value automatiquement basé sur les critères
        auto_score, auto_analysis, value_signals = calculate_value_score(data)
        
        # Utiliser le score prédéfini si disponible, sinon le score automatique
        if symbol in STOCK_SCORES:
            data["score"] = STOCK_SCORES[symbol]["score"]
            data["analysis"] = STOCK_SCORES[symbol]["analysis"]
            data["auto_score"] = auto_score
            data["auto_analysis"] = auto_analysis
        else:
            # Score 100% automatique pour les actions non prédéfinies
            data["score"] = auto_score
            data["analysis"] = auto_analysis
            data["auto_score"] = auto_score
            data["auto_analysis"] = auto_analysis
        
        data["value_signals"] = value_signals
        
        logger.info(f"✓ {symbol}: ${price:.2f} ({change:+.2f}%) | Score Value: {auto_score}/10")
        return data
        
    except Exception as e:
        logger.error(f"Erreur CRITIQUE sur {symbol}: {str(e)}")
        return None


class MarketScanner:
    """
    Scanner de marché avec support de threading pour des mises à jour non-bloquantes.
    """
    
    def __init__(self, callback=None):
        """
        Initialise le scanner.
        
        Args:
            callback: Fonction appelée quand le scan est terminé, avec les données en argument.
        """
        self.callback = callback
        self.tickers = load_tickers()
        self.stocks_data = []
        self.is_scanning = False
        self.last_scan_time = None
        self._lock = threading.Lock()
    
    def scan(self, threaded: bool = True) -> List[Dict]:
        """
        Lance un scan du marché.
        
        Args:
            threaded: Si True, lance le scan dans un thread séparé.
        
        Returns:
            Liste des données d'actions (vide si threaded=True, données via callback).
        """
        if self.is_scanning:
            logger.warning("Un scan est déjà en cours")
            return []
        
        if threaded:
            thread = threading.Thread(target=self._scan_worker, daemon=True)
            thread.start()
            return []
        else:
            return self._scan_worker()
    
    def _scan_worker(self) -> List[Dict]:
        """Worker interne pour le scan."""
        with self._lock:
            self.is_scanning = True
        
        logger.info(f"Démarrage du scan marché pour {len(self.tickers)} actions...")
        results = []
        
        # Utilisation de ThreadPoolExecutor pour paralléliser les requêtes
        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_symbol = {
                executor.submit(get_stock_data, symbol): symbol 
                for symbol in self.tickers
            }
            
            for future in as_completed(future_to_symbol):
                symbol = future_to_symbol[future]
                try:
                    data = future.result()
                    if data:
                        results.append(data)
                except Exception as e:
                    logger.error(f"Erreur pour {symbol}: {e}")
        
        # Tri par score décroissant
        results.sort(key=lambda x: x.get('score', 0), reverse=True)
        
        with self._lock:
            self.stocks_data = results
            self.is_scanning = False
            self.last_scan_time = datetime.now()
        
        logger.info(f"Scan terminé: {len(results)} actions analysées")
        
        # Appel du callback si défini
        if self.callback:
            self.callback(results)
        
        return results
    
    def get_data(self) -> List[Dict]:
        """Retourne les dernières données scannées."""
        with self._lock:
            return self.stocks_data.copy()
    
    def add_ticker(self, ticker: str):
        """Ajoute un ticker à la liste."""
        ticker = ticker.upper().strip()
        if ticker and ticker not in self.tickers:
            self.tickers.append(ticker)
            logger.info(f"Ticker ajouté: {ticker}")
    
    def remove_ticker(self, ticker: str):
        """Retire un ticker de la liste."""
        ticker = ticker.upper().strip()
        if ticker in self.tickers:
            self.tickers.remove(ticker)
            logger.info(f"Ticker retiré: {ticker}")
