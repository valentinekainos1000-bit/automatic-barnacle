"""
BANKROLL MANAGER - SIMPLIFIED VERSION
"""

from decimal import Decimal
from datetime import datetime
from models.bankroll import Bankroll
from models.transaction import Transaction
from config import MINIMUM_DEPOSIT, MINIMUM_WITHDRAWAL, MINIMUM_STARTING_BANKROLL, MAXIMUM_STARTING_BANKROLL


class BankrollManager:
    def __init__(self, database):
        """Initialize with database connection."""
        self.db = database
        self.bankroll = None
        self.load_or_create_bankroll()
    
    def load_or_create_bankroll(self):
        """
        Load existing bankroll OR ask user to set starting bankroll.
        """
        try:
            # Check if we have any deposits
            self.db.cursor.execute("SELECT COUNT(*) FROM transactions WHERE transaction_type = 'deposit'")
            has_deposits = self.db.cursor.fetchone()[0] > 0

            # If we have deposits, load existing bankroll
            if has_deposits:
                self.bankroll = self.load_bankroll()
                return
            
            # No existing data - ask user for starting bankroll
            print("\n" + "="*50)
            print("🏦 INITIAL BANKROLL SETUP")
            print("="*50)
            print("No existing bankroll found.")
            print(f"Please enter your starting bankroll amount.")
            print(f"Minimum: ${MINIMUM_STARTING_BANKROLL:.2f}")
            print(f"Maximum: ${MAXIMUM_STARTING_BANKROLL:.2f}")
            print("="*50)
            
            while True:
                try:
                    starting_input = input("\nEnter starting bankroll amount ($): ").strip()
                    starting_balance = Decimal(starting_input)
                    
                    if starting_balance < MINIMUM_STARTING_BANKROLL:
                        print(f"❌ Minimum starting bankroll is ${MINIMUM_STARTING_BANKROLL:.2f}")
                        continue
                    
                    if starting_balance > MAXIMUM_STARTING_BANKROLL:
                        print(f"❌ Maximum starting bankroll is ${MAXIMUM_STARTING_BANKROLL:.2f}")
                        continue
                    
                    # Create bankroll
                    self.bankroll = Bankroll(starting_balance)
                    
                    # Record as initial deposit
                    self.record_initial_deposit(starting_balance)
                    
                    print(f"\n✅ Starting bankroll set to: ${starting_balance:.2f}")
                    return
                    
                except Exception:
                    print("❌ Invalid amount. Please enter a valid number (e.g., 1.00)")
                    
        except Exception as e:
            print(f"❌ Error during bankroll setup: {str(e)}")
    
    def record_initial_deposit(self, amount):
        """Record the initial starting bankroll."""
        try:
            self.db.cursor.execute('''
                INSERT INTO transactions 
                (date, transaction_type, amount, reason, purpose, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "deposit",
                float(amount),
                "Initial bankroll setup",
                "",
                "Starting balance"
            ))
            self.db.connection.commit()
        except Exception:
            pass  # Continue anyway
    
    def load_bankroll(self):
        """Load bankroll from existing records."""
        try:
            # Get first deposit as starting balance
            self.db.cursor.execute('''
                SELECT amount FROM transactions 
                WHERE transaction_type = 'deposit' 
                ORDER BY date ASC 
                LIMIT 1
            ''')
            first_deposit = self.db.cursor.fetchone()
            
            if not first_deposit:
                starting_balance = Decimal('0.00')
            else:
                starting_balance = Decimal(str(first_deposit[0]))
            
            # Create bankroll
            bankroll = Bankroll(starting_balance)
            
            # Calculate current balance
            self.db.cursor.execute('SELECT SUM(amount) FROM transactions WHERE transaction_type = "deposit"')
            deposits = self.db.cursor.fetchone()[0] or 0
            
            self.db.cursor.execute('SELECT SUM(amount) FROM transactions WHERE transaction_type = "withdrawal"')
            withdrawals = self.db.cursor.fetchone()[0] or 0
            
            self.db.cursor.execute('SELECT SUM(profit_loss) FROM bets WHERE result IS NOT NULL')
            bets_profit = self.db.cursor.fetchone()[0] or 0
            
            bankroll.current_balance = Decimal(str(deposits)) - Decimal(str(withdrawals)) + Decimal(str(bets_profit))
            
            return bankroll
            
        except Exception:
            return Bankroll(Decimal('0.00'))
    
    def record_deposit(self, amount, reason, notes=""):
        """Record a deposit."""
        try:
            amount_decimal = Decimal(str(amount))
            
            if amount_decimal < MINIMUM_DEPOSIT:
                return False, f"Minimum deposit is ${MINIMUM_DEPOSIT:.2f}"
            
            # Save to database
            self.db.cursor.execute('''
                INSERT INTO transactions 
                (date, transaction_type, amount, reason, purpose, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "deposit",
                float(amount_decimal),
                reason,
                "",
                notes
            ))
            
            # Update bankroll
            if self.bankroll:
                success, message = self.bankroll.deposit(amount_decimal, reason)
            else:
                self.bankroll = Bankroll(amount_decimal)
                success, message = True, f"Bankroll created with ${amount_decimal:.2f}"
            
            self.db.connection.commit()
            return True, f"✅ Deposit recorded. {message}"
            
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def record_withdrawal(self, amount, purpose, notes=""):
        """Record a withdrawal."""
        try:
            amount_decimal = Decimal(str(amount))
            
            if amount_decimal < MINIMUM_WITHDRAWAL:
                return False, f"Minimum withdrawal is ${MINIMUM_WITHDRAWAL:.2f}"
            
            if not self.bankroll or amount_decimal > self.bankroll.get_balance():
                return False, f"Insufficient funds"
            
            # Save to database
            self.db.cursor.execute('''
                INSERT INTO transactions 
                (date, transaction_type, amount, reason, purpose, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "withdrawal",
                float(amount_decimal),
                "",
                purpose,
                notes
            ))
            
            # Update bankroll
            success, message = self.bankroll.withdraw(amount_decimal, purpose)
            
            self.db.connection.commit()
            return True, f"✅ Withdrawal recorded. {message}"
            
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def get_transaction_history(self, limit=50):
        """Get recent transactions."""
        try:
            self.db.cursor.execute('SELECT * FROM transactions ORDER BY date DESC LIMIT ?', (limit,))
            return self.db.cursor.fetchall()
        except Exception:
            return []
    
    def get_bankroll_summary(self):
        """Get bankroll summary."""
        return self.bankroll
    
    def is_bankroll_set(self):
        """Check if bankroll is set."""
        return self.bankroll is not None and self.bankroll.get_balance() > Decimal('0.00')
