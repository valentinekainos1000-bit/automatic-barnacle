"""
ANALYTICS MODULE - STAGE 3
All time-based performance tracking and advanced analytics
"""

from decimal import Decimal
from datetime import datetime, timedelta
import pandas as pd
from models.daily_log import DailyLog, DailyAnalyzer
from config import ODDS_RANGES, MINIMUM_BETS_FOR_ROI


class Analytics:
    def __init__(self, database):
        """Initialize analytics with database connection."""
        self.db = database
    
    # ========== DAILY TRACKING ==========
    
    def get_daily_summary(self, date_str=None):
        """
        Get or create daily summary for a specific date.
        If date is None, uses today.
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        try:
            # Check if daily log exists
            self.db.cursor.execute(
                "SELECT * FROM daily_logs WHERE date = ?",
                (date_str,)
            )
            existing = self.db.cursor.fetchone()
            
            if existing:
                # Convert to DailyLog object
                daily_log = DailyLog()
                daily_log.id = existing[0]
                daily_log.date = existing[1]
                daily_log.total_bets = existing[2]
                daily_log.total_stake = Decimal(str(existing[3]))
                daily_log.total_profit_loss = Decimal(str(existing[4]))
                daily_log.is_no_bet_day = bool(existing[5])
                daily_log.no_bet_reason = existing[6] or ""
                daily_log.notes = existing[7] or ""
                daily_log.daily_stop_loss_hit = bool(existing[8])
                daily_log.daily_stop_win_hit = bool(existing[9])
                return daily_log
            
            # If doesn't exist, calculate from bets
            self.db.cursor.execute(
                "SELECT * FROM bets WHERE date LIKE ?",
                (f"{date_str}%",)
            )
            bets_data = self.db.cursor.fetchall()
            
            # For now, return empty log
            daily_log = DailyLog()
            daily_log.date = date_str
            daily_log.is_no_bet_day = len(bets_data) == 0
            daily_log.no_bet_reason = "No bets recorded" if len(bets_data) == 0 else ""
            return daily_log
            
        except Exception as e:
            print(f"❌ Error getting daily summary: {e}")
            return None
    
    def log_no_bet_day(self, date_str, reason, notes=""):
        """
        Log a no-bet day with reason.
        From blueprint: "No-bet day detection and reason logging"
        """
        try:
            # Check if already exists
            self.db.cursor.execute(
                "SELECT id FROM daily_logs WHERE date = ?",
                (date_str,)
            )
            if self.db.cursor.fetchone():
                return False, "Daily log already exists for this date"
            
            # Create new log
            daily_log = DailyLog()
            daily_log.date = date_str
            daily_log.is_no_bet_day = True
            daily_log.no_bet_reason = reason
            daily_log.notes = notes
            
            self.db.cursor.execute('''
                INSERT INTO daily_logs 
                (date, total_bets, total_stake, total_profit_loss, 
                 is_no_bet_day, no_bet_reason, notes,
                 daily_stop_loss_hit, daily_stop_win_hit)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                daily_log.date,
                daily_log.total_bets,
                float(daily_log.total_stake),
                float(daily_log.total_profit_loss),
                1 if daily_log.is_no_bet_day else 0,
                daily_log.no_bet_reason,
                daily_log.notes,
                1 if daily_log.daily_stop_loss_hit else 0,
                1 if daily_log.daily_stop_win_hit else 0
            ))
            
            self.db.connection.commit()
            log_id = self.db.cursor.lastrowid
            
            return True, f"✅ No-bet day logged (#{log_id})"
            
        except Exception as e:
            return False, f"❌ Error logging no-bet day: {str(e)}"
    
    def get_daily_activity(self, days=30):
        """Get daily activity for last N days."""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            self.db.cursor.execute('''
                SELECT date, total_bets, total_profit_loss, is_no_bet_day, no_bet_reason
                FROM daily_logs 
                WHERE date BETWEEN ? AND ?
                ORDER BY date DESC
            ''', (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")))
            
            return self.db.cursor.fetchall()
            
        except Exception as e:
            print(f"❌ Error getting daily activity: {e}")
            return []
    
    # ========== MONTHLY SUMMARIES ==========
    
    def get_monthly_summary(self, year=None, month=None):
        """
        Get monthly summary with ROI and net profit.
        From blueprint: "Monthly summaries with ROI and net profit"
        """
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month
        
        try:
            date_prefix = f"{year:04d}-{month:02d}"
            
            # Get all bets for the month
            self.db.cursor.execute('''
                SELECT * FROM bets 
                WHERE date LIKE ?
                ORDER BY date
            ''', (f"{date_prefix}%",))
            bets = self.db.cursor.fetchall()
            
            # Calculate monthly totals
            total_bets = len(bets)
            total_stake_usd = Decimal('0.00')
            total_profit_loss = Decimal('0.00')
            
            for bet in bets:
                total_stake_usd += Decimal(str(bet[7]))  # stake in units * 1 USD/unit
                total_profit_loss += Decimal(str(bet[10]))  # profit_loss
            
            # Calculate ROI (Return on Investment)
            # ROI = (Total Profit/Loss) / (Total Stake) * 100%
            roi = Decimal('0.00')
            if total_stake_usd > 0:
                roi = (total_profit_loss / total_stake_usd) * Decimal('100.00')
            
            # Get monthly transactions
            self.db.cursor.execute('''
                SELECT * FROM transactions 
                WHERE date LIKE ?
                ORDER BY date
            ''', (f"{date_prefix}%",))
            transactions = self.db.cursor.fetchall()
            
            # Calculate net cash flow
            net_cash_flow = Decimal('0.00')
            for txn in transactions:
                amount = Decimal(str(txn[3]))
                if txn[2] == 'deposit':
                    net_cash_flow += amount
                else:  # withdrawal
                    net_cash_flow -= amount
            
            return {
                'year': year,
                'month': month,
                'total_bets': total_bets,
                'total_stake_usd': total_stake_usd,
                'total_profit_loss': total_profit_loss,
                'roi_percent': roi,
                'net_cash_flow': net_cash_flow,
                'net_profit': total_profit_loss + net_cash_flow,
                'bets': bets,
                'transactions': transactions
            }
            
        except Exception as e:
            print(f"❌ Error getting monthly summary: {e}")
            return None
    
    def get_all_monthly_summaries(self):
        """Get summaries for all months with data."""
        try:
            # Get distinct year-months from bets
            self.db.cursor.execute('''
                SELECT DISTINCT strftime('%Y-%m', date) as year_month
                FROM bets 
                ORDER BY year_month DESC
            ''')
            months = self.db.cursor.fetchall()
            
            summaries = []
            for month_str in months:
                year_month = month_str[0]
                year, month = map(int, year_month.split('-'))
                summary = self.get_monthly_summary(year, month)
                if summary:
                    summaries.append(summary)
            
            return summaries
            
        except Exception as e:
            print(f"❌ Error getting all monthly summaries: {e}")
            return []
    
    # ========== YEARLY PERFORMANCE REPORTS ==========
    
    def get_yearly_summary(self, year=None):
        """
        Get yearly performance report.
        From blueprint: "Yearly performance report with graphs"
        """
        if year is None:
            year = datetime.now().year
        
        try:
            # Get all bets for the year
            self.db.cursor.execute('''
                SELECT * FROM bets 
                WHERE strftime('%Y', date) = ?
                ORDER BY date
            ''', (str(year),))
            bets = self.db.cursor.fetchall()
            
            # Calculate yearly totals
            total_bets = len(bets)
            total_stake_usd = Decimal('0.00')
            total_profit_loss = Decimal('0.00')
            
            for bet in bets:
                total_stake_usd += Decimal(str(bet[7]))  # stake
                total_profit_loss += Decimal(str(bet[10]))  # profit_loss
            
            # Calculate ROI
            roi = Decimal('0.00')
            if total_stake_usd > 0:
                roi = (total_profit_loss / total_stake_usd) * Decimal('100.00')
            
            # Get monthly breakdown
            monthly_data = []
            for month in range(1, 13):
                month_summary = self.get_monthly_summary(year, month)
                if month_summary and month_summary['total_bets'] > 0:
                    monthly_data.append(month_summary)
            
            # Calculate win rate
            winning_bets = sum(1 for bet in bets if Decimal(str(bet[10])) > 0)
            win_rate = Decimal('0.00')
            if total_bets > 0:
                win_rate = (Decimal(str(winning_bets)) / Decimal(str(total_bets))) * Decimal('100.00')
            
            # Calculate average odds
            avg_odds = Decimal('0.00')
            if total_bets > 0:
                total_odds = sum(Decimal(str(bet[6])) for bet in bets)
                avg_odds = total_odds / Decimal(str(total_bets))
            
            return {
                'year': year,
                'total_bets': total_bets,
                'total_stake_usd': total_stake_usd,
                'total_profit_loss': total_profit_loss,
                'roi_percent': roi,
                'win_rate_percent': win_rate,
                'avg_odds': avg_odds,
                'winning_bets': winning_bets,
                'losing_bets': total_bets - winning_bets,
                'monthly_data': monthly_data,
                'bets': bets
            }
            
        except Exception as e:
            print(f"❌ Error getting yearly summary: {e}")
            return None
    
    # ========== ADVANCED ANALYTICS ==========
    
    def performance_by_sport(self):
        """Analyze performance by sport."""
        try:
            self.db.cursor.execute('''
                SELECT sport, 
                       COUNT(*) as total_bets,
                       SUM(stake) as total_stake,
                       SUM(profit_loss) as total_pl,
                       AVG(odds) as avg_odds,
                       SUM(CASE WHEN profit_loss > 0 THEN 1 ELSE 0 END) as wins
                FROM bets 
                WHERE result IS NOT NULL
                GROUP BY sport
                ORDER BY total_pl DESC
            ''')
            
            results = self.db.cursor.fetchall()
            
            # Calculate ROI for each sport
            analysis = []
            for row in results:
                sport, total_bets, total_stake, total_pl, avg_odds, wins = row
                
                roi = Decimal('0.00')
                if total_stake and total_stake > 0:
                    roi = (Decimal(str(total_pl)) / Decimal(str(total_stake))) * Decimal('100.00')
                
                win_rate = Decimal('0.00')
                if total_bets > 0:
                    win_rate = (Decimal(str(wins)) / Decimal(str(total_bets))) * Decimal('100.00')
                
                analysis.append({
                    'sport': sport,
                    'total_bets': total_bets,
                    'total_stake': Decimal(str(total_stake)),
                    'total_pl': Decimal(str(total_pl)),
                    'roi_percent': roi,
                    'win_rate_percent': win_rate,
                    'avg_odds': Decimal(str(avg_odds)) if avg_odds else Decimal('0.00')
                })
            
            return analysis
            
        except Exception as e:
            print(f"❌ Error analyzing performance by sport: {e}")
            return []
    
    def odds_range_analysis(self):
        """Analyze performance by odds range."""
        try:
            self.db.cursor.execute('''
                SELECT odds, profit_loss, result
                FROM bets 
                WHERE result IS NOT NULL AND result != 'void'
            ''')
            
            bets = self.db.cursor.fetchall()
            
            analysis = []
            for odds_range in ODDS_RANGES:
                low, high, label = odds_range
                
                range_bets = [
                    bet for bet in bets 
                    if low <= Decimal(str(bet[0])) < high
                ]
                
                if not range_bets:
                    continue
                
                total_bets = len(range_bets)
                wins = sum(1 for bet in range_bets if bet[2] == 'win')
                total_pl = sum(Decimal(str(bet[1])) for bet in range_bets)
                
                win_rate = Decimal('0.00')
                if total_bets > 0:
                    win_rate = (Decimal(str(wins)) / Decimal(str(total_bets))) * Decimal('100.00')
                
                analysis.append({
                    'range_label': label,
                    'odds_range': f"{low:.1f}-{high:.1f}",
                    'total_bets': total_bets,
                    'wins': wins,
                    'total_pl': total_pl,
                    'win_rate_percent': win_rate
                })
            
            return analysis
            
        except Exception as e:
            print(f"❌ Error analyzing odds ranges: {e}")
            return []
    
    def single_vs_combo_analysis(self):
        """Compare single vs combo bet performance."""
        try:
            self.db.cursor.execute('''
                SELECT bet_type,
                       COUNT(*) as total_bets,
                       SUM(stake) as total_stake,
                       SUM(profit_loss) as total_pl,
                       AVG(odds) as avg_odds,
                       SUM(CASE WHEN profit_loss > 0 THEN 1 ELSE 0 END) as wins
                FROM bets 
                WHERE result IS NOT NULL
                GROUP BY bet_type
            ''')
            
            results = self.db.cursor.fetchall()
            
            analysis = []
            for row in results:
                bet_type, total_bets, total_stake, total_pl, avg_odds, wins = row
                
                roi = Decimal('0.00')
                if total_stake and total_stake > 0:
                    roi = (Decimal(str(total_pl)) / Decimal(str(total_stake))) * Decimal('100.00')
                
                win_rate = Decimal('0.00')
                if total_bets > 0:
                    win_rate = (Decimal(str(wins)) / Decimal(str(total_bets))) * Decimal('100.00')
                
                analysis.append({
                    'bet_type': bet_type,
                    'total_bets': total_bets,
                    'total_stake': Decimal(str(total_stake)),
                    'total_pl': Decimal(str(total_pl)),
                    'roi_percent': roi,
                    'win_rate_percent': win_rate,
                    'avg_odds': Decimal(str(avg_odds)) if avg_odds else Decimal('0.00')
                })
            
            return analysis
            
        except Exception as e:
            print(f"❌ Error analyzing bet types: {e}")
            return []
    
    def generate_performance_report(self, period="monthly"):
        """
        Generate comprehensive performance report.
        
        Args:
            period: "daily", "weekly", "monthly", or "yearly"
        """
        try:
            report = {
                'period': period,
                'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'summary': {},
                'analytics': {}
            }
            
            if period == "daily":
                today = datetime.now().strftime("%Y-%m-%d")
                daily = self.get_daily_summary(today)
                report['summary'] = {
                    'date': today,
                    'total_bets': daily.total_bets if daily else 0,
                    'total_pl': daily.total_profit_loss if daily else Decimal('0.00'),
                    'is_no_bet_day': daily.is_no_bet_day if daily else False
                }
                
            elif period == "monthly":
                monthly = self.get_monthly_summary()
                if monthly:
                    report['summary'] = {
                        'year': monthly['year'],
                        'month': monthly['month'],
                        'total_bets': monthly['total_bets'],
                        'total_pl': monthly['total_profit_loss'],
                        'roi_percent': monthly['roi_percent'],
                        'net_profit': monthly['net_profit']
                    }
                    
            elif period == "yearly":
                yearly = self.get_yearly_summary()
                if yearly:
                    report['summary'] = {
                        'year': yearly['year'],
                        'total_bets': yearly['total_bets'],
                        'total_pl': yearly['total_profit_loss'],
                        'roi_percent': yearly['roi_percent'],
                        'win_rate': yearly['win_rate_percent']
                    }
            
            # Add advanced analytics
            report['analytics']['by_sport'] = self.performance_by_sport()
            report['analytics']['by_odds_range'] = self.odds_range_analysis()
            report['analytics']['by_bet_type'] = self.single_vs_combo_analysis()
            
            return report
            
        except Exception as e:
            print(f"❌ Error generating performance report: {e}")
            return None     # ========== RISK & DRAWDOWN ANALYSIS ==========
    
    def calculate_drawdown(self):
        """
        Calculate drawdown analysis - maximum loss from peak to trough.
        From blueprint: "Drawdown and risk exposure analysis"
        """
        try:
            # Get all bets in chronological order with profit/loss
            self.db.cursor.execute('''
                SELECT date, profit_loss 
                FROM bets 
                WHERE result IS NOT NULL 
                ORDER BY date
            ''')
            bets = self.db.cursor.fetchall()
            
            if not bets:
                return {
                    'max_drawdown': Decimal('0.00'),
                    'current_drawdown': Decimal('0.00'),
                    'recovery_needed': Decimal('0.00'),
                    'drawdown_periods': []
                }
            
            # Calculate running balance
            running_balance = Decimal('0.00')
            peak_balance = Decimal('0.00')
            max_drawdown = Decimal('0.00')
            drawdown_periods = []
            current_drawdown_start = None
            current_drawdown = Decimal('0.00')
            
            for i, bet in enumerate(bets):
                date, profit_loss = bet
                running_balance += Decimal(str(profit_loss))
                
                # Update peak balance
                if running_balance > peak_balance:
                    peak_balance = running_balance
                    current_drawdown_start = None
                    current_drawdown = Decimal('0.00')
                
                # Calculate drawdown from peak
                drawdown = peak_balance - running_balance
                if drawdown > Decimal('0.00'):
                    if current_drawdown_start is None:
                        current_drawdown_start = date
                    current_drawdown = drawdown
                    
                    # Track if this is a new maximum drawdown
                    if drawdown > max_drawdown:
                        max_drawdown = drawdown
                    
                    # End of drawdown period if we recover
                elif current_drawdown_start is not None:
                    drawdown_periods.append({
                        'start': current_drawdown_start,
                        'end': date,
                        'max_drawdown': current_drawdown
                    })
                    current_drawdown_start = None
                    current_drawdown = Decimal('0.00')
            
            # Add current drawdown if still in one
            if current_drawdown_start is not None:
                drawdown_periods.append({
                    'start': current_drawdown_start,
                    'end': bets[-1][0],  # Last date
                    'max_drawdown': current_drawdown
                })
            
            # Calculate recovery needed (profit needed to get back to peak)
            recovery_needed = peak_balance - running_balance
            
            return {
                'max_drawdown': max_drawdown,
                'current_drawdown': current_drawdown,
                'peak_balance': peak_balance,
                'current_balance': running_balance,
                'recovery_needed': recovery_needed,
                'drawdown_periods': drawdown_periods[:10],  # Last 10 periods
                'total_drawdown_periods': len(drawdown_periods)
            }
            
        except Exception as e:
            print(f"❌ Error calculating drawdown: {e}")
            return None
    
    def calculate_risk_exposure(self):
        """
        Calculate risk exposure metrics.
        """
        try:
            # Get recent bets for analysis (last 30 days)
            thirty_days_ago = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
            
            self.db.cursor.execute('''
                SELECT stake, odds, result, profit_loss
                FROM bets 
                WHERE date >= ? AND result IS NOT NULL
            ''', (thirty_days_ago,))
            
            recent_bets = self.db.cursor.fetchall()
            
            if not recent_bets:
                return {
                    'avg_stake': Decimal('0.00'),
                    'max_stake': Decimal('0.00'),
                    'total_exposure': Decimal('0.00'),
                    'risk_per_bet': Decimal('0.00'),
                    'avg_odds': Decimal('0.00')
                }
            
            # Calculate risk metrics
            stakes = [Decimal(str(bet[0])) for bet in recent_bets]
            odds = [Decimal(str(bet[1])) for bet in recent_bets]
            profits = [Decimal(str(bet[3])) for bet in recent_bets]
            
            avg_stake = sum(stakes) / len(stakes)
            max_stake = max(stakes)
            total_exposure = sum(stakes)  # In units
            avg_odds = sum(odds) / len(odds)
            
            # Calculate average risk per bet (stake * probability of loss)
            # Simplified: probability of loss = 1 / odds
            total_risk = Decimal('0.00')
            for stake, odd in zip(stakes, odds):
                prob_loss = Decimal('1.0') / odd
                total_risk += stake * prob_loss
            
            avg_risk_per_bet = total_risk / len(stakes)
            
            return {
                'avg_stake': avg_stake,
                'max_stake': max_stake,
                'total_exposure': total_exposure,
                'avg_risk_per_bet': avg_risk_per_bet,
                'avg_odds': avg_odds,
                'bets_analyzed': len(recent_bets),
                'period_days': 30
            }
            
        except Exception as e:
            print(f"❌ Error calculating risk exposure: {e}")
            return None
    
    def generate_advanced_report(self):
        """
        Generate comprehensive advanced analytics report.
        Includes all analytics from the blueprint.
        """
        try:
            report = {
                'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'performance_by_sport': self.performance_by_sport(),
                'odds_range_analysis': self.odds_range_analysis(),
                'single_vs_combo': self.single_vs_combo_analysis(),
                'drawdown_analysis': self.calculate_drawdown(),
                'risk_exposure': self.calculate_risk_exposure(),
                'monthly_summaries': self.get_all_monthly_summaries(),
                'yearly_summary': self.get_yearly_summary()
            }
            
            return report
            
        except Exception as e:
            print(f"❌ Error generating advanced report: {e}")
            return None
