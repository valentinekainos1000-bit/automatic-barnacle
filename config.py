"""
APP CONFIGURATION FILE - UPDATED FOR STAGE 3
Added time-based tracking settings
"""

from decimal import Decimal

# Database settings
DATABASE_NAME = "betting_tracker.db"

# Betting units
DEFAULT_UNIT_VALUE = Decimal('1.00')  # 1 unit = $1.00 USD
MINIMUM_STAKE = Decimal('0.10')       # Minimum bet size in units
MAXIMUM_STAKE = Decimal('10.00')      # Maximum bet size in units

# Transaction limits
MINIMUM_DEPOSIT = Decimal('1.00')     # Minimum deposit amount
MINIMUM_WITHDRAWAL = Decimal('1.00')  # Minimum withdrawal amount

# Bet types
VALID_BET_TYPES = ["single", "combo", "system"]

# Bet results
VALID_RESULTS = ["win", "loss", "void", "cashout", "2UP"]

# Transaction types
TRANSACTION_TYPES = ["deposit", "withdrawal", "bet_settlement"]

# Sports categories
SPORTS_CATEGORIES = [
    "Football", "Basketball", "Baseball", "Hockey",
    "Tennis", "Golf", "Boxing/MMA", "Cricket",
    "Rugby", "Other"
]

# Bankroll limits
MINIMUM_STARTING_BANKROLL = Decimal('1.00')
MAXIMUM_STARTING_BANKROLL = Decimal('1000000.00')

# ========== STAGE 3 ADDITIONS ==========
# Daily tracking settings
DAILY_STOP_LOSS = Decimal('50.00')     # Daily stop-loss limit
DAILY_STOP_WIN = Decimal('100.00')     # Daily stop-win limit

# Odds ranges for analysis
ODDS_RANGES = [
    (1.0, 1.5, "Very Low"),
    (1.5, 2.0, "Low"),
    (2.0, 3.0, "Medium"),
    (3.0, 5.0, "High"),
    (5.0, 10.0, "Very High"),
    (10.0, float('inf'), "Extreme")
]

# Time periods for reports
REPORT_PERIODS = ["daily", "weekly", "monthly", "yearly"]

# ROI calculation settings
MINIMUM_BETS_FOR_ROI = 10  # Minimum bets to calculate meaningful ROI
