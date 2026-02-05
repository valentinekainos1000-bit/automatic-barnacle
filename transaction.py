"""
TRANSACTION MODEL
Handles deposits and withdrawals (from blueprint: "Deposit logging with date, amount, and reason")
"""

from datetime import datetime
from decimal import Decimal
from config import TRANSACTION_TYPES


class Transaction:
    def __init__(self):
        """Create a new transaction with default values."""
        self.id = None
        self.date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.transaction_type = ""  # deposit or withdrawal
        self.amount = Decimal('0.00')
        self.reason = ""  # For deposits (from blueprint: "reason")
        self.purpose = ""  # For withdrawals (from blueprint: "purpose")
        self.notes = ""
    
    def validate(self):
        """Validate transaction data."""
        errors = []
        
        if self.transaction_type not in TRANSACTION_TYPES[:2]:  # Only deposit/withdrawal
            errors.append(f"Transaction type must be 'deposit' or 'withdrawal'")
        
        if self.amount <= Decimal('0.00'):
            errors.append("Amount must be greater than 0")
        
        if self.transaction_type == "deposit" and not self.reason:
            errors.append("Deposit reason is required (e.g., 'Monthly funding')")
        
        if self.transaction_type == "withdrawal" and not self.purpose:
            errors.append("Withdrawal purpose is required (e.g., 'Profit taking')")
        
        return errors
    
    def to_dict(self):
        """Convert to dictionary for database storage."""
        return {
            'date': self.date,
            'transaction_type': self.transaction_type,
            'amount': float(self.amount),  # SQLite doesn't support Decimal directly
            'reason': self.reason,
            'purpose': self.purpose,
            'notes': self.notes
        }
    
    def display_summary(self):
        """Display transaction in readable format."""
        print("\n" + "="*50)
        print("TRANSACTION SUMMARY")
        print("="*50)
        print(f"Date/Time: {self.date}")
        print(f"Type: {self.transaction_type.upper()}")
        print(f"Amount: ${self.amount:.2f}")
        
        if self.transaction_type == "deposit":
            print(f"Reason: {self.reason}")
        elif self.transaction_type == "withdrawal":
            print(f"Purpose: {self.purpose}")
        
        if self.notes:
            print(f"Notes: {self.notes}")
        print("="*50)
