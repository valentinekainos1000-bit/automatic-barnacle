"""
PREMIUM CHARTS MODULE
Custom charts with your color scheme and animations
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import customtkinter as ctk
from decimal import Decimal
from datetime import datetime, timedelta

from gui.themes import PremiumTheme


class ChartFactory:
    """Factory for creating premium charts with your theme."""
    
    @staticmethod
    def apply_dark_theme(fig, ax):
        """Apply dark theme to matplotlib figure."""
        fig.patch.set_facecolor(PremiumTheme.COLORS['card_bg'])
        if ax:
            ax.set_facecolor(PremiumTheme.COLORS['primary_bg'])
            ax.tick_params(colors=PremiumTheme.COLORS['text_light'])
            ax.xaxis.label.set_color(PremiumTheme.COLORS['text_light'])
            ax.yaxis.label.set_color(PremiumTheme.COLORS['text_light'])
            ax.title.set_color(PremiumTheme.COLORS['text_light'])
            ax.spines['bottom'].set_color(PremiumTheme.COLORS['border'])
            ax.spines['top'].set_color(PremiumTheme.COLORS['border'])
            ax.spines['right'].set_color(PremiumTheme.COLORS['border'])
            ax.spines['left'].set_color(PremiumTheme.COLORS['border'])
        
        return fig, ax
    
    @staticmethod
    def create_profit_loss_chart(dates, profits, title="Profit/Loss Over Time"):
        """Create animated profit/loss chart."""
        fig, ax = plt.subplots(figsize=(12, 6))
        fig, ax = ChartFactory.apply_dark_theme(fig, ax)
        
        # Calculate cumulative profit
        cumulative = []
        running_total = 0
        for profit in profits:
            running_total += profit
            cumulative.append(running_total)
        
        # Plot with gradient
        x = np.arange(len(dates))
        line = ax.plot(x, cumulative, color=PremiumTheme.COLORS['graph_line'], 
                      linewidth=3, marker='o', markersize=5, zorder=3)[0]
        
        # Fill with gradient
        ax.fill_between(x, cumulative, alpha=0.3, color=PremiumTheme.COLORS['graph_line'])
        
        # Add bars for daily P/L
        bars = ax.bar(x, profits, alpha=0.7, width=0.6, zorder=2)
        for i, (bar, profit) in enumerate(zip(bars, profits)):
            bar.set_color(PremiumTheme.COLORS['graph_positive'] if profit >= 0 
                         else PremiumTheme.COLORS['graph_negative'])
        
        # Formatting
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Profit/Loss ($)', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        
        # Set x-ticks (show every 7th date to avoid clutter)
        if len(dates) > 7:
            step = len(dates) // 7
            tick_indices = list(range(0, len(dates), max(1, step)))
            ax.set_xticks([x[i] for i in tick_indices])
            ax.set_xticklabels([dates[i] for i in tick_indices], rotation=45, ha='right')
        else:
            ax.set_xticks(x)
            ax.set_xticklabels(dates, rotation=45, ha='right')
        
        # Grid
        ax.grid(True, alpha=0.2, color=PremiumTheme.COLORS['text_light'], linestyle='--')
        
        # Annotate peak and trough
        if len(cumulative) > 0:
            peak_idx = np.argmax(cumulative)
            trough_idx = np.argmin(cumulative)
            
            if peak_idx != trough_idx:
                ax.annotate(f'Peak: ${cumulative[peak_idx]:,.2f}',
                           xy=(peak_idx, cumulative[peak_idx]),
                           xytext=(peak_idx, cumulative[peak_idx] + np.max(cumulative)*0.1),
                           arrowprops=dict(arrowstyle='->', color=PremiumTheme.COLORS['win']),
                           fontsize=10, color=PremiumTheme.COLORS['win'])
        
        fig.tight_layout()
        return fig
    
    @staticmethod
    def create_performance_by_sport_chart(sport_data):
        """Create horizontal bar chart for sport performance."""
        if not sport_data:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        fig, ax = ChartFactory.apply_dark_theme(fig, ax)
        
        sports = [item['sport'] for item in sport_data]
        profits = [float(item['total_pl']) for item in sport_data]
        
        # Sort by profit
        sorted_indices = np.argsort(profits)
        sports = [sports[i] for i in sorted_indices]
        profits = [profits[i] for i in sorted_indices]
        
        # Colors based on profit
        colors = [PremiumTheme.COLORS['win'] if p >= 0 else PremiumTheme.COLORS['loss'] 
                 for p in profits]
        
        bars = ax.barh(sports, profits, color=colors, height=0.6)
        
        # Add value labels
        for i, (bar, profit) in enumerate(zip(bars, profits)):
            width = bar.get_width()
            ax.text(width if width >= 0 else width - max(profits)*0.05,
                   bar.get_y() + bar.get_height()/2,
                   f'${profit:+,.2f}',
                   va='center',
                   ha='right' if width < 0 else 'left',
                   fontweight='bold',
                   color=PremiumTheme.COLORS['text_light'])
        
        ax.set_xlabel('Profit/Loss ($)', fontsize=12, fontweight='bold')
        ax.set_title('Performance by Sport', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.2, color=PremiumTheme.COLORS['text_light'], axis='x')
        
        fig.tight_layout()
        return fig
    
    @staticmethod
    def create_odds_analysis_chart(odds_data):
        """Create stacked bar chart for odds range analysis."""
        if not odds_data:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        fig, ax = ChartFactory.apply_dark_theme(fig, ax)
        
        ranges = [item['range_label'] for item in odds_data]
        wins = [item['wins'] for item in odds_data]
        losses = [item['total_bets'] - item['wins'] for item in odds_data]
        win_rates = [float(item['win_rate_percent']) for item in odds_data]
        
        x = np.arange(len(ranges))
        width = 0.6
        
        # Stacked bars
        ax.bar(x, wins, width, label='Wins', color=PremiumTheme.COLORS['win'], alpha=0.8)
        ax.bar(x, losses, width, bottom=wins, label='Losses', 
               color=PremiumTheme.COLORS['loss'], alpha=0.8)
        
        # Win rate line
        ax2 = ax.twinx()
        ax2.plot(x, win_rates, 'o-', color=PremiumTheme.COLORS['coin_gold'], 
                linewidth=3, markersize=8, label='Win Rate')
        ax2.set_ylabel('Win Rate (%)', color=PremiumTheme.COLORS['coin_gold'], 
                      fontsize=12, fontweight='bold')
        ax2.tick_params(axis='y', labelcolor=PremiumTheme.COLORS['coin_gold'])
        ax2.set_ylim(0, 100)
        
        ax.set_xlabel('Odds Range', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Bets', fontsize=12, fontweight='bold')
        ax.set_title('Odds Range Analysis', fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(ranges, rotation=45, ha='right')
        ax.legend(loc='upper left')
        ax2.legend(loc='upper right')
        
        # Add win rate values
        for i, rate in enumerate(win_rates):
            ax2.text(i, rate + 2, f'{rate:.1f}%', ha='center', 
                    color=PremiumTheme.COLORS['coin_gold'], fontweight='bold')
        
        fig.tight_layout()
        return fig
    
    @staticmethod
    def create_pie_chart(labels, sizes, title="Distribution"):
        """Create donut pie chart."""
        fig, ax = plt.subplots(figsize=(8, 8))
        fig, ax = ChartFactory.apply_dark_theme(fig, ax)
        
        # Use theme colors
        colors = [PremiumTheme.COLORS['win'], PremiumTheme.COLORS['loss'], 
                 PremiumTheme.COLORS['void'], PremiumTheme.COLORS['coin_gold'],
                 PremiumTheme.COLORS['accent_purple'], PremiumTheme.COLORS['accent_cyan']]
        
        # Create pie chart
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors[:len(labels)],
                                         autopct='%1.1f%%', startangle=90,
                                         wedgeprops=dict(width=0.3, edgecolor='w'))
        
        # Style text
        for text in texts:
            text.set_color(PremiumTheme.COLORS['text_light'])
            text.set_fontweight('bold')
        for autotext in autotexts:
            autotext.set_color(PremiumTheme.COLORS['text_light'])
            autotext.set_fontweight('bold')
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        
        return fig
    
    @staticmethod
    def create_heatmap_days(activity_data):
        """Create heatmap of betting activity by day of week."""
        if not activity_data:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 3))
        fig, ax = ChartFactory.apply_dark_theme(fig, ax)
        
        # Group by day of week
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        day_counts = {day: 0 for day in days}
        
        for date_str, bets_count, pl, is_no_bet, reason in activity_data:
            if not is_no_bet:
                date = datetime.strptime(date_str, "%Y-%m-%d")
                day_name = days[date.weekday()]
                day_counts[day_name] += 1
        
        values = [day_counts[day] for day in days]
        
        # Create heatmap
        im = ax.imshow([values], cmap='YlOrRd', aspect='auto')
        
        # Add text
        for i, (day, value) in enumerate(zip(days, values)):
            ax.text(i, 0, f'{day}\n{value}', ha='center', va='center',
                   color='white' if value > np.mean(values) else 'black',
                   fontweight='bold', fontsize=11)
        
        ax.set_title('Betting Activity by Day', fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(range(7))
        ax.set_xticklabels(days)
        ax.set_yticks([])
        
        # Add colorbar
        cbar = fig.colorbar(im, ax=ax)
        cbar.ax.set_ylabel('Number of Bets', rotation=270, labelpad=15,
                          color=PremiumTheme.COLORS['text_light'])
        cbar.ax.tick_params(colors=PremiumTheme.COLORS['text_light'])
        
        fig.tight_layout()
        return fig


class ChartCanvas(ctk.CTkFrame):
    """Canvas for embedding matplotlib charts in CTk."""
    
    def __init__(self, parent, fig, width=600, height=400):
        super().__init__(parent, fg_color="transparent")
        
        self.fig = fig
        self.canvas = FigureCanvasTkAgg(fig, self)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=10)
        
        # Add toolbar (optional)
        # from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk
        # toolbar = NavigationToolbar2Tk(self.canvas, self)
        # toolbar.update()
        # self.canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def update_chart(self, fig):
        """Update the chart with new figure."""
        self.fig = fig
        self.canvas.figure = fig
        self.canvas.draw()
    
    def save_chart(self, filename):
        """Save chart to file."""
        self.fig.savefig(filename, dpi=300, bbox_inches='tight', 
                        facecolor=PremiumTheme.COLORS['card_bg'])
