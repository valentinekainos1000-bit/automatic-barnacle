"""
BANKROLL MODEL - REVISED
Now accepts starting balance as parameter, no defaults
"""

from decimal import Decimal
from datetime import datetime


class Bankroll:
    def __init__(self, starting_balance):
        """
        Initialize bankroll with user-provided starting balance.
        
        Args:
            starting_balance: Decimal - The initial bankroll amount set by user
        """
        self.starting_balance = Decimal(str(starting_balance))
        self.current_balance = self.starting_balance
        self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def deposit(self, amount, reason=""):
        """Add money to bankroll."""
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= Decimal('0.00'):
                return False, "Deposit amount must be positive"
            
            self.current_balance += amount_decimal
            self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return True, f"Deposited ${amount_decimal:.2f}. New balance: ${self.current_balance:.2f}"
            
        except Exception as e:
            return False, f"Error processing deposit: {str(e)}"
    
    def withdraw(self, amount, purpose=""):
        """Remove money from bankroll."""
        try:
            amount_decimal = Decimal(str(amount))
            
            if amount_decimal <= Decimal('0.00'):
                return False, "Withdrawal amount must be positive"
            
            if amount_decimal > self.current_balance:
                return False, f"Insufficient funds. Available: ${self.current_balance:.2f}"
            
            self.current_balance -= amount_decimal
            self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return True, f"Withdrew ${amount_decimal:.2f}. New balance: ${self.current_balance:.2f}"
            
        except Exception as e:
            return False, f"Error processing withdrawal: {str(e)}"
    
    def update_from_bet(self, profit_loss):
        """Update bankroll after bet settlement."""
        try:
            profit_loss_decimal = Decimal(str(profit_loss))
            self.current_balance += profit_loss_decimal
            self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return True, f"Bankroll updated by ${profit_loss_decimal:+.2f}. New balance: ${self.current_balance:.2f}"
            
        except Exception as e:
            return False, f"Error updating bankroll from bet: {str(e)}"
    
    def get_balance(self):
        """Get current balance."""
        return self.current_balance
    
    def get_profit_loss(self):
        """Calculate total profit/loss from starting balance."""
        return self.current_balance - self.starting_balance
    
    def display_summary(self):
        """Display bankroll summary."""
        try:
            profit_loss = self.get_profit_loss()
            profit_color = "🟢" if profit_loss >= Decimal('0.00') else "🔴"
            
            print("\n" + "="*50)
            print("💰 BANKROLL SUMMARY")
            print("="*50)
            print(f"Starting Balance: ${self.starting_balance:.2f}")
            print(f"Current Balance:  ${self.current_balance:.2f}")
            print(f"Total P/L:        {profit_color} ${profit_loss:+.2f}")
            print(f"Last Updated:     {self.last_updated}")
            print("="*50)
            
        except Exception as e:
            print(f"❌ Error displaying bankroll summary: {str(e)}")
