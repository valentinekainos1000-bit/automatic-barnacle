"""
HELPER FUNCTIONS FILE - UPDATED FOR STAGE 3
Added date manipulation and formatting helpers
"""

import sys
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation


def safe_input(prompt, input_type=str, default=None):
    """
    Safely gets user input and handles errors.
    """
    while True:
        try:
            user_input = input(prompt).strip()
            
            if user_input == "" and default is not None:
                return default
            
            if input_type == Decimal:
                cleaned = user_input.replace(',', '')
                return Decimal(cleaned)
            
            if input_type == float:
                cleaned = user_input.replace(',', '')
                return float(Decimal(cleaned))
                
            return input_type(user_input)
            
        except (ValueError, InvalidOperation):
            print(f"❌ Invalid input. Please enter a valid {input_type.__name__}.")
        except KeyboardInterrupt:
            print("\n\n⚠️  Operation cancelled by user.")
            raise


def get_current_datetime():
    """Returns current date and time in a standard format."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_current_date():
    """Returns current date in YYYY-MM-DD format."""
    return datetime.now().strftime("%Y-%m-%d")


def get_date_days_ago(days):
    """Returns date N days ago in YYYY-MM-DD format."""
    past_date = datetime.now() - timedelta(days=days)
    return past_date.strftime("%Y-%m-%d")


def parse_date(date_str):
    """Parse date string to datetime object."""
    try:
        # Try different date formats
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        raise ValueError(f"Unable to parse date: {date_str}")
    except Exception as e:
        print(f"❌ Error parsing date: {e}")
        return None


def format_date(date_obj, format_str="%Y-%m-%d"):
    """Format datetime object to string."""
    return date_obj.strftime(format_str)


def get_month_name(month_num):
    """Get month name from month number."""
    months = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    return months[month_num - 1] if 1 <= month_num <= 12 else f"Month {month_num}"


def get_last_day_of_month(year, month):
    """Get the last day of a month."""
    if month == 12:
        return datetime(year + 1, 1, 1) - timedelta(days=1)
    return datetime(year, month + 1, 1) - timedelta(days=1)


def get_date_range_last_n_days(n):
    """Get date range for last N days."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=n)
    return start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")


def get_current_month_range():
    """Get start and end dates of current month."""
    today = datetime.now()
    start_date = datetime(today.year, today.month, 1)
    end_date = get_last_day_of_month(today.year, today.month)
    return format_date(start_date), format_date(end_date)


def print_error(error_message):
    """Prints error messages in a clear format."""
    print("\n" + "="*60)
    print("ERROR:")
    print(error_message)
    print("="*60 + "\n")


def wait_for_exit():
    """Makes program wait before closing so you can see errors."""
    input("\nPress Enter to continue...")


def clear_screen():
    """Clears the terminal screen."""
    import os
    os.system('cls' if os.name == 'nt' else 'clear')


def format_money(amount):
    """Format money amounts consistently."""
    try:
        return f"${float(amount):.2f}"
    except:
        return f"${amount}"


def validate_amount(amount, min_amount=None, max_amount=None):
    """Validate money amount with optional min/max limits."""
    try:
        amount_dec = Decimal(str(amount))
        
        if amount_dec <= Decimal('0.00'):
            return False, "Amount must be greater than 0"
        
        if min_amount and amount_dec < Decimal(str(min_amount)):
            return False, f"Amount must be at least {format_money(min_amount)}"
        
        if max_amount and amount_dec > Decimal(str(max_amount)):
            return False, f"Amount must not exceed {format_money(max_amount)}"
        
        return True, "Valid"
        
    except (ValueError, InvalidOperation):
        return False, "Invalid amount format"


def format_percentage(value):
    """Format percentage values."""
    try:
        return f"{float(value):.2f}%"
    except:
        return f"{value}%"


def create_progress_bar(percentage, width=20):
    """
    Create a visual progress bar.
    
    Args:
        percentage: Value between 0-100
        width: Width of the bar in characters
    
    Returns:
        String representation of progress bar
    """
    filled = int(width * percentage / 100)
    empty = width - filled
    bar = "█" * filled + "░" * empty
    return f"[{bar}] {percentage:.1f}%"


def print_table(headers, rows):
    """
    Print data in a formatted table.
    
    Args:
        headers: List of column headers
        rows: List of rows (each row is a list of values)
    """
    if not rows:
        print("No data to display")
        return
    
    # Calculate column widths
    col_widths = []
    for i in range(len(headers)):
        max_width = len(str(headers[i]))
        for row in rows:
            if i < len(row):
                max_width = max(max_width, len(str(row[i])))
        col_widths.append(max_width + 2)  # Add padding
    
    # Print headers
    header_row = ""
    for i, header in enumerate(headers):
        header_row += str(header).ljust(col_widths[i])
    print(header_row)
    print("-" * sum(col_widths))
    
    # Print rows
    for row in rows:
        row_str = ""
        for i, cell in enumerate(row):
            if i < len(row):
                row_str += str(cell).ljust(col_widths[i])
        print(row_str)
