"""
DAILY LOG MODEL - STAGE 3
Tracks daily betting activity and no-bet days
"""

from datetime import datetime, timedelta
from decimal import Decimal


class DailyLog:
    def __init__(self):
        """Create a new daily log entry."""
        self.id = None
        self.date = datetime.now().strftime("%Y-%m-%d")
        self.total_bets = 0
        self.total_stake = Decimal('0.00')
        self.total_profit_loss = Decimal('0.00')
        self.is_no_bet_day = False
        self.no_bet_reason = ""  # From blueprint: "No-bet day detection and reason logging"
        self.notes = ""
        self.daily_stop_loss_hit = False
        self.daily_stop_win_hit = False
    
    def validate(self):
        """Validate daily log data."""
        errors = []
        
        if not self.date:
            errors.append("Date is required")
        
        if self.is_no_bet_day and not self.no_bet_reason:
            errors.append("No-bet reason is required for no-bet days")
        
        return errors
    
    def to_dict(self):
        """Convert to dictionary for database storage."""
        return {
            'date': self.date,
            'total_bets': self.total_bets,
            'total_stake': float(self.total_stake),
            'total_profit_loss': float(self.total_profit_loss),
            'is_no_bet_day': 1 if self.is_no_bet_day else 0,
            'no_bet_reason': self.no_bet_reason,
            'notes': self.notes,
            'daily_stop_loss_hit': 1 if self.daily_stop_loss_hit else 0,
            'daily_stop_win_hit': 1 if self.daily_stop_win_hit else 0
        }
    
    def display_summary(self):
        """Display daily log in readable format."""
        print("\n" + "="*50)
        print(f"DAILY LOG: {self.date}")
        print("="*50)
        
        if self.is_no_bet_day:
            print("📅 NO-BET DAY")
            print(f"Reason: {self.no_bet_reason}")
        else:
            print(f"Total Bets: {self.total_bets}")
            print(f"Total Stake: ${self.total_stake:.2f}")
            print(f"Total P/L: ${self.total_profit_loss:+.2f}")
            
            if self.daily_stop_loss_hit:
                print("🚨 DAILY STOP-LOSS HIT")
            if self.daily_stop_win_hit:
                print("🎯 DAILY STOP-WIN HIT")
        
        if self.notes:
            print(f"Notes: {self.notes}")
        print("="*50)


class DailyAnalyzer:
    """Analyzes daily betting patterns."""
    
    @staticmethod
    def calculate_daily_summary(bets, transactions, date_str):
        """
        Calculate daily summary from bets and transactions.
        
        Args:
            bets: List of bet objects for the day
            transactions: List of transaction objects for the day
            date_str: Date string in YYYY-MM-DD format
        """
        daily_log = DailyLog()
        daily_log.date = date_str
        
        if not bets:
            daily_log.is_no_bet_day = True
            daily_log.no_bet_reason = "No bets placed"
            return daily_log
        
        # Calculate daily totals
        daily_log.total_bets = len(bets)
        daily_log.total_stake = sum(bet.stake * bet.unit_value for bet in bets)
        daily_log.total_profit_loss = sum(bet.calculate_profit_loss() for bet in bets)
        
        # Check for daily stop-loss/stop-win
        from config import DAILY_STOP_LOSS, DAILY_STOP_WIN
        if daily_log.total_profit_loss <= -DAILY_STOP_LOSS:
            daily_log.daily_stop_loss_hit = True
        if daily_log.total_profit_loss >= DAILY_STOP_WIN:
            daily_log.daily_stop_win_hit = True
        
        return daily_log
    
    @staticmethod
    def detect_missing_days(dates_with_bets, start_date=None, end_date=None):
        """
        Detect days without bets between date range.
        
        Args:
            dates_with_bets: Set of dates (strings) that have bets
            start_date: Start date (datetime object)
            end_date: End date (datetime object, defaults to today)
        """
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            # Default to 30 days ago
            start_date = end_date - timedelta(days=30)
        
        missing_days = []
        current_date = start_date
        
        while current_date <= end_date:
            date_str = current_date.strftime("%Y-%m-%d")
            if date_str not in dates_with_bets:
                missing_days.append(date_str)
            current_date += timedelta(days=1)
        
        return missing_days
