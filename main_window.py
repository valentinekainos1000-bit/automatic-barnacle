"""
MAIN APPLICATION WINDOW - Professional 1920x1080 interface
"""

import customtkinter as ctk
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.themes import PremiumTheme
from gui.dashboard import DashboardFrame
from gui.bet_entry import BetEntryFrame
from gui.bet_history import BetHistoryFrame
from gui.bankroll_management import BankrollManagementFrame
from gui.analytics_view import AnalyticsViewFrame


class MainWindow(ctk.CTk):
    """Main application window for Betting Tracker."""
    
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title("🏆 Betting Tracker Pro - Financial Discipline System")
        self.geometry("1920x1080")
        self.minsize(1600, 900)
        
        # Apply custom theme
        PremiumTheme.apply_theme()
        
        # Window icon (placeholder)
        # self.iconbitmap("assets/icons/app_icon.ico")  # Uncomment when you have icon
        
        # Configure grid layout
        self.grid_columnconfigure(0, weight=0)  # Sidebar
        self.grid_columnconfigure(1, weight=1)   # Main content
        self.grid_rowconfigure(0, weight=1)
        
        # Initialize database connection (will be passed to frames)
        from data.database import Database
        from data.bankroll_manager import BankrollManager
        from data.analytics import Analytics
        
        self.db = Database()
        self.bankroll_manager = BankrollManager(self.db)
        self.analytics = Analytics(self.db)
        
        # Create widgets
        self.create_sidebar()
        self.create_main_content()
        
        # Set initial view
        self.show_dashboard()
        
        # Bind window events
        self.bind('<Configure>', self.on_window_resize)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Center window on screen
        self.center_window()
        
        # Update theme based on system
        self.detect_system_theme()
    
    def center_window(self):
        """Center the window on the screen."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def detect_system_theme(self):
        """Detect and apply system theme if possible."""
        try:
            # Try to detect system dark mode
            import darkdetect
            if darkdetect.theme() == "Dark":
                ctk.set_appearance_mode("dark")
            else:
                ctk.set_appearance_mode("light")
        except:
            pass  # Use default dark theme
    
    def create_sidebar(self):
        """Create the sidebar navigation."""
        # Sidebar frame
        self.sidebar = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            width=280,
            corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        
        # App logo/header
        logo_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent",
            height=80
        )
        logo_frame.pack(fill="x", padx=20, pady=(20, 30))
        
        app_logo = ctk.CTkLabel(
            logo_frame,
            text="🏆 BETTING TRACKER PRO",
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['primary']
        )
        app_logo.pack()
        
        subtitle = ctk.CTkLabel(
            logo_frame,
            text="Financial Discipline System",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        subtitle.pack(pady=(5, 0))
        
        # Navigation buttons
        nav_buttons = [
            ("📊 Dashboard", self.show_dashboard),
            ("➕ Add Bet", self.show_bet_entry),
            ("📋 Bet History", self.show_bet_history),
            ("💰 Bankroll", self.show_bankroll),
            ("📈 Analytics", self.show_analytics),
            ("⚙️ Settings", self.show_settings),
        ]
        
        self.nav_buttons = {}
        
        for text, command in nav_buttons:
            btn = PremiumTheme.create_premium_button(
                self.sidebar,
                text=text,
                command=command,
                gradient=False
            )
            btn.configure(
                fg_color="transparent",
                hover_color=PremiumTheme.COLORS['bg_light'],
                text_color=PremiumTheme.COLORS['text_secondary'],
                anchor="w",
                height=50
            )
            btn.pack(fill="x", padx=15, pady=5)
            self.nav_buttons[text] = btn
        
        # Active button indicator (initially dashboard)
        self.active_nav_button = None
        self.set_active_nav("📊 Dashboard")
        
        # Spacer
        ctk.CTkFrame(self.sidebar, fg_color="transparent", height=20).pack(fill="x")
        
        # Quick stats in sidebar
        self.create_sidebar_stats()
        
        # Footer with version
        footer = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent",
            height=60
        )
        footer.pack(side="bottom", fill="x", padx=20, pady=20)
        
        version_label = ctk.CTkLabel(
            footer,
            text="Version 1.0 · Stage 4",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_muted']
        )
        version_label.pack()
        
        # Bankroll quick view
        self.bankroll_label = ctk.CTkLabel(
            footer,
            text="Loading...",
            font=PremiumTheme.FONTS['body_bold'],
            text_color=PremiumTheme.COLORS['success']
        )
        self.bankroll_label.pack(pady=(5, 0))
        
        # Update bankroll display
        self.update_bankroll_display()
    
    def create_sidebar_stats(self):
        """Create quick stats panel in sidebar."""
        stats_frame = PremiumTheme.create_card_frame(
            self.sidebar,
            height=150
        )
        stats_frame.pack(fill="x", padx=15, pady=20)
        
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="📈 Quick Stats",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_primary']
        )
        stats_title.pack(pady=(15, 10))
        
        # Stats grid
        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        
        # Configure grid
        for i in range(2):
            stats_grid.grid_columnconfigure(i, weight=1)
        for i in range(2):
            stats_grid.grid_rowconfigure(i, weight=1)
        
        # Stats items (will be updated)
        self.stats_labels = {}
        
        stats_items = [
            ("Total Bets", "0", 0, 0),
            ("Win Rate", "0%", 0, 1),
            ("Avg Odds", "0.00", 1, 0),
            ("ROI", "0%", 1, 1),
        ]
        
        for text, value, row, col in stats_items:
            stat_frame = ctk.CTkFrame(stats_grid, fg_color="transparent")
            stat_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            
            label = ctk.CTkLabel(
                stat_frame,
                text=text,
                font=PremiumTheme.FONTS['small'],
                text_color=PremiumTheme.COLORS['text_secondary']
            )
            label.pack()
            
            value_label = ctk.CTkLabel(
                stat_frame,
                text=value,
                font=PremiumTheme.FONTS['body_bold'],
                text_color=PremiumTheme.COLORS['text_primary']
            )
            value_label.pack()
            
            self.stats_labels[text] = value_label
        
        # Update stats
        self.update_sidebar_stats()
    
    def update_sidebar_stats(self):
        """Update sidebar stats with real data."""
        try:
            # Get basic stats
            total_bets = self.db.get_bet_count()
            
            # Get win rate
            self.db.cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN result = 'win' THEN 1 ELSE 0 END) as wins
                FROM bets 
                WHERE result IS NOT NULL
            ''')
            result = self.db.cursor.fetchone()
            
            if result and result[0] > 0:
                win_rate = (result[1] / result[0]) * 100
            else:
                win_rate = 0
            
            # Get average odds
            self.db.cursor.execute('SELECT AVG(odds) FROM bets')
            avg_odds = self.db.cursor.fetchone()[0] or 0
            
            # Get ROI
            self.db.cursor.execute('SELECT SUM(profit_loss) FROM bets WHERE result IS NOT NULL')
            total_pl = self.db.cursor.fetchone()[0] or 0
            
            self.db.cursor.execute('SELECT SUM(stake) FROM bets WHERE result IS NOT NULL')
            total_stake = self.db.cursor.fetchone()[0] or 0
            
            roi = (total_pl / total_stake * 100) if total_stake > 0 else 0
            
            # Update labels
            self.stats_labels['Total Bets'].configure(text=str(total_bets))
            self.stats_labels['Win Rate'].configure(text=f"{win_rate:.1f}%")
            self.stats_labels['Avg Odds'].configure(text=f"{avg_odds:.2f}")
            self.stats_labels['ROI'].configure(text=f"{roi:.1f}%")
            
            # Color code ROI
            if roi > 0:
                self.stats_labels['ROI'].configure(text_color=PremiumTheme.COLORS['win'])
            elif roi < 0:
                self.stats_labels['ROI'].configure(text_color=PremiumTheme.COLORS['loss'])
            else:
                self.stats_labels['ROI'].configure(text_color=PremiumTheme.COLORS['text_primary'])
                
        except Exception as e:
            print(f"Error updating sidebar stats: {e}")
    
    def update_bankroll_display(self):
        """Update bankroll display in sidebar."""
        try:
            if self.bankroll_manager.is_bankroll_set():
                bankroll = self.bankroll_manager.get_bankroll_summary()
                balance = bankroll.get_balance()
                
                # Format with color
                if balance >= bankroll.starting_balance:
                    color = PremiumTheme.COLORS['success']
                    symbol = "↗"
                else:
                    color = PremiumTheme.COLORS['danger']
                    symbol = "↘"
                
                self.bankroll_label.configure(
                    text=f"${balance:,.2f} {symbol}",
                    text_color=color
                )
            else:
                self.bankroll_label.configure(
                    text="Set Bankroll",
                    text_color=PremiumTheme.COLORS['warning']
                )
                
        except Exception as e:
            print(f"Error updating bankroll display: {e}")
        
        # Update every 10 seconds
        self.after(10000, self.update_bankroll_display)
    
    def create_main_content(self):
        """Create the main content area."""
        # Main content frame
        self.main_content = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['bg_dark'],
            corner_radius=0
        )
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(0, weight=1)
        
        # Title bar
        self.title_bar = ctk.CTkFrame(
            self.main_content,
            fg_color=PremiumTheme.COLORS['bg_medium'],
            height=70,
            corner_radius=0
        )
        self.title_bar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        self.title_bar.grid_columnconfigure(0, weight=1)
        
        self.current_title = ctk.CTkLabel(
            self.title_bar,
            text="Dashboard",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['text_primary']
        )
        self.current_title.grid(row=0, column=0, padx=40, pady=20, sticky="w")
        
        # Quick actions in title bar
        actions_frame = ctk.CTkFrame(self.title_bar, fg_color="transparent")
        actions_frame.grid(row=0, column=1, padx=40, pady=20, sticky="e")
        
        # Quick action buttons
        quick_deposit = ctk.CTkButton(
            actions_frame,
            text="💰 Quick Deposit",
            command=self.quick_deposit,
            width=120,
            height=35,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['success'],
            hover_color="#0DA271"
        )
        quick_deposit.pack(side="left", padx=5)
        
        quick_bet = ctk.CTkButton(
            actions_frame,
            text="🎯 Quick Bet",
            command=self.quick_bet,
            width=120,
            height=35,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['primary'],
            hover_color=PremiumTheme.COLORS['secondary']
        )
        quick_bet.pack(side="left", padx=5)
        
        # Content area
        self.content_area = ctk.CTkFrame(
            self.main_content,
            fg_color=PremiumTheme.COLORS['bg_dark']
        )
        self.content_area.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)
        
        # Initialize frames (but don't show yet)
        self.frames = {}
        self.create_frames()
    
    def create_frames(self):
        """Create all content frames."""
        # Dashboard frame
        self.frames['dashboard'] = DashboardFrame(
            self.content_area,
            db=self.db,
            bankroll_manager=self.bankroll_manager,
            analytics=self.analytics
        )
        
        # Bet entry frame
        self.frames['bet_entry'] = BetEntryFrame(
            self.content_area,
            db=self.db,
            bankroll_manager=self.bankroll_manager
        )
        
        # Bet history frame
        self.frames['bet_history'] = BetHistoryFrame(
            self.content_area,
            db=self.db
        )
        
        # Bankroll frame
        self.frames['bankroll'] = BankrollManagementFrame(
            self.content_area,
            bankroll_manager=self.bankroll_manager
        )
        
        # Analytics frame
        self.frames['analytics'] = AnalyticsViewFrame(
            self.content_area,
            analytics=self.analytics,
            bankroll_manager=self.bankroll_manager
        )
        
        # Settings frame (placeholder)
        self.frames['settings'] = ctk.CTkFrame(
            self.content_area,
            fg_color=PremiumTheme.COLORS['bg_dark']
        )
        settings_label = ctk.CTkLabel(
            self.frames['settings'],
            text="⚙️ Settings - Coming Soon",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['text_primary']
        )
        settings_label.pack(pady=100)
    
    def set_active_nav(self, button_text):
        """Set active navigation button."""
        if self.active_nav_button:
            self.active_nav_button.configure(
                fg_color="transparent",
                text_color=PremiumTheme.COLORS['text_secondary']
            )
        
        if button_text in self.nav_buttons:
            self.active_nav_button = self.nav_buttons[button_text]
            self.active_nav_button.configure(
                fg_color=PremiumTheme.COLORS['primary'],
                text_color=PremiumTheme.COLORS['text_primary']
            )
    
    def show_frame(self, frame_name, title):
        """Show a specific frame."""
        # Hide all frames
        for frame in self.frames.values():
            frame.grid_forget()
        
        # Show requested frame
        self.frames[frame_name].grid(row=0, column=0, sticky="nsew", padx=40, pady=20)
        
        # Update title
        self.current_title.configure(text=title)
        
        # Update nav button
        nav_map = {
            'dashboard': '📊 Dashboard',
            'bet_entry': '➕ Add Bet',
            'bet_history': '📋 Bet History',
            'bankroll': '💰 Bankroll',
            'analytics': '📈 Analytics',
            'settings': '⚙️ Settings',
        }
        
        if frame_name in nav_map:
            self.set_active_nav(nav_map[frame_name])
        
        # Update stats if showing dashboard
        if frame_name == 'dashboard':
            self.frames['dashboard'].update_dashboard()
            self.update_sidebar_stats()
    
    def show_dashboard(self):
        """Show dashboard frame."""
        self.show_frame('dashboard', 'Dashboard')
    
    def show_bet_entry(self):
        """Show bet entry frame."""
        self.show_frame('bet_entry', 'Add New Bet')
    
    def show_bet_history(self):
        """Show bet history frame."""
        self.show_frame('bet_history', 'Bet History')
    
    def show_bankroll(self):
        """Show bankroll management frame."""
        self.show_frame('bankroll', 'Bankroll Management')
    
    def show_analytics(self):
        """Show analytics frame."""
        self.show_frame('analytics', 'Analytics & Reports')
    
    def show_settings(self):
        """Show settings frame."""
        self.show_frame('settings', 'Settings')
    
    def quick_deposit(self):
        """Quick deposit action."""
        from tkinter import simpledialog
        
        amount = simpledialog.askfloat("Quick Deposit", "Enter deposit amount ($):", minvalue=1.0, maxvalue=10000.0)
        
        if amount:
            success, message = self.bankroll_manager.record_deposit(
                amount=amount,
                reason="Quick deposit from GUI",
                notes=""
            )
            
            # Show notification
            self.show_notification(message)
            
            # Update displays
            self.update_bankroll_display()
            self.update_sidebar_stats()
            
            if 'dashboard' in self.frames:
                self.frames['dashboard'].update_dashboard()
    
    def quick_bet(self):
        """Quick bet action - switch to bet entry."""
        self.show_bet_entry()
        # You could also pre-fill some fields here
    
    def show_notification(self, message, duration=3000):
        """Show a temporary notification."""
        notification = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border_light'],
            border_width=1,
            corner_radius=PremiumTheme.CORNER_RADIUS['medium']
        )
        
        # Position near bottom right
        notification.place(relx=0.98, rely=0.95, anchor="se")
        
        label = ctk.CTkLabel(
            notification,
            text=message,
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_primary']
        )
        label.pack(padx=20, pady=15)
        
        # Auto-remove after duration
        def remove_notification():
            notification.place_forget()
            notification.destroy()
        
        self.after(duration, remove_notification)
    
    def on_window_resize(self, event):
        """Handle window resize events."""
        # Update responsive layouts if needed
        pass
    
    def on_closing(self):
        """Handle window closing."""
        # Close database connection
        if hasattr(self, 'db'):
            self.db.close()
        
        # Destroy window
        self.destroy()
        
        # Exit application
        sys.exit(0)


def main():
    """Launch the GUI application."""
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
