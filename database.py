"""
DATABASE FILE - UPDATED FOR STAGE 3
Now includes daily_logs table for time-based tracking
"""

import sqlite3
import os
from config import DATABASE_NAME


class Database:
    def __init__(self):
        """Initialize database connection and create tables."""
        try:
            # Connect to SQLite database
            self.connection = sqlite3.connect(DATABASE_NAME)
            self.cursor = self.connection.cursor()
            
            # Enable foreign keys
            self.cursor.execute("PRAGMA foreign_keys = ON")
            
            # Create all tables
            self.create_tables()
            print(f"✅ Database '{DATABASE_NAME}' is ready!")
            
        except sqlite3.Error as e:
            print(f"❌ Database error: {e}")
            raise
    
    def create_tables(self):
        """Create all necessary tables for Stage 3."""
        print("🔨 Creating/updating database tables for Stage 3...")
        
        try:
            # Table 1: bets (from Stage 1, updated)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS bets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    sport TEXT NOT NULL,
                    league TEXT,
                    match TEXT NOT NULL,
                    market TEXT NOT NULL,
                    odds REAL NOT NULL,
                    stake REAL NOT NULL,
                    bet_type TEXT NOT NULL,
                    result TEXT,
                    profit_loss REAL DEFAULT 0,
                    notes TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            print("✅ bets table: Ready")
            
        except sqlite3.Error as e:
            print(f"❌ Error creating bets table: {e}")
        
        try:
            # Table 2: app_settings (updated)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS app_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    value TEXT,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            print("✅ app_settings table: Ready")
            
        except sqlite3.Error as e:
            print(f"❌ Error creating app_settings table: {e}")
        
        try:
            # Table 3: transactions (from Stage 2)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    transaction_type TEXT NOT NULL,
                    amount REAL NOT NULL,
                    reason TEXT,
                    purpose TEXT,
                    notes TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            print("✅ transactions table: Ready")
            
        except sqlite3.Error as e:
            print(f"❌ Error creating transactions table: {e}")
        
        try:
            # Table 4: daily_logs - NEW for Stage 3
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS daily_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT UNIQUE NOT NULL,
                    total_bets INTEGER DEFAULT 0,
                    total_stake REAL DEFAULT 0,
                    total_profit_loss REAL DEFAULT 0,
                    is_no_bet_day INTEGER DEFAULT 0,
                    no_bet_reason TEXT,
                    notes TEXT,
                    daily_stop_loss_hit INTEGER DEFAULT 0,
                    daily_stop_win_hit INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            print("✅ daily_logs table: Ready")
            
        except sqlite3.Error as e:
            print(f"❌ Error creating daily_logs table: {e}")
        
        try:
            # Table 5: bankroll - NEW FIX (Missing Table)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS bankroll (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    starting_balance REAL NOT NULL DEFAULT 1000.0,
                    current_balance REAL NOT NULL DEFAULT 1000.0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            print("✅ bankroll table: Ready")
            
        except sqlite3.Error as e:
            print(f"❌ Error creating bankroll table: {e}")
        
        # Insert default settings if they don't exist
        try:
            self.cursor.execute('''
                INSERT OR IGNORE INTO app_settings (key, value) 
                VALUES 
                ('unit_value', '1.0'),
                ('starting_balance', '0.0'),
                ('daily_stop_loss', '50.0'),
                ('daily_stop_win', '100.0')
            ''')
            self.connection.commit()
            print("✅ Default settings: Ready")
            
        except sqlite3.Error as e:
            print(f"❌ Error inserting default settings: {e}")
    
    def add_bet(self, bet_data):
        """Add a new bet to the database."""
        try:
            self.cursor.execute('''
                INSERT INTO bets 
                (date, sport, league, match, market, odds, stake, bet_type, result, profit_loss, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                bet_data.get('date'),
                bet_data.get('sport'),
                bet_data.get('league'),
                bet_data.get('match'),
                bet_data.get('market'),
                bet_data.get('odds'),
                bet_data.get('stake'),
                bet_data.get('bet_type'),
                bet_data.get('result'),
                bet_data.get('profit_loss', 0.0),
                bet_data.get('notes', '')
            ))
            
            self.connection.commit()
            bet_id = self.cursor.lastrowid
            return bet_id
            
        except sqlite3.Error as e:
            print(f"❌ Error saving bet: {e}")
            return None
    
    def get_all_bets(self):
        """Get all bets from the database."""
        try:
            self.cursor.execute('''
                SELECT * FROM bets ORDER BY date DESC
            ''')
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ Error fetching bets: {e}")
            return []
    
    def get_bet_count(self):
        """Get total number of bets in database."""
        try:
            self.cursor.execute('SELECT COUNT(*) FROM bets')
            return self.cursor.fetchone()[0]
        except sqlite3.Error as e:
            print(f"❌ Error counting bets: {e}")
            return 0
    
    def get_bets_by_date_range(self, start_date, end_date):
        """Get bets between two dates."""
        try:
            self.cursor.execute('''
                SELECT * FROM bets 
                WHERE date BETWEEN ? AND ?
                ORDER BY date
            ''', (start_date, end_date))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ Error fetching bets by date range: {e}")
            return []
    
    def get_bets_by_month(self, year, month):
        """Get bets for a specific month."""
        try:
            date_prefix = f"{year:04d}-{month:02d}"
            self.cursor.execute('''
                SELECT * FROM bets 
                WHERE date LIKE ?
                ORDER BY date
            ''', (f"{date_prefix}%",))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ Error fetching bets by month: {e}")
            return []
    
    def get_bets_by_year(self, year):
        """Get bets for a specific year."""
        try:
            self.cursor.execute('''
                SELECT * FROM bets 
                WHERE strftime('%Y', date) = ?
                ORDER BY date
            ''', (str(year),))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ Error fetching bets by year: {e}")
            return []
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.commit()
            self.connection.close()
            print("🔒 Database connection closed.")
