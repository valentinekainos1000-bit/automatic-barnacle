"""
MAIN APPLICATION FILE - UPDATED FOR STAGE 3
Now includes time-based performance tracking and analytics
"""

import sys
from decimal import Decimal
from data.database import Database
from data.bankroll_manager import BankrollManager
from data.analytics import Analytics  # NEW for Stage 3
from models.bet import Bet
from utils.helpers import (
    safe_input, wait_for_exit, clear_screen, format_money,
    format_percentage, get_current_date, get_month_name,
    create_progress_bar, print_table
)
from config import SPORTS_CATEGORIES, VALID_BET_TYPES, VALID_RESULTS


def main_menu(bankroll_manager, analytics):
    """Display the main menu and handle user choices."""
    clear_screen()
    
    print("🏆 BETTING TRACKER APP - STAGE 3")
    print("="*60)
    print("📊 TIME-BASED PERFORMANCE TRACKING")
    print("="*60)
    
    # Show current bankroll if set
    if bankroll_manager.is_bankroll_set():
        bankroll = bankroll_manager.get_bankroll_summary()
        print(f"Current Bankroll: {format_money(bankroll.get_balance())}")
        print(f"Today's Date: {get_current_date()}")
    else:
        print("⚠️  Bankroll not set yet")
    
    print("="*60)
    print("💰 BANKROLL MANAGEMENT")
    print("  1. Add a new bet")
    print("  2. View all bets")
    print("  3. View bankroll summary")
    print("  4. Make a deposit")
    print("  5. Make a withdrawal")
    print("  6. View transaction history")
    print("📊 TIME-BASED ANALYTICS")
    print("  7. Daily activity log")
    print("  8. Log no-bet day")
    print("  9. Monthly summary")
    print(" 10. Yearly performance report")
    print(" 11. Advanced analytics")
    print(" 12. Statistics dashboard")
    print("💾 SYSTEM")
    print(" 13. Exit")
    print("="*60)
    
    return safe_input("Choose an option (1-13): ", int, 0)


def add_new_bet(db, bankroll_manager):
    """Guide user through adding a new bet."""
    try:
        clear_screen()
        print("➕ ADD NEW BET")
        print("-"*30)
        
        # Check if bankroll is set
        if not bankroll_manager.is_bankroll_set():
            print("❌ Please set your bankroll first (make an initial deposit)")
            wait_for_exit()
            return
        
        # Show current bankroll
        bankroll = bankroll_manager.get_bankroll_summary()
        print(f"Current Bankroll: {format_money(bankroll.get_balance())}\n")
        
        # Create a new bet object
        bet = Bet()
        
        # Get bet details from user
        print(f"Available sports: {', '.join(SPORTS_CATEGORIES)}")
        bet.sport = safe_input("Sport: ", str).title()
        
        bet.league = safe_input("League/Tournament (optional): ", str)
        
        bet.match = safe_input("Match/Event: ", str)
        
        bet.market = safe_input("Market (e.g., 'Over 2.5 Goals'): ", str)
        
        bet.odds = safe_input("Odds (e.g., 1.85): ", Decimal)
        
        # Show stake in USD too
        from config import DEFAULT_UNIT_VALUE
        bet.stake = safe_input("Stake (in units): ", Decimal)
        stake_usd = bet.stake * DEFAULT_UNIT_VALUE
        print(f"  (Equivalent to: {format_money(stake_usd)})\n")
        
        print(f"Available bet types: {', '.join(VALID_BET_TYPES)}")
        bet.bet_type = safe_input("Bet type: ", str).lower()
        
        print(f"\nAvailable results: {', '.join(VALID_RESULTS)}")
        print("Leave empty if bet is still pending")
        result_input = input("Result (optional): ").strip().lower()
        bet.result = result_input if result_input else None
        
        bet.notes = input("Notes (optional): ").strip()
        
        # Validate the bet
        errors = bet.validate()
        if errors:
            print("\n❌ Validation errors:")
            for error in errors:
                print(f"  - {error}")
            wait_for_exit()
            return
        
        # Show summary and confirm
        bet.display_summary()
        
        confirm = input("\nSave this bet? (y/n): ").strip().lower()
        if confirm == 'y':
            # Save to database
            bet_data = bet.to_dict()
            bet_id = db.add_bet(bet_data)
            
            if bet_id:
                print(f"✅ Bet #{bet_id} saved successfully!")
                
                # Update bankroll if bet has a result
                if bet.result:
                    profit_loss = bet.calculate_profit_loss()
                    success, message = bankroll_manager.update_bankroll_from_bet(profit_loss)
                    print(f"   {message}")
            
        else:
            print("Bet cancelled.")
        
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error adding bet: {str(e)}")
        wait_for_exit()


