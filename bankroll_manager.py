"""
Bankroll Manager - Handles all bankroll operations
"""

from decimal import Decimal
from datetime import datetime


class BankrollManager:
    """Manages bankroll and transactions."""
    
    def __init__(self, db):
        self.db = db
    
    def is_bankroll_set(self):
        """Check if bankroll has been initialized."""
        self.db.cursor.execute("SELECT COUNT(*) FROM bankroll")
        return self.db.cursor.fetchone()[0] > 0
    
    def get_bankroll_summary(self):
        """Get current bankroll summary."""
        from models.bankroll import Bankroll
        
        # Check if bankroll exists
        self.db.cursor.execute("SELECT COUNT(*) FROM bankroll")
        if self.db.cursor.fetchone()[0] == 0:
            # Create initial bankroll if none exists
            print("[DEBUG] Creating initial bankroll with $1000")
            self.db.cursor.execute(
                "INSERT INTO bankroll (starting_balance, current_balance) VALUES (?, ?)",
                (1000.0, 1000.0)
            )
            self.db.conn.commit()
        
        self.db.cursor.execute("SELECT * FROM bankroll ORDER BY id DESC LIMIT 1")
        row = self.db.cursor.fetchone()
        
        if row:
            return Bankroll(
                id=row[0],
                starting_balance=row[1],  # Already a Decimal
                current_balance=row[2],   # Already a Decimal
                created_at=row[3]
            )
        return None
    
    def record_deposit(self, amount, reason, notes):
        """Record a deposit."""
        try:
            # Get current bankroll
            bankroll = self.get_bankroll_summary()
            if not bankroll:
                return False, "Bankroll not set"
            
            # Update bankroll
            new_balance = bankroll.current_balance + Decimal(str(amount))
            self.db.cursor.execute(
                "UPDATE bankroll SET current_balance = ? WHERE id = ?",
                (new_balance, bankroll.id)
            )
            
            # Record transaction
            self.db.cursor.execute(
                """INSERT INTO transactions 
                (date, transaction_type, amount, reason, purpose, notes) 
                VALUES (?, ?, ?, ?, ?, ?)""",
                (datetime.now(), "deposit", amount, reason, None, notes)
            )
            
            self.db.conn.commit()
            return True, f"Deposit of ${amount} recorded"
            
        except Exception as e:
            return False, str(e)
    
    def record_withdrawal(self, amount, purpose, notes):
        """Record a withdrawal."""
        try:
            # Get current bankroll
            bankroll = self.get_bankroll_summary()
            if not bankroll:
                return False, "Bankroll not set"
            
            # Check sufficient funds
            if bankroll.current_balance < Decimal(str(amount)):
                return False, "Insufficient funds"
            
            # Update bankroll
            new_balance = bankroll.current_balance - Decimal(str(amount))
            self.db.cursor.execute(
                "UPDATE bankroll SET current_balance = ? WHERE id = ?",
                (new_balance, bankroll.id)
            )
            
            # Record transaction
            self.db.cursor.execute(
                """INSERT INTO transactions 
                (date, transaction_type, amount, reason, purpose, notes) 
                VALUES (?, ?, ?, ?, ?, ?)""",
                (datetime.now(), "withdrawal", amount, None, purpose, notes)
            )
            
            self.db.conn.commit()
            return True, f"Withdrawal of ${amount} recorded"
            
        except Exception as e:
            return False, str(e)
    
    def update_bankroll_from_bet(self, profit_loss):
        """Update bankroll after a bet."""
        try:
            bankroll = self.get_bankroll_summary()
            if not bankroll:
                return False, "Bankroll not set"
            
            new_balance = bankroll.current_balance + Decimal(str(profit_loss))
            self.db.cursor.execute(
                "UPDATE bankroll SET current_balance = ? WHERE id = ?",
                (new_balance, bankroll.id)
            )
            self.db.conn.commit()
            return True, "Bankroll updated"
            
        except Exception as e:
            return False, str(e)
    
    def get_transaction_history(self, limit=100):
        """Get transaction history."""
        self.db.cursor.execute(
            """SELECT * FROM transactions 
            ORDER BY date DESC 
            LIMIT ?""",
            (limit,)
        )
        return self.db.cursor.fetchall()
    
    def get_profit_loss(self):
        """Calculate total profit/loss."""
        bankroll = self.get_bankroll_summary()
        if not bankroll:
            return Decimal('0.00')
        
        return bankroll.current_balance - bankroll.starting_balance
