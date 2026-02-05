"""
BET MODEL FILE
This defines what a "bet" is in our app.
Think of this as a template for creating bet objects.
"""

from datetime import datetime
from config import VALID_BET_TYPES, VALID_RESULTS, SPORTS_CATEGORIES


class Bet:
    def __init__(self):
        """Create a new bet with default values."""
        self.id = None
        self.date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.sport = ""
        self.league = ""
        self.match = ""
        self.market = ""
        self.odds = 0.0
        self.stake = 0.0
        self.bet_type = "single"
        self.result = None  # Can be None if bet is pending
        self.profit_loss = 0.0
        self.notes = ""
    
    def validate(self):
        """Check if all required fields are filled correctly."""
        errors = []
        
        if not self.sport:
            errors.append("Sport is required")
        elif self.sport not in SPORTS_CATEGORIES:
            errors.append(f"Sport must be one of: {', '.join(SPORTS_CATEGORIES)}")
        
        if not self.match:
            errors.append("Match/Event name is required")
        
        if not self.market:
            errors.append("Betting market is required (e.g., 'Over 2.5 Goals')")
        
        if self.odds <= 1.0:
            errors.append("Odds must be greater than 1.0")
        
        if self.stake <= 0:
            errors.append("Stake must be greater than 0")
        
        if self.bet_type not in VALID_BET_TYPES:
            errors.append(f"Bet type must be one of: {', '.join(VALID_BET_TYPES)}")
        
        if self.result and self.result not in VALID_RESULTS:
            errors.append(f"Result must be one of: {', '.join(VALID_RESULTS)}")
        
        return errors
    
    def to_dict(self):
        """Convert bet object to dictionary for database storage."""
        return {
            'date': self.date,
            'sport': self.sport,
            'league': self.league,
            'match': self.match,
            'market': self.market,
            'odds': self.odds,
            'stake': self.stake,
            'bet_type': self.bet_type,
            'result': self.result,
            'notes': self.notes
        }
    
    def display_summary(self):
        """Display bet information in a readable format."""
        print("\n" + "="*50)
        print("BET SUMMARY")
        print("="*50)
        print(f"Date/Time: {self.date}")
        print(f"Sport: {self.sport}")
        if self.league:
            print(f"League: {self.league}")
        print(f"Match: {self.match}")
        print(f"Market: {self.market}")
        print(f"Odds: {self.odds:.2f}")
        print(f"Stake: {self.stake:.2f} units")
        print(f"Type: {self.bet_type}")
        print(f"Result: {self.result if self.result else 'Pending'}")
        if self.notes:
            print(f"Notes: {self.notes}")
        print("="*50)