def view_all_bets(db):
    """Display all bets in the database."""
    try:
        clear_screen()
        print("📋 ALL BETS")
        print("="*80)
        
        bets = db.get_all_bets()
        
        if not bets:
            print("No bets found in database.")
            wait_for_exit()
            return
        
        # Print header
        print(f"{'ID':<4} {'Date':<16} {'Sport':<12} {'Match':<25} {'Odds':<6} {'Stake':<8} {'Result':<8} {'P/L':<10}")
        print("-"*80)
        
        # Print each bet
        total_pl = Decimal('0.00')
        for bet in bets:
            # Truncate long match names
            match_name = bet[4] if len(bet[4]) <= 24 else bet[4][:21] + "..."
            
            # Format profit/loss
            pl = Decimal(str(bet[10])) if bet[10] else Decimal('0.00')
            total_pl += pl
            pl_formatted = f"{float(pl):+7.2f}"
            pl_color = "🟢" if pl >= 0 else "🔴"
            
            print(f"{bet[0]:<4} {bet[1]:<16} {bet[2]:<12} {match_name:<25} "
                  f"{bet[6]:<6.2f} {bet[7]:<8.2f} {bet[9] if bet[9] else 'Pending':<8} "
                  f"{pl_color} ${pl_formatted}")
        
        print(f"\nTotal bets: {len(bets)}")
        print(f"Total Profit/Loss: {format_money(total_pl)}")
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error viewing bets: {str(e)}")
        wait_for_exit()


def view_bankroll_summary(bankroll_manager):
    """Display bankroll summary."""
    try:
        clear_screen()
        
        if not bankroll_manager.is_bankroll_set():
            print("❌ Bankroll not set yet. Please make an initial deposit first.")
            wait_for_exit()
            return
        
        bankroll = bankroll_manager.get_bankroll_summary()
        bankroll.display_summary()
        
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error viewing bankroll summary: {str(e)}")
        wait_for_exit()


def make_deposit(bankroll_manager):
    """Handle deposit transaction."""
    try:
        clear_screen()
        print("💰 MAKE DEPOSIT")
        print("-"*30)
        
        from config import MINIMUM_DEPOSIT
        print(f"Minimum deposit: {format_money(MINIMUM_DEPOSIT)}\n")
        
        # Get deposit details
        amount = safe_input("Deposit amount ($): ", Decimal)
        reason = safe_input("Reason (e.g., 'Monthly funding', 'Top up'): ", str)
        notes = input("Notes (optional): ").strip()
        
        # Record deposit
        success, message = bankroll_manager.record_deposit(amount, reason, notes)
        
        print(f"\n{message}")
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error making deposit: {str(e)}")
        wait_for_exit()


def make_withdrawal(bankroll_manager):
    """Handle withdrawal transaction."""
    try:
        clear_screen()
        print("💰 MAKE WITHDRAWAL")
        print("-"*30)
        
        # Check if bankroll is set
        if not bankroll_manager.is_bankroll_set():
            print("❌ Bankroll not set yet. Please make an initial deposit first.")
            wait_for_exit()
            return
        
        # Show current balance
        bankroll = bankroll_manager.get_bankroll_summary()
        print(f"Current Balance: {format_money(bankroll.get_balance())}")
        
        from config import MINIMUM_WITHDRAWAL
        print(f"Minimum withdrawal: {format_money(MINIMUM_WITHDRAWAL)}\n")
        
        # Get withdrawal details
        amount = safe_input("Withdrawal amount ($): ", Decimal)
        purpose = safe_input("Purpose (e.g., 'Profit taking', 'Emergency'): ", str)
        notes = input("Notes (optional): ").strip()
        
        # Record withdrawal
        success, message = bankroll_manager.record_withdrawal(amount, purpose, notes)
        
        print(f"\n{message}")
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error making withdrawal: {str(e)}")
        wait_for_exit()


