"""
Interface graphique principale - Grok Terminal Pro
Design Premium Modern Dark Theme
"""

import customtkinter as ctk
import tkinter as tk
from typing import List, Dict, Optional
import threading
from datetime import datetime
import logging

from .config import COLORS, WINDOW_TITLE, WINDOW_SIZE, MIN_WIDTH, MIN_HEIGHT
from .scanner import MarketScanner
from .utils import get_market_status, format_percent, get_score_color, get_change_color

logger = logging.getLogger(__name__)

# Configuration CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Couleurs premium étendues
PREMIUM_COLORS = {
    **COLORS,
    "glass_bg": "#0d1117",
    "glass_card": "#161b22",
    "glass_card_hover": "#1f2937",
    "glass_border": "#30363d",
    "neon_blue": "#58a6ff",
    "neon_green": "#3fb950",
    "neon_red": "#f85149",
    "neon_purple": "#a371f7",
    "neon_orange": "#d29922",
    "gradient_start": "#1a1f35",
    "gradient_end": "#0d1117",
    "gold": "#ffd700",
    "silver": "#c0c0c0",
}


class GlowingLabel(ctk.CTkLabel):
    """Label avec effet de lueur."""
    
    def __init__(self, parent, glow_color=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.glow_color = glow_color


class AnimatedProgressBar(ctk.CTkFrame):
    """Barre de progression animée avec effet de pulse."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", height=8)
        
        self.progress = 0
        self.bar_color = kwargs.get("bar_color", PREMIUM_COLORS["neon_blue"])
        
        # Background de la barre
        self.bg_bar = ctk.CTkFrame(
            self,
            fg_color=PREMIUM_COLORS["glass_border"],
            corner_radius=4,
            height=6
        )
        self.bg_bar.pack(fill="x", pady=1)
        
        # Barre de progression
        self.fill_bar = ctk.CTkFrame(
            self.bg_bar,
            fg_color=self.bar_color,
            corner_radius=4,
            height=6
        )
        self.fill_bar.place(relx=0, rely=0, relheight=1, relwidth=0)
    
    def set(self, value: float):
        """Définit la progression (0-1)."""
        self.progress = max(0, min(1, value))
        self.fill_bar.place(relx=0, rely=0, relheight=1, relwidth=self.progress)
    
    def set_color(self, color: str):
        """Change la couleur de la barre."""
        self.bar_color = color
        self.fill_bar.configure(fg_color=color)


class MarketStatusBar(ctk.CTkFrame):
    """Barre de statut du marché premium."""
    
    def __init__(self, parent):
        super().__init__(
            parent, 
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=12,
            border_width=1,
            border_color=PREMIUM_COLORS["glass_border"]
        )
        
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=12)
        
        # Section gauche - Statut
        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left")
        
        status_container = ctk.CTkFrame(left, fg_color="transparent")
        status_container.pack(side="left")
        
        # Indicateur animé
        self.pulse_frame = ctk.CTkFrame(
            status_container,
            fg_color=PREMIUM_COLORS["neon_orange"],
            corner_radius=6,
            width=12,
            height=12
        )
        self.pulse_frame.pack(side="left", padx=(0, 10))
        
        title_frame = ctk.CTkFrame(status_container, fg_color="transparent")
        title_frame.pack(side="left")
        
        self.status_title = ctk.CTkLabel(
            title_frame,
            text="NYSE",
            font=("Segoe UI", 14, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        )
        self.status_title.pack(anchor="w")
        
        self.status_message = ctk.CTkLabel(
            title_frame,
            text="Chargement...",
            font=("Segoe UI", 11),
            text_color=PREMIUM_COLORS["text_muted"]
        )
        self.status_message.pack(anchor="w")
        
        # Section centre - Progress
        center = ctk.CTkFrame(content, fg_color="transparent")
        center.pack(side="left", fill="x", expand=True, padx=40)
        
        times_frame = ctk.CTkFrame(center, fg_color="transparent")
        times_frame.pack(fill="x")
        
        ctk.CTkLabel(
            times_frame,
            text="09:30",
            font=("JetBrains Mono", 10),
            text_color=PREMIUM_COLORS["text_muted"]
        ).pack(side="left")
        
        ctk.CTkLabel(
            times_frame,
            text="16:00",
            font=("JetBrains Mono", 10),
            text_color=PREMIUM_COLORS["text_muted"]
        ).pack(side="right")
        
        self.progress_bar = AnimatedProgressBar(center)
        self.progress_bar.pack(fill="x", pady=(4, 0))
        
        # Section droite - Horloge
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.pack(side="right")
        
        self.clock_label = ctk.CTkLabel(
            right,
            text="--:--:--",
            font=("JetBrains Mono", 18, "bold"),
            text_color=PREMIUM_COLORS["neon_blue"]
        )
        self.clock_label.pack(anchor="e")
        
        ctk.CTkLabel(
            right,
            text="Heure New York",
            font=("Segoe UI", 9),
            text_color=PREMIUM_COLORS["text_muted"]
        ).pack(anchor="e")
        
        self.update_status()
        self._pulse_animation()
    
    def _pulse_animation(self):
        """Animation de pulsation pour l'indicateur."""
        # Simple toggle de couleur pour simuler le pulse
        self.after(1500, self._pulse_animation)
    
    def update_status(self):
        """Met à jour le statut du marché."""
        is_open, message, progress, color = get_market_status()
        
        self.pulse_frame.configure(fg_color=color)
        self.status_title.configure(
            text="MARCHÉ OUVERT" if is_open else "MARCHÉ FERMÉ",
            text_color=color
        )
        self.status_message.configure(text=message)
        self.progress_bar.set(progress / 100)
        self.progress_bar.set_color(color)
        
        # Mise à jour horloge
        try:
            import pytz
            ny_tz = pytz.timezone('America/New_York')
            ny_time = datetime.now(ny_tz)
            self.clock_label.configure(text=ny_time.strftime("%H:%M:%S"))
        except:
            self.clock_label.configure(text=datetime.now().strftime("%H:%M:%S"))
        
        self.after(1000, self.update_status)


class StockListItem(ctk.CTkFrame):
    """Item de liste premium pour une action."""
    
    def __init__(self, parent, stock_data: Dict, on_click=None, is_selected=False):
        self.is_selected = is_selected
        bg = PREMIUM_COLORS["neon_blue"] if is_selected else PREMIUM_COLORS["glass_card"]
        
        super().__init__(
            parent,
            fg_color=bg if not is_selected else "#1a3a5c",
            corner_radius=12,
            border_width=1,
            border_color=PREMIUM_COLORS["neon_blue"] if is_selected else PREMIUM_COLORS["glass_border"],
            height=80
        )
        self.pack_propagate(False)
        
        self.stock_data = stock_data
        self.on_click = on_click
        
        # Bind events
        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crée les widgets."""
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=12)
        content.bind("<Button-1>", self._on_click)
        
        # Gauche - Symbol avec badge
        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="y")
        left.bind("<Button-1>", self._on_click)
        
        # Badge score
        score = self.stock_data.get("score", 0)
        score_color, _ = get_score_color(score)
        
        symbol_frame = ctk.CTkFrame(left, fg_color="transparent")
        symbol_frame.pack(anchor="w")
        symbol_frame.bind("<Button-1>", self._on_click)
        
        symbol = ctk.CTkLabel(
            symbol_frame,
            text=self.stock_data.get("symbol", "N/A"),
            font=("Segoe UI", 18, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        )
        symbol.pack(side="left")
        symbol.bind("<Button-1>", self._on_click)
        
        # Mini score badge
        score_badge = ctk.CTkLabel(
            symbol_frame,
            text=f"★{score}",
            font=("Segoe UI", 10, "bold"),
            text_color=PREMIUM_COLORS["gold"] if score >= 9 else score_color,
            fg_color=PREMIUM_COLORS["glass_border"],
            corner_radius=4,
            padx=6,
            pady=2
        )
        score_badge.pack(side="left", padx=(8, 0))
        score_badge.bind("<Button-1>", self._on_click)
        
        # Nom court
        name = self.stock_data.get("name", "")
        short_name = name[:22] + "..." if len(name) > 25 else name
        name_label = ctk.CTkLabel(
            left,
            text=short_name,
            font=("Segoe UI", 10),
            text_color=PREMIUM_COLORS["text_muted"]
        )
        name_label.pack(anchor="w")
        name_label.bind("<Button-1>", self._on_click)
        
        # Droite - Prix et variation
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.pack(side="right", fill="y")
        right.bind("<Button-1>", self._on_click)
        
        price = self.stock_data.get("price", 0)
        change = self.stock_data.get("change_percent", 0)
        change_color = PREMIUM_COLORS["neon_green"] if change >= 0 else PREMIUM_COLORS["neon_red"]
        
        price_label = ctk.CTkLabel(
            right,
            text=f"${price:,.2f}",
            font=("JetBrains Mono", 16, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        )
        price_label.pack(anchor="e")
        price_label.bind("<Button-1>", self._on_click)
        
        # Badge de variation
        arrow = "▲" if change >= 0 else "▼"
        change_text = f"{arrow} {abs(change):.2f}%"
        
        change_badge = ctk.CTkLabel(
            right,
            text=change_text,
            font=("JetBrains Mono", 11, "bold"),
            text_color=change_color,
            fg_color="#1a2f1a" if change >= 0 else "#2f1a1a",
            corner_radius=6,
            padx=8,
            pady=3
        )
        change_badge.pack(anchor="e", pady=(4, 0))
        change_badge.bind("<Button-1>", self._on_click)
    
    def _on_click(self, event=None):
        if self.on_click:
            self.on_click(self.stock_data)
    
    def _on_enter(self, event=None):
        if not self.is_selected:
            self.configure(
                fg_color=PREMIUM_COLORS["glass_card_hover"],
                border_color=PREMIUM_COLORS["text_muted"]
            )
    
    def _on_leave(self, event=None):
        if not self.is_selected:
            self.configure(
                fg_color=PREMIUM_COLORS["glass_card"],
                border_color=PREMIUM_COLORS["glass_border"]
            )
    
    def set_selected(self, selected: bool):
        self.is_selected = selected
        if selected:
            self.configure(
                fg_color="#1a3a5c",
                border_color=PREMIUM_COLORS["neon_blue"]
            )
        else:
            self.configure(
                fg_color=PREMIUM_COLORS["glass_card"],
                border_color=PREMIUM_COLORS["glass_border"]
            )


class MetricCard(ctk.CTkFrame):
    """Carte de métrique stylée."""
    
    def __init__(self, parent, icon: str, label: str, value: str, color: str):
        super().__init__(
            parent,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=12,
            border_width=1,
            border_color=PREMIUM_COLORS["glass_border"]
        )
        
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=12)
        
        # Icon et label
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x")
        
        ctk.CTkLabel(
            header,
            text=icon,
            font=("Segoe UI Emoji", 16)
        ).pack(side="left")
        
        ctk.CTkLabel(
            header,
            text=label,
            font=("Segoe UI", 10),
            text_color=PREMIUM_COLORS["text_muted"]
        ).pack(side="left", padx=(8, 0))
        
        # Valeur
        ctk.CTkLabel(
            content,
            text=value,
            font=("JetBrains Mono", 20, "bold"),
            text_color=color
        ).pack(anchor="w", pady=(8, 0))
        
        # Badge de statut optionnel
        if hasattr(self, 'status') and self.status:
            ctk.CTkLabel(
                content,
                text=self.status,
                font=("Segoe UI", 9, "bold"),
                text_color=color,
                fg_color=PREMIUM_COLORS["glass_border"],
                corner_radius=4,
                padx=6,
                pady=2
            ).pack(anchor="w", pady=(4, 0))


class MetricCardWithStatus(ctk.CTkFrame):
    """Carte de métrique avec badge de statut."""
    
    def __init__(self, parent, icon: str, label: str, value: str, color: str, status: str = ""):
        super().__init__(
            parent,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=12,
            border_width=1,
            border_color=PREMIUM_COLORS["glass_border"]
        )
        
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=12)
        
        # Icon et label
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x")
        
        ctk.CTkLabel(
            header,
            text=icon,
            font=("Segoe UI Emoji", 16)
        ).pack(side="left")
        
        ctk.CTkLabel(
            header,
            text=label,
            font=("Segoe UI", 10),
            text_color=PREMIUM_COLORS["text_muted"]
        ).pack(side="left", padx=(8, 0))
        
        # Valeur
        ctk.CTkLabel(
            content,
            text=value,
            font=("JetBrains Mono", 20, "bold"),
            text_color=color
        ).pack(anchor="w", pady=(8, 0))
        
        # Badge de statut
        if status:
            status_bg = "#1a3a2a" if "SOUS" in status else "#3a2a1a" if "FAIR" in status else "#3a1a1a"
            ctk.CTkLabel(
                content,
                text=status,
                font=("Segoe UI", 9, "bold"),
                text_color=color,
                fg_color=status_bg,
                corner_radius=4,
                padx=8,
                pady=3
            ).pack(anchor="w", pady=(6, 0))


class StockDetailPanel(ctk.CTkFrame):
    """Panneau de détail premium."""
    
    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color=PREMIUM_COLORS["glass_bg"],
            corner_radius=16
        )
        
        self.stock_data = None
        self._create_placeholder()
    
    def _create_placeholder(self):
        """Placeholder stylé."""
        self.placeholder = ctk.CTkFrame(self, fg_color="transparent")
        self.placeholder.pack(expand=True)
        
        # Icon animé
        icon_frame = ctk.CTkFrame(
            self.placeholder,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=30,
            width=80,
            height=80
        )
        icon_frame.pack(pady=(0, 20))
        icon_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_frame,
            text="📊",
            font=("Segoe UI Emoji", 36)
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(
            self.placeholder,
            text="Sélectionnez une action",
            font=("Segoe UI", 22, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        ).pack()
        
        ctk.CTkLabel(
            self.placeholder,
            text="Cliquez sur une action dans la liste pour afficher\nles détails et l'analyse complète",
            font=("Segoe UI", 12),
            text_color=PREMIUM_COLORS["text_muted"],
            justify="center"
        ).pack(pady=(10, 0))
    
    def show_stock(self, stock_data: Dict):
        """Affiche les détails d'une action."""
        self.stock_data = stock_data
        
        for widget in self.winfo_children():
            widget.destroy()
        
        # Container scrollable
        container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=PREMIUM_COLORS["glass_border"],
            scrollbar_button_hover_color=PREMIUM_COLORS["text_muted"]
        )
        container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # === HEADER HERO ===
        header = ctk.CTkFrame(
            container,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=16,
            border_width=1,
            border_color=PREMIUM_COLORS["glass_border"]
        )
        header.pack(fill="x", padx=10, pady=10)
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="x", padx=25, pady=20)
        
        # Info gauche
        info = ctk.CTkFrame(header_content, fg_color="transparent")
        info.pack(side="left")
        
        symbol_row = ctk.CTkFrame(info, fg_color="transparent")
        symbol_row.pack(anchor="w")
        
        ctk.CTkLabel(
            symbol_row,
            text=stock_data.get("symbol", "N/A"),
            font=("Segoe UI", 36, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        ).pack(side="left")
        
        # Badge secteur
        sector = stock_data.get("sector", "N/A")
        ctk.CTkLabel(
            symbol_row,
            text=sector,
            font=("Segoe UI", 10, "bold"),
            text_color=PREMIUM_COLORS["neon_purple"],
            fg_color="#2d1f4a",
            corner_radius=6,
            padx=10,
            pady=4
        ).pack(side="left", padx=(15, 0))
        
        ctk.CTkLabel(
            info,
            text=stock_data.get("name", ""),
            font=("Segoe UI", 14),
            text_color=PREMIUM_COLORS["text_secondary"]
        ).pack(anchor="w", pady=(5, 0))
        
        # Prix à droite
        price_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        price_frame.pack(side="right")
        
        price = stock_data.get("price", 0)
        change = stock_data.get("change_percent", 0)
        change_color = PREMIUM_COLORS["neon_green"] if change >= 0 else PREMIUM_COLORS["neon_red"]
        
        ctk.CTkLabel(
            price_frame,
            text=f"${price:,.2f}",
            font=("JetBrains Mono", 38, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        ).pack(anchor="e")
        
        arrow = "▲" if change >= 0 else "▼"
        change_text = f"{arrow} {abs(change):.2f}%"
        
        change_label = ctk.CTkLabel(
            price_frame,
            text=change_text,
            font=("JetBrains Mono", 18, "bold"),
            text_color=change_color,
            fg_color="#1a3a2a" if change >= 0 else "#3a1a1a",
            corner_radius=8,
            padx=12,
            pady=4
        )
        change_label.pack(anchor="e", pady=(8, 0))
        
        # === SCORE IA ===
        score = stock_data.get("score", 0)
        score_color, score_bg = get_score_color(score)
        
        score_frame = ctk.CTkFrame(
            container,
            fg_color="#1a2744",
            corner_radius=14,
            border_width=1,
            border_color="#2a3a5a"
        )
        score_frame.pack(fill="x", padx=10, pady=5)
        
        score_content = ctk.CTkFrame(score_frame, fg_color="transparent")
        score_content.pack(fill="x", padx=20, pady=15)
        
        # Score visual
        score_visual = ctk.CTkFrame(score_content, fg_color="transparent")
        score_visual.pack(side="left")
        
        # Cercle de score
        score_circle = ctk.CTkFrame(
            score_visual,
            fg_color=score_bg,
            corner_radius=25,
            width=50,
            height=50,
            border_width=2,
            border_color=score_color
        )
        score_circle.pack(side="left")
        score_circle.pack_propagate(False)
        
        ctk.CTkLabel(
            score_circle,
            text=str(score),
            font=("Segoe UI", 20, "bold"),
            text_color=score_color
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        score_text = ctk.CTkFrame(score_visual, fg_color="transparent")
        score_text.pack(side="left", padx=(15, 0))
        
        ctk.CTkLabel(
            score_text,
            text="Score IA",
            font=("Segoe UI", 12, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            score_text,
            text="Analyse Grok AI",
            font=("Segoe UI", 10),
            text_color=PREMIUM_COLORS["text_muted"]
        ).pack(anchor="w")
        
        # Étoiles
        stars = "★" * score + "☆" * (10 - score)
        ctk.CTkLabel(
            score_content,
            text=stars,
            font=("Segoe UI", 14),
            text_color=PREMIUM_COLORS["gold"]
        ).pack(side="right")
        
        # === ANALYSE ===
        analysis_frame = ctk.CTkFrame(
            container,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=14,
            border_width=1,
            border_color=PREMIUM_COLORS["glass_border"]
        )
        analysis_frame.pack(fill="x", padx=10, pady=5)
        
        analysis_content = ctk.CTkFrame(analysis_frame, fg_color="transparent")
        analysis_content.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(
            analysis_content,
            text="🤖 Analyse Grok Value",
            font=("Segoe UI", 14, "bold"),
            text_color=PREMIUM_COLORS["neon_blue"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            analysis_content,
            text=stock_data.get("analysis", "Analyse en cours..."),
            font=("Segoe UI", 12),
            text_color=PREMIUM_COLORS["text_primary"],
            wraplength=500,
            justify="left"
        ).pack(anchor="w", pady=(10, 0))
        
        # === SIGNAUX VALUE ===
        value_signals = stock_data.get("value_signals", [])
        if value_signals:
            signals_frame = ctk.CTkFrame(
                container,
                fg_color=PREMIUM_COLORS["glass_card"],
                corner_radius=14,
                border_width=1,
                border_color=PREMIUM_COLORS["glass_border"]
            )
            signals_frame.pack(fill="x", padx=10, pady=5)
            
            signals_content = ctk.CTkFrame(signals_frame, fg_color="transparent")
            signals_content.pack(fill="x", padx=20, pady=15)
            
            ctk.CTkLabel(
                signals_content,
                text="📋 Signaux Value Détectés",
                font=("Segoe UI", 14, "bold"),
                text_color=PREMIUM_COLORS["neon_purple"]
            ).pack(anchor="w")
            
            # Afficher chaque signal
            for signal in value_signals[:6]:  # Max 6 signaux
                signal_color = PREMIUM_COLORS["neon_green"] if any(x in signal for x in ["🎯", "🏆", "💸", "🏧", "🔥", "💰", "💎", "💵", "📈"]) else PREMIUM_COLORS["neon_red"] if "⚠️" in signal or "📉" in signal else PREMIUM_COLORS["text_secondary"]
                
                ctk.CTkLabel(
                    signals_content,
                    text=f"• {signal}",
                    font=("Segoe UI", 11),
                    text_color=signal_color
                ).pack(anchor="w", pady=2)
        
        # === MÉTRIQUES ===
        metrics_title = ctk.CTkLabel(
            container,
            text="📊 Métriques Clés",
            font=("Segoe UI", 14, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        )
        metrics_title.pack(anchor="w", padx=15, pady=(20, 10))
        
        # Grid de métriques
        metrics_grid = ctk.CTkFrame(container, fg_color="transparent")
        metrics_grid.pack(fill="x", padx=10)
        
        # Ligne 1 - Valorisation
        row1 = ctk.CTkFrame(metrics_grid, fg_color="transparent")
        row1.pack(fill="x", pady=3)
        
        cap = stock_data.get("market_cap", "N/A")
        pe = stock_data.get("pe_ratio", 0)
        
        card1 = MetricCard(row1, "💰", "Capitalisation", str(cap), PREMIUM_COLORS["neon_blue"])
        card1.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        pe_text = f"{pe:.1f}x" if pe > 0 else "N/A"
        card2 = MetricCard(row1, "📈", "Ratio P/E", pe_text, PREMIUM_COLORS["neon_orange"])
        card2.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # Ligne 2 - PEG & Croissance
        row2 = ctk.CTkFrame(metrics_grid, fg_color="transparent")
        row2.pack(fill="x", pady=3)
        
        peg = stock_data.get("peg_ratio", 0)
        earnings_growth = stock_data.get("earnings_growth", 0)
        
        # PEG < 1 = Sous-évalué (vert), 1-1.5 = Fair (orange), > 1.5 = Trop cher (rouge)
        if peg > 0 and peg < 1:
            peg_color = PREMIUM_COLORS["neon_green"]
            peg_status = "SOUS-ÉVALUÉ"
        elif peg >= 1 and peg <= 1.5:
            peg_color = PREMIUM_COLORS["neon_orange"]
            peg_status = "FAIR VALUE"
        elif peg > 1.5:
            peg_color = PREMIUM_COLORS["neon_red"]
            peg_status = "TROP CHER"
        else:
            peg_color = PREMIUM_COLORS["text_muted"]
            peg_status = ""
        
        peg_text = f"{peg:.2f}" if peg > 0 else "N/A"
        card3 = MetricCardWithStatus(row2, "🎯", "Ratio PEG", peg_text, peg_color, peg_status)
        card3.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        growth_color = PREMIUM_COLORS["neon_green"] if earnings_growth > 0 else PREMIUM_COLORS["neon_red"]
        growth_text = f"{earnings_growth:+.1f}%" if earnings_growth != 0 else "N/A"
        card4 = MetricCard(row2, "📊", "Croissance Bénéfices", growth_text, growth_color)
        card4.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # Ligne 3 - Rentabilité
        row3 = ctk.CTkFrame(metrics_grid, fg_color="transparent")
        row3.pack(fill="x", pady=3)
        
        roe = stock_data.get("roe", 0)
        profit_margin = stock_data.get("profit_margin", 0)
        
        roe_color = PREMIUM_COLORS["neon_green"] if roe > 15 else PREMIUM_COLORS["neon_orange"] if roe > 10 else PREMIUM_COLORS["text_secondary"]
        card5 = MetricCard(row3, "🏆", "ROE (Rentabilité)", f"{roe:.1f}%", roe_color)
        card5.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        margin_color = PREMIUM_COLORS["neon_green"] if profit_margin > 20 else PREMIUM_COLORS["neon_orange"] if profit_margin > 10 else PREMIUM_COLORS["text_secondary"]
        card6 = MetricCard(row3, "💎", "Marge Nette", f"{profit_margin:.1f}%", margin_color)
        card6.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # Ligne 4 - Cash & Dividende
        row4 = ctk.CTkFrame(metrics_grid, fg_color="transparent")
        row4.pack(fill="x", pady=3)
        
        fcf = stock_data.get("free_cash_flow", "N/A")
        div = stock_data.get("dividend_yield", 0)
        
        card7 = MetricCard(row4, "💸", "Free Cash Flow", str(fcf), PREMIUM_COLORS["neon_green"])
        card7.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        div_color = PREMIUM_COLORS["neon_green"] if div > 2 else PREMIUM_COLORS["text_secondary"]
        card8 = MetricCard(row4, "💵", "Dividende", f"{div:.2f}%", div_color)
        card8.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # Ligne 5 - Beta & Debt/Equity
        row5 = ctk.CTkFrame(metrics_grid, fg_color="transparent")
        row5.pack(fill="x", pady=3)
        
        beta = stock_data.get("beta", 1.0)
        debt_to_equity = stock_data.get("debt_to_equity", 0)
        
        beta_color = PREMIUM_COLORS["neon_green"] if beta < 1 else PREMIUM_COLORS["neon_orange"] if beta < 1.5 else PREMIUM_COLORS["neon_red"]
        card9 = MetricCard(row5, "⚡", "Beta (Volatilité)", f"{beta:.2f}", beta_color)
        card9.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        dte_color = PREMIUM_COLORS["neon_green"] if debt_to_equity < 0.5 else PREMIUM_COLORS["neon_orange"] if debt_to_equity < 1 else PREMIUM_COLORS["neon_red"]
        dte_text = f"{debt_to_equity:.2f}" if debt_to_equity > 0 else "N/A"
        card10 = MetricCard(row5, "📊", "Dette/Equity", dte_text, dte_color)
        card10.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # === SANTÉ FINANCIÈRE ===
        health_title = ctk.CTkLabel(
            container,
            text="🏦 Santé Financière",
            font=("Segoe UI", 14, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        )
        health_title.pack(anchor="w", padx=15, pady=(20, 10))
        
        health_grid = ctk.CTkFrame(container, fg_color="transparent")
        health_grid.pack(fill="x", padx=10)
        
        # Ligne Dette
        debt_row = ctk.CTkFrame(health_grid, fg_color="transparent")
        debt_row.pack(fill="x", pady=3)
        
        total_debt = stock_data.get("total_debt", "N/A")
        net_debt = stock_data.get("net_debt", "N/A")
        
        card_debt = MetricCard(debt_row, "📉", "Dette Totale", str(total_debt), PREMIUM_COLORS["neon_red"])
        card_debt.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        net_debt_color = PREMIUM_COLORS["neon_green"] if str(net_debt).startswith("-") else PREMIUM_COLORS["neon_red"]
        card_net = MetricCard(debt_row, "⚖️", "Dette Nette", str(net_debt), net_debt_color)
        card_net.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # Ligne Cash & Current Ratio
        cash_row = ctk.CTkFrame(health_grid, fg_color="transparent")
        cash_row.pack(fill="x", pady=3)
        
        total_cash = stock_data.get("total_cash", "N/A")
        current_ratio = stock_data.get("current_ratio", 0)
        
        card_cash = MetricCard(cash_row, "🏧", "Cash Disponible", str(total_cash), PREMIUM_COLORS["neon_blue"])
        card_cash.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        cr_color = PREMIUM_COLORS["neon_green"] if current_ratio > 1.5 else PREMIUM_COLORS["neon_orange"] if current_ratio > 1 else PREMIUM_COLORS["neon_red"]
        cr_text = f"{current_ratio:.2f}" if current_ratio > 0 else "N/A"
        card_cr = MetricCard(cash_row, "📈", "Current Ratio", cr_text, cr_color)
        card_cr.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # Ligne Price/Book & ROA
        book_row = ctk.CTkFrame(health_grid, fg_color="transparent")
        book_row.pack(fill="x", pady=3)
        
        price_to_book = stock_data.get("price_to_book", 0)
        roa = stock_data.get("roa", 0)
        
        ptb_color = PREMIUM_COLORS["neon_green"] if price_to_book < 3 and price_to_book > 0 else PREMIUM_COLORS["neon_orange"]
        ptb_text = f"{price_to_book:.2f}x" if price_to_book > 0 else "N/A"
        card_ptb = MetricCard(book_row, "📚", "Price/Book", ptb_text, ptb_color)
        card_ptb.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        roa_color = PREMIUM_COLORS["neon_green"] if roa > 10 else PREMIUM_COLORS["neon_orange"] if roa > 5 else PREMIUM_COLORS["text_secondary"]
        card_roa = MetricCard(book_row, "🎯", "ROA", f"{roa:.1f}%", roa_color)
        card_roa.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # === PRIX BRADÉ ? ===
        discount = stock_data.get("discount_from_high", 0)
        if discount > 5:
            discount_frame = ctk.CTkFrame(
                container,
                fg_color="#1a3a1a" if discount > 20 else "#2a3a1a",
                corner_radius=14,
                border_width=1,
                border_color=PREMIUM_COLORS["neon_green"]
            )
            discount_frame.pack(fill="x", padx=10, pady=(15, 5))
            
            discount_content = ctk.CTkFrame(discount_frame, fg_color="transparent")
            discount_content.pack(fill="x", padx=20, pady=15)
            
            badge_text = "🔥 TRÈS BRADÉ" if discount > 30 else "💰 BRADÉ" if discount > 20 else "📉 En dessous du plus haut"
            badge_color = PREMIUM_COLORS["neon_green"] if discount > 20 else PREMIUM_COLORS["neon_orange"]
            
            ctk.CTkLabel(
                discount_content,
                text=badge_text,
                font=("Segoe UI", 14, "bold"),
                text_color=badge_color
            ).pack(side="left")
            
            ctk.CTkLabel(
                discount_content,
                text=f"-{discount:.1f}% vs 52w High",
                font=("JetBrains Mono", 16, "bold"),
                text_color=PREMIUM_COLORS["neon_green"]
            ).pack(side="right")
        
        # === DONNÉES FINANCIÈRES ===
        data_title = ctk.CTkLabel(
            container,
            text="📋 Données Détaillées",
            font=("Segoe UI", 14, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        )
        data_title.pack(anchor="w", padx=15, pady=(20, 10))
        
        data_frame = ctk.CTkFrame(
            container,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=14,
            border_width=1,
            border_color=PREMIUM_COLORS["glass_border"]
        )
        data_frame.pack(fill="x", padx=10, pady=5)
        
        beta = stock_data.get("beta", 1.0)
        revenue_growth = stock_data.get("revenue_growth", 0)
        operating_margin = stock_data.get("operating_margin", 0)
        
        financial_data = [
            ("🔺 Plus haut 52 sem.", f"${stock_data.get('fifty_two_week_high', 0):,.2f}"),
            ("🔻 Plus bas 52 sem.", f"${stock_data.get('fifty_two_week_low', 0):,.2f}"),
            ("⚡ Beta (Volatilité)", f"{beta:.2f}"),
            ("📈 Croissance CA", f"{revenue_growth:+.1f}%" if revenue_growth else "N/A"),
            ("🎯 Marge Opérationnelle", f"{operating_margin:.1f}%"),
            ("📊 Volume", f"{stock_data.get('volume', 0):,}"),
            ("📈 Volume moyen", f"{stock_data.get('avg_volume', 0):,}"),
            ("💹 Clôture précédente", f"${stock_data.get('prev_close', 0):,.2f}"),
            ("🏭 Industrie", stock_data.get("industry", "N/A")),
        ]
        
        for i, (label, value) in enumerate(financial_data):
            row = ctk.CTkFrame(data_frame, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=10)
            
            ctk.CTkLabel(
                row,
                text=label,
                font=("Segoe UI", 11),
                text_color=PREMIUM_COLORS["text_muted"],
                anchor="w"
            ).pack(side="left")
            
            ctk.CTkLabel(
                row,
                text=value,
                font=("JetBrains Mono", 12, "bold"),
                text_color=PREMIUM_COLORS["text_primary"],
                anchor="e"
            ).pack(side="right")
            
            if i < len(financial_data) - 1:
                sep = ctk.CTkFrame(data_frame, fg_color=PREMIUM_COLORS["glass_border"], height=1)
                sep.pack(fill="x", padx=20)


class MainApplication(ctk.CTk):
    """Application principale premium."""
    
    def __init__(self):
        super().__init__()
        
        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.configure(fg_color=PREMIUM_COLORS["glass_bg"])
        
        # Variables
        self.stocks_data: List[Dict] = []
        self.selected_stock: Optional[Dict] = None
        self.stock_items: List[StockListItem] = []
        self.scanner = MarketScanner(callback=self._on_scan_complete)
        
        self._create_ui()
        self.after(500, self._start_scan)
    
    def _create_ui(self):
        """Crée l'interface complète."""
        # === HEADER ===
        header = ctk.CTkFrame(
            self,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=0,
            height=80
        )
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=30, pady=15)
        
        # Logo
        logo_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        logo_frame.pack(side="left")
        
        # Icon stylé
        icon_bg = ctk.CTkFrame(
            logo_frame,
            fg_color="#1a3a5c",
            corner_radius=12,
            width=50,
            height=50
        )
        icon_bg.pack(side="left")
        icon_bg.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_bg,
            text="📊",
            font=("Segoe UI Emoji", 24)
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        title_frame = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_frame.pack(side="left", padx=(15, 0))
        
        ctk.CTkLabel(
            title_frame,
            text="Grok Terminal",
            font=("Segoe UI", 22, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            title_frame,
            text="PRO",
            font=("Segoe UI", 10, "bold"),
            text_color=PREMIUM_COLORS["glass_bg"],
            fg_color=PREMIUM_COLORS["neon_blue"],
            corner_radius=4,
            padx=8,
            pady=2
        ).pack(anchor="w")
        
        # Boutons droite
        buttons = ctk.CTkFrame(header_content, fg_color="transparent")
        buttons.pack(side="right")
        
        self.refresh_btn = ctk.CTkButton(
            buttons,
            text="⟳  Actualiser",
            width=130,
            height=42,
            fg_color=PREMIUM_COLORS["neon_blue"],
            hover_color="#4a9eff",
            font=("Segoe UI", 13, "bold"),
            corner_radius=10,
            command=self._start_scan
        )
        self.refresh_btn.pack(side="right")
        
        # === MARKET STATUS ===
        status_container = ctk.CTkFrame(self, fg_color="transparent")
        status_container.pack(fill="x", padx=25, pady=(20, 10))
        
        self.market_status = MarketStatusBar(status_container)
        self.market_status.pack(fill="x")
        
        # === MAIN CONTENT ===
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=25, pady=(10, 20))
        
        # Panel gauche - Liste
        left_panel = ctk.CTkFrame(
            main,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=16,
            border_width=1,
            border_color=PREMIUM_COLORS["glass_border"],
            width=380
        )
        left_panel.pack(side="left", fill="y", padx=(0, 15))
        left_panel.pack_propagate(False)
        
        # Header liste
        list_header = ctk.CTkFrame(left_panel, fg_color="transparent")
        list_header.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(
            list_header,
            text="🎯 Watchlist",
            font=("Segoe UI", 16, "bold"),
            text_color=PREMIUM_COLORS["text_primary"]
        ).pack(side="left")
        
        self.list_count = ctk.CTkLabel(
            list_header,
            text="0 actions",
            font=("Segoe UI", 11),
            text_color=PREMIUM_COLORS["text_muted"]
        )
        self.list_count.pack(side="right")
        
        # Séparateur
        ctk.CTkFrame(
            left_panel,
            fg_color=PREMIUM_COLORS["glass_border"],
            height=1
        ).pack(fill="x", padx=15)
        
        # Liste scrollable
        self.stocks_list = ctk.CTkScrollableFrame(
            left_panel,
            fg_color="transparent",
            scrollbar_button_color=PREMIUM_COLORS["glass_border"],
            scrollbar_button_hover_color=PREMIUM_COLORS["text_muted"]
        )
        self.stocks_list.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Loading
        self.loading_frame = ctk.CTkFrame(self.stocks_list, fg_color="transparent")
        self.loading_frame.pack(expand=True, pady=50)
        
        ctk.CTkLabel(
            self.loading_frame,
            text="⏳",
            font=("Segoe UI Emoji", 32)
        ).pack()
        
        ctk.CTkLabel(
            self.loading_frame,
            text="Chargement des données...",
            font=("Segoe UI", 12),
            text_color=PREMIUM_COLORS["text_muted"]
        ).pack(pady=(10, 0))
        
        # Panel droit - Détails
        self.detail_panel = StockDetailPanel(main)
        self.detail_panel.pack(side="right", fill="both", expand=True)
        
        # === FOOTER ===
        footer = ctk.CTkFrame(
            self,
            fg_color=PREMIUM_COLORS["glass_card"],
            corner_radius=0,
            height=40
        )
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        
        footer_content = ctk.CTkFrame(footer, fg_color="transparent")
        footer_content.pack(fill="both", expand=True, padx=25)
        
        self.status_label = ctk.CTkLabel(
            footer_content,
            text="● Prêt",
            font=("Segoe UI", 10),
            text_color=PREMIUM_COLORS["neon_green"]
        )
        self.status_label.pack(side="left", pady=10)
        
        ctk.CTkLabel(
            footer_content,
            text="Powered by Yahoo Finance & Grok AI",
            font=("Segoe UI", 9),
            text_color=PREMIUM_COLORS["text_muted"]
        ).pack(side="right", pady=10)
    
    def _start_scan(self):
        """Démarre le scan."""
        self.refresh_btn.configure(state="disabled", text="⏳ Scan...")
        self.status_label.configure(
            text="● Scan en cours...",
            text_color=PREMIUM_COLORS["neon_orange"]
        )
        self.scanner.scan(threaded=True)
    
    def _on_scan_complete(self, data: List[Dict]):
        """Callback scan terminé."""
        self.stocks_data = data
        self.after(0, self._update_display)
    
    def _update_display(self):
        """Met à jour l'affichage."""
        for widget in self.stocks_list.winfo_children():
            widget.destroy()
        
        self.stock_items = []
        
        if not self.stocks_data:
            empty = ctk.CTkFrame(self.stocks_list, fg_color="transparent")
            empty.pack(expand=True, pady=50)
            
            ctk.CTkLabel(
                empty,
                text="😕",
                font=("Segoe UI Emoji", 32)
            ).pack()
            
            ctk.CTkLabel(
                empty,
                text="Aucune donnée disponible",
                font=("Segoe UI", 12),
                text_color=PREMIUM_COLORS["text_muted"]
            ).pack(pady=(10, 0))
        else:
            for stock in self.stocks_data:
                item = StockListItem(
                    self.stocks_list,
                    stock,
                    on_click=self._on_stock_selected
                )
                item.pack(fill="x", pady=4)
                self.stock_items.append(item)
            
            if self.stocks_data and not self.selected_stock:
                self._on_stock_selected(self.stocks_data[0])
        
        # Update UI
        self.refresh_btn.configure(state="normal", text="⟳  Actualiser")
        self.list_count.configure(text=f"{len(self.stocks_data)} actions")
        
        scan_time = self.scanner.last_scan_time
        if scan_time:
            self.status_label.configure(
                text=f"● Mis à jour à {scan_time.strftime('%H:%M:%S')}",
                text_color=PREMIUM_COLORS["neon_green"]
            )
    
    def _on_stock_selected(self, stock_data: Dict):
        """Sélection d'une action."""
        self.selected_stock = stock_data
        
        for item in self.stock_items:
            is_selected = item.stock_data.get("symbol") == stock_data.get("symbol")
            item.set_selected(is_selected)
        
        self.detail_panel.show_stock(stock_data)


def run_app():
    """Point d'entrée."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    app = MainApplication()
    app.mainloop()
