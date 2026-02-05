"""
Analytics Module for Betting Tracker
"""

from datetime import datetime, timedelta
from decimal import Decimal


class Analytics:
    """Handles all analytics and reporting."""
    
    def __init__(self, db):
        self.db = db
    
    # Original methods
    
    def get_total_profit(self):
        """Get total profit from all bets."""
        self.db.cursor.execute("SELECT SUM(profit_loss) FROM bets")
        result = self.db.cursor.fetchone()
        return float(result[0]) if result and result[0] else 0.0
    
    def get_roi(self):
        """Calculate ROI."""
        self.db.cursor.execute("SELECT SUM(stake) FROM bets WHERE result IS NOT NULL")
        total_stake = self.db.cursor.fetchone()
        total_stake = float(total_stake[0]) if total_stake and total_stake[0] else 0.0
        
        if total_stake == 0:
            return 0.0
        
        total_profit = self.get_total_profit()
        return (total_profit / total_stake) * 100
    
    def get_win_rate(self):
        """Calculate win rate."""
        self.db.cursor.execute("SELECT COUNT(*) FROM bets WHERE result IS NOT NULL")
        total_bets = self.db.cursor.fetchone()
        total_bets = total_bets[0] if total_bets else 0
        
        if total_bets == 0:
            return 0.0
        
        self.db.cursor.execute("SELECT COUNT(*) FROM bets WHERE result = 'win'")
        wins = self.db.cursor.fetchone()
        wins = wins[0] if wins else 0
        
        return (wins / total_bets) * 100
    
    def get_bankroll_growth(self):
        """Get bankroll growth over time."""
        # This is a stub for now
        return []
    
    def get_monthly_performance(self):
        """Get monthly performance data."""
        # This is a stub for now
        return []
    
    # Stub methods for GUI
    
    def generate_advanced_report(self):
        """Generate a comprehensive analytics report - STUB VERSION."""
        print("[DEBUG] Analytics.generate_advanced_report() called - using stub data")
        
        # Return a basic report structure so GUI doesn't crash
        return {
            'yearly_summary': {
                'total_bets': 0,
                'winning_bets': 0,
                'losing_bets': 0,
                'win_rate_percent': 0.0,
                'avg_odds': 0.0,
                'total_profit_loss': 0.0,
                'roi_percent': 0.0,
            },
            'monthly_summaries': [],
            'performance_by_sport': [],
            'odds_range_analysis': [],
            'single_vs_combo': [],
            'risk_exposure': {
                'avg_stake': 0.0,
                'max_stake': 0.0,
                'total_exposure': 0.0,
                'avg_risk_per_bet': 0.0,
                'avg_odds': 0.0,
            },
            'drawdown_analysis': {
                'max_drawdown': 0.0,
                'current_drawdown': 0.0,
                'recovery_needed': 0.0,
                'drawdown_periods': [],
            }
        }
    
    def get_daily_activity(self, days=30):
        """Get daily betting activity - STUB VERSION."""
        print(f"[DEBUG] Analytics.get_daily_activity(days={days}) called - using stub data")
        return []
    
    def get_performance_by_sport(self):
        """Get performance by sport - STUB VERSION."""
        return []
    
    def get_risk_exposure(self):
        """Get risk exposure data - STUB VERSION."""
        return {
            'avg_stake': 0.0,
            'max_stake': 0.0,
            'total_exposure': 0.0,
            'avg_risk_per_bet': 0.0,
            'avg_odds': 0.0,
        }
    
    def get_odds_range_analysis(self):
        """Get odds range analysis - STUB VERSION."""
        return []
    
    def get_single_vs_combo(self):
        """Get single vs combo analysis - STUB VERSION."""
        return []
    
    def get_drawdown_analysis(self):
        """Get drawdown analysis - STUB VERSION."""
        return {
            'max_drawdown': 0.0,
            'current_drawdown': 0.0,
            'recovery_needed': 0.0,
            'drawdown_periods': [],
        }