def view_transaction_history(bankroll_manager):
    """Display recent transaction history."""
    try:
        clear_screen()
        print("📜 TRANSACTION HISTORY")
        print("="*80)
        
        transactions = bankroll_manager.get_transaction_history()
        
        if not transactions:
            print("No transactions found.")
            wait_for_exit()
            return
        
        # Print header
        print(f"{'ID':<4} {'Date':<16} {'Type':<12} {'Amount':<12} {'Details':<30}")
        print("-"*80)
        
        # Print each transaction
        for txn in transactions:
            txn_id = txn[0]
            date = txn[1][:16]  # Truncate seconds
            txn_type = txn[2].upper()
            amount = Decimal(str(txn[3]))
            
            # Format amount with +/-
            if txn_type == "DEPOSIT":
                amount_str = f"+${amount:.2f}"
                type_display = "💰 DEPOSIT"
            else:
                amount_str = f"-${amount:.2f}"
                type_display = "💳 WITHDRAWAL"
            
            # Get details
            details = txn[4] if txn[4] else txn[5]  # Reason or purpose
            
            # Truncate long details
            if len(details) > 28:
                details = details[:25] + "..."
            
            print(f"{txn_id:<4} {date:<16} {type_display:<12} {amount_str:<12} {details:<30}")
        
        print(f"\nTotal transactions: {len(transactions)}")
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error viewing transaction history: {str(e)}")
        wait_for_exit()


# ========== STAGE 3 NEW FUNCTIONS ==========

def view_daily_activity(analytics):
    """Display daily activity log."""
    try:
        clear_screen()
        print("📅 DAILY ACTIVITY LOG (Last 30 Days)")
        print("="*80)
        
        daily_activity = analytics.get_daily_activity(days=30)
        
        if not daily_activity:
            print("No daily activity logged yet.")
            print("\nDaily logs are created automatically when you:")
            print("1. Place bets")
            print("2. Log no-bet days (Menu option 8)")
            wait_for_exit()
            return
        
        # Print header
        print(f"{'Date':<12} {'Bets':<6} {'P/L':<10} {'Status':<15} {'Reason':<30}")
        print("-"*80)
        
        total_bets = 0
        total_pl = Decimal('0.00')
        
        for day in daily_activity:
            date_str = day[0]
            bets_count = day[1]
            daily_pl = Decimal(str(day[2]))
            is_no_bet = bool(day[3])
            reason = day[4] or ""
            
            total_bets += bets_count
            total_pl += daily_pl
            
            # Format status
            if is_no_bet:
                status = "📅 NO-BET"
                bets_display = "0"
                pl_display = "$0.00"
            else:
                status = "✅ ACTIVE"
                bets_display = str(bets_count)
                pl_color = "🟢" if daily_pl >= 0 else "🔴"
                pl_display = f"{pl_color} ${daily_pl:+.2f}"
            
            # Truncate reason
            if len(reason) > 28:
                reason = reason[:25] + "..."
            
            print(f"{date_str:<12} {bets_display:<6} {pl_display:<10} {status:<15} {reason:<30}")
        
        print("-"*80)
        print(f"Total Bets (30 days): {total_bets}")
        print(f"Total P/L (30 days): {format_money(total_pl)}")
        
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error viewing daily activity: {str(e)}")
        wait_for_exit()


def log_no_bet_day(analytics):
    """Log a no-bet day with reason."""
    try:
        clear_screen()
        print("🚫 LOG NO-BET DAY")
        print("="*50)
        print("Log days when you don't place any bets.")
        print("This helps track discipline and identify patterns.")
        print("="*50)
        
        # Get date (default to today)
        today = get_current_date()
        date_str = input(f"Enter date (YYYY-MM-DD, Enter for today {today}): ").strip()
        if not date_str:
            date_str = today
        
        # Get reason
        print("\nCommon no-bet reasons:")
        print("1. No value bets found")
        print("2. Market research/analysis day")
        print("3. Bankroll protection")
        print("4. Emotional control break")
        print("5. Other")
        
        reason = input("\nEnter reason for no-bet day: ").strip()
        if not reason:
            print("❌ Reason is required for no-bet days")
            wait_for_exit()
            return
        
        notes = input("Additional notes (optional): ").strip()
        
        # Log the no-bet day
        success, message = analytics.log_no_bet_day(date_str, reason, notes)
        
        print(f"\n{message}")
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error logging no-bet day: {str(e)}")
        wait_for_exit()


def view_monthly_summary(analytics):
    """Display monthly summary with ROI and net profit."""
    try:
        clear_screen()
        print("📊 MONTHLY SUMMARY")
        print("="*50)
        
        # Get current year and month
        from datetime import datetime
        current_year = datetime.now().year
        current_month = datetime.now().month
        
        # Ask for specific month or show current
        print(f"Current: {get_month_name(current_month)} {current_year}")
        choice = input("\nView specific month? (y/n): ").strip().lower()
        
        if choice == 'y':
            year = safe_input("Enter year (e.g., 2024): ", int, current_year)
            month = safe_input("Enter month (1-12): ", int, current_month)
        else:
            year = current_year
            month = current_month
        
        # Get monthly summary
        summary = analytics.get_monthly_summary(year, month)
        
        if not summary or summary['total_bets'] == 0:
            print(f"\n📭 No bets found for {get_month_name(month)} {year}")
            wait_for_exit()
            return
        
        print(f"\n📈 {get_month_name(month)} {year} PERFORMANCE")
        print("="*50)
        print(f"Total Bets: {summary['total_bets']}")
        print(f"Total Stake: {format_money(summary['total_stake_usd'])}")
        print(f"Total Profit/Loss: {format_money(summary['total_profit_loss'])}")
        print(f"ROI: {format_percentage(summary['roi_percent'])}")
        print(f"Net Cash Flow: {format_money(summary['net_cash_flow'])}")
        print(f"Net Profit: {format_money(summary['net_profit'])}")
        
        # Show performance indicator
        roi = float(summary['roi_percent'])
        if roi > 10:
            indicator = "🎯 EXCELLENT"
        elif roi > 5:
            indicator = "👍 GOOD"
        elif roi > 0:
            indicator = "✅ PROFITABLE"
        elif roi == 0:
            indicator = "➖ BREAK-EVEN"
        else:
            indicator = "⚠️  NEGATIVE"
        
        print(f"\nPerformance: {indicator}")
        print(f"ROI Progress: {create_progress_bar(min(max(roi, 0), 100))}")
        
        # Show top 5 bets for the month if available
        if summary['bets']:
            print(f"\n📋 Recent Bets ({min(5, len(summary['bets']))} shown):")
            print("-"*60)
            for i, bet in enumerate(summary['bets'][-5:]):  # Last 5 bets
                bet_id, date, sport, league, match, market, odds, stake, bet_type, result, profit_loss, notes = bet[:12]
                pl = Decimal(str(profit_loss))
                pl_color = "🟢" if pl >= 0 else "🔴"
                print(f"{date[5:10]} | {sport[:10]:<10} | {match[:25]:<25} | {pl_color} ${pl:+.2f}")
        
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error viewing monthly summary: {str(e)}")
        wait_for_exit()


def view_yearly_report(analytics):
    """Display yearly performance report."""
    try:
        clear_screen()
        print("📈 YEARLY PERFORMANCE REPORT")
        print("="*50)
        
        from datetime import datetime
        current_year = datetime.now().year
        
        # Ask for specific year or show current
        print(f"Current year: {current_year}")
        choice = input(f"\nView year (Enter for {current_year}, or enter year): ").strip()
        
        if choice == "":
            year = current_year
        else:
            try:
                year = int(choice)
            except:
                year = current_year
        
        # Get yearly summary
        summary = analytics.get_yearly_summary(year)
        
        if not summary or summary['total_bets'] == 0:
            print(f"\n📭 No bets found for year {year}")
            wait_for_exit()
            return
        
        print(f"\n🏆 {year} YEAR IN REVIEW")
        print("="*50)
        print(f"Total Bets: {summary['total_bets']}")
        print(f"Total Stake: {format_money(summary['total_stake_usd'])}")
        print(f"Total Profit/Loss: {format_money(summary['total_profit_loss'])}")
        print(f"ROI: {format_percentage(summary['roi_percent'])}")
        print(f"Win Rate: {format_percentage(summary['win_rate_percent'])}")
        print(f"Average Odds: {summary['avg_odds']:.2f}")
        print(f"Winning Bets: {summary['winning_bets']}")
        print(f"Losing Bets: {summary['losing_bets']}")
        
        # Performance assessment
        roi = float(summary['roi_percent'])
        win_rate = float(summary['win_rate_percent'])
        
        print(f"\n📊 PERFORMANCE ASSESSMENT")
        print("-"*30)
        
        if roi > 15:
            rating = "🌟 ELITE"
        elif roi > 10:
            rating = "🎯 EXCELLENT"
        elif roi > 5:
            rating = "👍 GOOD"
        elif roi > 0:
            rating = "✅ PROFITABLE"
        else:
            rating = "⚠️  NEEDS IMPROVEMENT"
        
        print(f"Overall Rating: {rating}")
        print(f"ROI: {create_progress_bar(min(max(roi, 0), 100))}")
        print(f"Win Rate: {create_progress_bar(win_rate)}")
        
        # Monthly breakdown if available
        if summary['monthly_data']:
            print(f"\n📅 MONTHLY BREAKDOWN")
            print("-"*60)
            
            headers = ["Month", "Bets", "Stake", "P/L", "ROI"]
            rows = []
            
            for month_data in summary['monthly_data']:
                month_name = get_month_name(month_data['month'])[:3]
                rows.append([
                    f"{month_name}",
                    month_data['total_bets'],
                    format_money(month_data['total_stake_usd']),
                    format_money(month_data['total_profit_loss']),
                    format_percentage(month_data['roi_percent'])
                ])
            
            print_table(headers, rows)
        
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error viewing yearly report: {str(e)}")
        wait_for_exit()


def view_advanced_analytics(analytics):
    """Display advanced analytics."""
    try:
        clear_screen()
        print("🔬 ADVANCED ANALYTICS")
        print("="*60)
        print("From blueprint:")
        print("• Performance by sport, league, and market")
        print("• Odds range analysis")
        print("• Single vs combo performance comparison")
        print("• Drawdown and risk exposure analysis")
        print("="*60)
        
        # Generate comprehensive report
        print("\n📊 Generating comprehensive report...")
        report = analytics.generate_advanced_report()
        
        if not report:
            print("❌ Could not generate report")
            wait_for_exit()
            return
        
        print(f"\n📅 Report Generated: {report['generated_at']}")
        
        # 1. Performance by Sport
        print(f"\n1️⃣  PERFORMANCE BY SPORT")
        print("-"*60)
        
        if report['performance_by_sport']:
            headers = ["Sport", "Bets", "Stake", "P/L", "ROI", "Win Rate"]
            rows = []
            
            for sport_data in report['performance_by_sport'][:10]:  # Top 10
                rows.append([
                    sport_data['sport'][:15],
                    sport_data['total_bets'],
                    format_money(sport_data['total_stake']),
                    format_money(sport_data['total_pl']),
                    format_percentage(sport_data['roi_percent']),
                    format_percentage(sport_data['win_rate_percent'])
                ])
            
            print_table(headers, rows)
        else:
            print("No sport performance data available")
        
        # 2. Odds Range Analysis
        print(f"\n2️⃣  ODDS RANGE ANALYSIS")
        print("-"*60)
        
        if report['odds_range_analysis']:
            headers = ["Odds Range", "Label", "Bets", "Wins", "P/L", "Win Rate"]
            rows = []
            
            for odds_data in report['odds_range_analysis']:
                rows.append([
                    odds_data['odds_range'],
                    odds_data['range_label'],
                    odds_data['total_bets'],
                    odds_data['wins'],
                    format_money(odds_data['total_pl']),
                    format_percentage(odds_data['win_rate_percent'])
                ])
            
            print_table(headers, rows)
        else:
            print("No odds range data available")
        
        # 3. Single vs Combo Analysis
        print(f"\n3️⃣  SINGLE VS COMBO PERFORMANCE")
        print("-"*60)
        
        if report['single_vs_combo']:
            headers = ["Bet Type", "Bets", "Stake", "P/L", "ROI", "Win Rate"]
            rows = []
            
            for type_data in report['single_vs_combo']:
                rows.append([
                    type_data['bet_type'].upper(),
                    type_data['total_bets'],
                    format_money(type_data['total_stake']),
                    format_money(type_data['total_pl']),
                    format_percentage(type_data['roi_percent']),
                    format_percentage(type_data['win_rate_percent'])
                ])
            
            print_table(headers, rows)
        else:
            print("No bet type comparison data available")
        
        # 4. Drawdown Analysis
        print(f"\n4️⃣  DRAWDOWN ANALYSIS")
        print("-"*60)
        
        if report['drawdown_analysis']:
            dd = report['drawdown_analysis']
            print(f"Maximum Drawdown: {format_money(dd['max_drawdown'])}")
            print(f"Current Drawdown: {format_money(dd['current_drawdown'])}")
            print(f"Peak Balance: {format_money(dd['peak_balance'])}")
            print(f"Current Balance: {format_money(dd['current_balance'])}")
            print(f"Recovery Needed: {format_money(dd['recovery_needed'])}")
            print(f"Total Drawdown Periods: {dd['total_drawdown_periods']}")
        else:
            print("No drawdown data available")
        
        # 5. Risk Exposure
        print(f"\n5️⃣  RISK EXPOSURE")
        print("-"*60)
        
        if report['risk_exposure']:
            risk = report['risk_exposure']
            print(f"Average Stake: {format_money(risk['avg_stake'])}")
            print(f"Maximum Stake: {format_money(risk['max_stake'])}")
            print(f"Total Exposure (30 days): {format_money(risk['total_exposure'])}")
            print(f"Average Risk per Bet: {format_money(risk['avg_risk_per_bet'])}")
            print(f"Average Odds: {risk['avg_odds']:.2f}")
            print(f"Bets Analyzed: {risk['bets_analyzed']} over {risk['period_days']} days")
        else:
            print("No risk exposure data available")
        
        print("\n" + "="*60)
        print("✅ Advanced analytics complete")
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error viewing advanced analytics: {str(e)}")
        wait_for_exit()


def view_statistics_dashboard(db, bankroll_manager, analytics):
    """Display comprehensive statistics dashboard."""
    try:
        clear_screen()
        print("📊 STATISTICS DASHBOARD")
        print("="*60)
        
        # Basic statistics
        total_bets = db.get_bet_count()
        
        if total_bets == 0:
            print("\n📭 No bets recorded yet.")
            print("Start by adding bets to see statistics!")
            wait_for_exit()
            return
        
        print(f"\n📈 OVERALL STATISTICS")
        print("-"*30)
        print(f"Total Bets Recorded: {total_bets}")
        
        # Bankroll statistics
        if bankroll_manager.is_bankroll_set():
            bankroll = bankroll_manager.get_bankroll_summary()
            print(f"Starting Bankroll: {format_money(bankroll.starting_balance)}")
            print(f"Current Bankroll: {format_money(bankroll.get_balance())}")
            print(f"Total Profit/Loss: {format_money(bankroll.get_profit_loss())}")
            
            # Calculate ROI if we have bets
            if total_bets > 0:
                # Get all bets profit/loss
                bets = db.get_all_bets()
                total_stake = sum(Decimal(str(bet[7])) for bet in bets)  # Stake in units
                total_pl = sum(Decimal(str(bet[10])) for bet in bets if bet[10])
                
                if total_stake > 0:
                    roi = (total_pl / total_stake) * Decimal('100.00')
                    print(f"Overall ROI: {format_percentage(roi)}")
        
        # Quick performance indicators
        print(f"\n🎯 PERFORMANCE INDICATORS")
        print("-"*30)
        
        # Get monthly summary for current month
        from datetime import datetime
        monthly = analytics.get_monthly_summary()
        if monthly and monthly['total_bets'] > 0:
            print(f"This Month:")
            print(f"  • Bets: {monthly['total_bets']}")
            print(f"  • P/L: {format_money(monthly['total_profit_loss'])}")
            print(f"  • ROI: {format_percentage(monthly['roi_percent'])}")
        
        # Get yearly summary
        yearly = analytics.get_yearly_summary()
        if yearly and yearly['total_bets'] > 0:
            print(f"\nThis Year:")
            print(f"  • Bets: {yearly['total_bets']}")
            print(f"  • P/L: {format_money(yearly['total_profit_loss'])}")
            print(f"  • ROI: {format_percentage(yearly['roi_percent'])}")
            print(f"  • Win Rate: {format_percentage(yearly['win_rate_percent'])}")
        
        # Recent activity
        print(f"\n📅 RECENT ACTIVITY")
        print("-"*30)
        
        daily_activity = analytics.get_daily_activity(days=7)
        if daily_activity:
            active_days = sum(1 for day in daily_activity if not bool(day[3]))
            no_bet_days = len(daily_activity) - active_days
            
            print(f"Last 7 Days:")
            print(f"  • Active Betting Days: {active_days}")
            print(f"  • No-Bet Days: {no_bet_days}")
            print(f"  • Discipline Score: {create_progress_bar((active_days/7)*100)}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS")
        print("-"*30)
        
        if total_bets < 10:
            print("• Add more bets (aim for at least 10) for meaningful statistics")
        else:
            # Analyze performance by sport
            sport_perf = analytics.performance_by_sport()
            if sport_perf:
                best_sport = max(sport_perf, key=lambda x: x['total_pl'])
                worst_sport = min(sport_perf, key=lambda x: x['total_pl'])
                
                if best_sport['total_pl'] > Decimal('0'):
                    print(f"• Continue with {best_sport['sport']} (P/L: {format_money(best_sport['total_pl'])})")
                
                if worst_sport['total_pl'] < Decimal('0'):
                    print(f"• Review {worst_sport['sport']} strategy (P/L: {format_money(worst_sport['total_pl'])})")
        
        print("\n" + "="*60)
        print("📈 More detailed analytics available in:")
        print("   • Menu 7: Daily Activity Log")
        print("   • Menu 9: Monthly Summary")
        print("   • Menu 10: Yearly Report")
        print("   • Menu 11: Advanced Analytics")
        
        wait_for_exit()
        
    except Exception as e:
        print(f"\n❌ Error displaying statistics dashboard: {str(e)}")
        wait_for_exit()


def main():
    """Main application entry point."""
    print("🚀 Starting Betting Tracker App - Stage 3...")
    
    try:
        # Initialize database
        db = Database()
        
        # Initialize bankroll manager
        bankroll_manager = BankrollManager(db)
        
        # Initialize analytics - NEW for Stage 3
        analytics = Analytics(db)
        
        # Main application loop
        while True:
            try:
                choice = main_menu(bankroll_manager, analytics)
                
                if choice == 1:
                    add_new_bet(db, bankroll_manager)
                elif choice == 2:
                    view_all_bets(db)
                elif choice == 3:
                    view_bankroll_summary(bankroll_manager)
                elif choice == 4:
                    make_deposit(bankroll_manager)
                elif choice == 5:
                    make_withdrawal(bankroll_manager)
                elif choice == 6:
                    view_transaction_history(bankroll_manager)
                elif choice == 7:
                    view_daily_activity(analytics)
                elif choice == 8:
                    log_no_bet_day(analytics)
                elif choice == 9:
                    view_monthly_summary(analytics)
                elif choice == 10:
                    view_yearly_report(analytics)
                elif choice == 11:
                    view_advanced_analytics(analytics)
                elif choice == 12:
                    view_statistics_dashboard(db, bankroll_manager, analytics)
                elif choice == 13:
                    print("\n👋 Goodbye! Remember: Discipline over emotion!")
                    break
                else:
                    print("❌ Invalid choice. Please select 1-13.")
                    wait_for_exit()
                    
            except KeyboardInterrupt:
                print("\n\n⚠️  Operation cancelled by user.")
                wait_for_exit()
            except Exception as menu_error:
                print(f"\n❌ Menu error: {str(menu_error)}")
                wait_for_exit()
    
    except Exception as e:
        # This catches ANY error and shows it to you
        print(f"\n❌❌❌ CRITICAL ERROR ❌❌❌")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        
        # Show traceback for debugging
        import traceback
        traceback.print_exc()
        
        print("\nThis error has been caught so you can see it.")
        print("Check your code or contact for help with this error.")
        wait_for_exit()
    
    finally:
        # Always close the database properly
        if 'db' in locals():
            db.close()


# This is the standard way to start a Python application
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Program interrupted by user.")
        wait_for_exit()
    except Exception as e:
        print(f"\n❌❌❌ UNHANDLED ERROR ❌❌❌")
        print(f"Error: {str(e)}")
        wait_for_exit()
