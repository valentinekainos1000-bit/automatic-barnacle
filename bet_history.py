"""
PREMIUM BET HISTORY TABLE - Color-coded, sortable, with filters
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from decimal import Decimal
import tkinter as tk
from tkinter import ttk

from gui.themes import PremiumTheme


class BetHistoryFrame(ctk.CTkFrame):
    """Premium bet history table with filtering and sorting."""
    
    def __init__(self, parent, db):
        super().__init__(parent)
        
        self.db = db
        self.all_bets = []
        self.filtered_bets = []
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)  # Table area
        
        # Create UI
        self.create_header()
        self.create_filters()
        self.create_table()
        self.create_footer()
        
        # Load data
        self.load_bets()
    
    def create_header(self):
        """Create header with title and stats."""
        header = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            height=80,
            corner_radius=0
        )
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=(0, 20))
        header.grid_columnconfigure(0, weight=1)
        
        # Title
        title = ctk.CTkLabel(
            header,
            text="📋 BET HISTORY",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.grid(row=0, column=0, padx=40, pady=20, sticky="w")
        
        # Export button
        export_btn = ctk.CTkButton(
            header,
            text="📤 Export to CSV",
            command=self.export_to_csv,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['button_primary'],
            hover_color=PremiumTheme.COLORS['button_hover'],
            text_color=PremiumTheme.COLORS['text_light'],
            width=150,
            height=40
        )
        export_btn.grid(row=0, column=1, padx=40, pady=20, sticky="e")
    
    def create_filters(self):
        """Create filter controls."""
        filters_frame = ctk.CTkFrame(self, fg_color="transparent")
        filters_frame.grid(row=1, column=0, sticky="ew", padx=40, pady=(0, 20))
        
        # Date filter
        date_label = ctk.CTkLabel(
            filters_frame,
            text="📅 Date Range:",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        date_label.pack(side="left", padx=(0, 10))
        
        self.date_var = ctk.StringVar(value="All Time")
        date_menu = ctk.CTkOptionMenu(
            filters_frame,
            values=["Today", "Last 7 Days", "Last 30 Days", "This Month", "This Year", "All Time"],
            variable=self.date_var,
            command=self.apply_filters,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            width=150,
            height=35
        )
        date_menu.pack(side="left", padx=(0, 20))
        
        # Sport filter
        sport_label = ctk.CTkLabel(
            filters_frame,
            text="🎯 Sport:",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        sport_label.pack(side="left", padx=(0, 10))
        
        self.sport_var = ctk.StringVar(value="All Sports")
        self.sport_menu = ctk.CTkOptionMenu(
            filters_frame,
            values=["All Sports"],
            variable=self.sport_var,
            command=self.apply_filters,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            width=150,
            height=35
        )
        self.sport_menu.pack(side="left", padx=(0, 20))
        
        # Result filter
        result_label = ctk.CTkLabel(
            filters_frame,
            text="🏁 Result:",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        result_label.pack(side="left", padx=(0, 10))
        
        self.result_var = ctk.StringVar(value="All Results")
        result_menu = ctk.CTkOptionMenu(
            filters_frame,
            values=["All Results", "Win", "Loss", "Pending", "Void"],
            variable=self.result_var,
            command=self.apply_filters,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            width=150,
            height=35
        )
        result_menu.pack(side="left", padx=(0, 20))
        
        # Search box
        search_frame = ctk.CTkFrame(filters_frame, fg_color="transparent")
        search_frame.pack(side="right")
        
        search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search matches...",
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            width=200,
            height=35
        )
        search_entry.pack(side="left")
        search_entry.bind('<KeyRelease>', self.on_search)
        
        clear_btn = ctk.CTkButton(
            search_frame,
            text="Clear",
            command=self.clear_filters,
            font=PremiumTheme.FONTS['body'],
            fg_color='transparent',
            hover_color=PremiumTheme.COLORS['button_hover'],
            text_color=PremiumTheme.COLORS['text_light'],
            width=80,
            height=35
        )
        clear_btn.pack(side="left", padx=(10, 0))
    
    def create_table(self):
        """Create the bet history table."""
        table_frame = ctk.CTkFrame(self, fg_color="transparent")
        table_frame.grid(row=2, column=0, sticky="nsew", padx=40, pady=(0, 20))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)
        
        # Create Treeview with style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure(
            "Custom.Treeview",
            background=PremiumTheme.COLORS['card_bg'],
            foreground=PremiumTheme.COLORS['text_light'],
            fieldbackground=PremiumTheme.COLORS['card_bg'],
            borderwidth=0,
            font=PremiumTheme.FONTS['body']
        )
        
        style.configure(
            "Custom.Treeview.Heading",
            background=PremiumTheme.COLORS['primary_bg'],
            foreground=PremiumTheme.COLORS['text_light'],
            font=PremiumTheme.FONTS['body_bold'],
            relief='flat'
        )
        
        style.map(
            "Custom.Treeview.Heading",
            background=[('active', PremiumTheme.COLORS['button_hover'])]
        )
        
        # Create treeview
        columns = ("ID", "Date", "Sport", "Match", "Market", "Odds", "Stake", "Result", "P/L")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Custom.Treeview",
            height=15
        )
        
        # Define headings
        column_widths = [50, 120, 80, 200, 120, 60, 80, 80, 100]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_table(c))
            self.tree.column(col, width=width, anchor='center')
        
        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        # Bind double-click event
        self.tree.bind('<Double-Button-1>', self.on_row_double_click)
    
    def create_footer(self):
        """Create footer with summary statistics."""
        footer = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['card_bg'],
            height=60,
            corner_radius=0
        )
        footer.grid(row=3, column=0, sticky="ew", padx=40, pady=(0, 20))
        
        # Configure 4 columns
        for i in range(4):
            footer.grid_columnconfigure(i, weight=1)
        
        # Summary stats
        self.summary_labels = {}
        stats = [
            ("📊 Total Bets:", "0", 0),
            ("📈 Wins:", "0", 1),
            ("📉 Losses:", "0", 2),
            ("💰 Total P/L:", "$0.00", 3),
        ]
        
        for text, value, col in stats:
            frame = ctk.CTkFrame(footer, fg_color="transparent")
            frame.grid(row=0, column=col, padx=10, pady=10, sticky="nsew")
            
            text_label = ctk.CTkLabel(
                frame,
                text=text,
                font=PremiumTheme.FONTS['small'],
                text_color=PremiumTheme.COLORS['text_secondary']
            )
            text_label.pack()
            
            value_label = ctk.CTkLabel(
                frame,
                text=value,
                font=PremiumTheme.FONTS['body_bold'],
                text_color=PremiumTheme.COLORS['text_light']
            )
            value_label.pack()
            
            self.summary_labels[text] = value_label
    
    def load_bets(self):
        """Load bets from database."""
        try:
            self.all_bets = self.db.get_all_bets()
            
            # Update sport filter
            sports = set(bet[2] for bet in self.all_bets)
            self.sport_menu.configure(values=["All Sports"] + sorted(sports))
            
            # Apply initial filters
            self.apply_filters()
            
        except Exception as e:
            print(f"Error loading bets: {e}")
    
    def apply_filters(self, *args):
        """Apply filters to bet list."""
        try:
            self.filtered_bets = self.all_bets.copy()
            
            # Date filter
            date_filter = self.date_var.get()
            if date_filter != "All Time":
                cutoff_date = self.get_cutoff_date(date_filter)
                self.filtered_bets = [
                    bet for bet in self.filtered_bets
                    if datetime.strptime(bet[1][:10], "%Y-%m-%d") >= cutoff_date
                ]
            
            # Sport filter
            sport_filter = self.sport_var.get()
            if sport_filter != "All Sports":
                self.filtered_bets = [
                    bet for bet in self.filtered_bets
                    if bet[2] == sport_filter
                ]
            
            # Result filter
            result_filter = self.result_var.get()
            if result_filter != "All Results":
                if result_filter == "Pending":
                    self.filtered_bets = [
                        bet for bet in self.filtered_bets
                        if bet[9] is None or bet[9] == ''
                    ]
                else:
                    self.filtered_bets = [
                        bet for bet in self.filtered_bets
                        if bet[9] == result_filter.lower()
                    ]
            
            # Update table
            self.update_table()
            
            # Update summary
            self.update_summary()
            
        except Exception as e:
            print(f"Error applying filters: {e}")
    
    def get_cutoff_date(self, date_filter):
        """Get cutoff date for filter."""
        today = datetime.now()
        
        if date_filter == "Today":
            return datetime(today.year, today.month, today.day)
        elif date_filter == "Last 7 Days":
            return today - timedelta(days=7)
        elif date_filter == "Last 30 Days":
            return today - timedelta(days=30)
        elif date_filter == "This Month":
            return datetime(today.year, today.month, 1)
        elif date_filter == "This Year":
            return datetime(today.year, 1, 1)
        
        return datetime.min
    
    def update_table(self):
        """Update table with filtered bets."""
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add rows with color coding
        for bet in self.filtered_bets:
            bet_id, date, sport, league, match, market, odds, stake, bet_type, result, profit_loss, notes = bet[:12]
            
            # Format values
            date_str = date[:16]  # Trim seconds
            match_display = match[:30] + "..." if len(match) > 30 else match
            stake_display = f"{stake:.2f}u"
            
            # Determine row color based on result
            tags = ()
            if result == 'win':
                tags = ('win',)
            elif result == 'loss':
                tags = ('loss',)
            elif result is None or result == '':
                tags = ('pending',)
            elif result == 'void':
                tags = ('void',)
            
            # Format P/L with color
            pl_value = Decimal(str(profit_loss)) if profit_loss else Decimal('0.00')
            pl_display = f"${pl_value:+.2f}"
            
            # Insert row
            row_id = self.tree.insert(
                "", "end",
                values=(bet_id, date_str, sport, match_display, market, f"{odds:.2f}", 
                       stake_display, result.upper() if result else "PENDING", pl_display),
                tags=tags
            )
        
                # Configure tag colors - FIXED: Removed alpha channel (20) from colors
        self.tree.tag_configure('win', background='#00B050', foreground=PremiumTheme.COLORS['win'])
        self.tree.tag_configure('loss', background='#FF4C4C', foreground=PremiumTheme.COLORS['loss'])
        self.tree.tag_configure('pending', background='#FFD700', foreground=PremiumTheme.COLORS['void'])
        self.tree.tag_configure('void', background='#808080', foreground=PremiumTheme.COLORS['text_secondary'])
    
    def update_summary(self):
        """Update summary statistics."""
        try:
            total_bets = len(self.filtered_bets)
            wins = sum(1 for bet in self.filtered_bets if bet[9] == 'win')
            losses = sum(1 for bet in self.filtered_bets if bet[9] == 'loss')
            
            total_pl = sum(Decimal(str(bet[10])) for bet in self.filtered_bets if bet[10])
            
            # Update labels
            self.summary_labels["📊 Total Bets:"].configure(text=str(total_bets))
            self.summary_labels["📈 Wins:"].configure(
                text=str(wins),
                text_color=PremiumTheme.COLORS['win']
            )
            self.summary_labels["📉 Losses:"].configure(
                text=str(losses),
                text_color=PremiumTheme.COLORS['loss']
            )
            
            self.summary_labels["💰 Total P/L:"].configure(
                text=f"${total_pl:+,.2f}",
                text_color=PremiumTheme.COLORS['win'] if total_pl >= 0 else PremiumTheme.COLORS['loss']
            )
            
        except Exception as e:
            print(f"Error updating summary: {e}")
    
    def sort_table(self, col):
        """Sort table by column."""
        # Get current sort order
        current_sort = getattr(self, 'sort_column', None)
        current_reverse = getattr(self, 'sort_reverse', False)
        
        # Toggle if same column
        if current_sort == col:
            self.sort_reverse = not current_reverse
        else:
            self.sort_column = col
            self.sort_reverse = False
        
        # Sort data
        try:
            col_index = ["ID", "Date", "Sport", "Match", "Market", "Odds", "Stake", "Result", "P/L"].index(col)
            
            # Convert tree items to list
            items = [(self.tree.set(child, col), child) for child in self.tree.get_children('')]
            
            # Sort based on column type
            if col in ["ID", "Odds", "Stake", "P/L"]:
                items.sort(key=lambda x: float(x[0].replace('$', '').replace('+', '').replace('u', '')), 
                          reverse=self.sort_reverse)
            else:
                items.sort(key=lambda x: x[0], reverse=self.sort_reverse)
            
            # Rearrange items in tree
            for index, (_, child) in enumerate(items):
                self.tree.move(child, '', index)
                
        except Exception as e:
            print(f"Error sorting table: {e}")
    
    def on_search(self, event):
        """Handle search input."""
        search_text = event.widget.get().lower()
        
        if not search_text:
            self.apply_filters()
            return
        
        # Filter by search text
        filtered = []
        for bet in self.filtered_bets:
            if (search_text in bet[4].lower() or  # Match
                search_text in bet[5].lower() or  # Market
                search_text in bet[3].lower()):   # League (if exists)
                filtered.append(bet)
        
        # Update table with search results
        self.update_table_with_list(filtered)
    
    def update_table_with_list(self, bet_list):
        """Update table with specific bet list."""
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add rows
        for bet in bet_list:
            bet_id, date, sport, league, match, market, odds, stake, bet_type, result, profit_loss, notes = bet[:12]
            
            date_str = date[:16]
            match_display = match[:30] + "..." if len(match) > 30 else match
            stake_display = f"{stake:.2f}u"
            pl_value = Decimal(str(profit_loss)) if profit_loss else Decimal('0.00')
            pl_display = f"${pl_value:+.2f}"
            
            tags = ()
            if result == 'win':
                tags = ('win',)
            elif result == 'loss':
                tags = ('loss',)
            
            self.tree.insert(
                "", "end",
                values=(bet_id, date_str, sport, match_display, market, f"{odds:.2f}", 
                       stake_display, result.upper() if result else "PENDING", pl_display),
                tags=tags
            )
    
    def on_row_double_click(self, event):
        """Handle double-click on table row."""
        item = self.tree.selection()[0]
        bet_id = self.tree.item(item, 'values')[0]
        
        # Show bet details dialog
        self.show_bet_details(bet_id)
    
    def show_bet_details(self, bet_id):
        """Show detailed view of a bet."""
        # Find the bet
        bet = None
        for b in self.all_bets:
            if str(b[0]) == str(bet_id):
                bet = b
                break
        
        if not bet:
            return
        
        # Create details dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Bet #{bet_id} Details")
        dialog.geometry("600x500")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - dialog.winfo_width()) // 2
        y = self.winfo_y() + (self.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # Styling
        dialog.configure(fg_color=PremiumTheme.COLORS['card_bg'])
        
        # Bet details
        details_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        details_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Title
        title = ctk.CTkLabel(
            details_frame,
            text=f"📋 Bet #{bet_id}",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.pack(pady=(0, 20))
        
        # Details in grid
        labels = [
            ("📅 Date:", bet[1][:19]),
            ("🎯 Sport:", bet[2]),
            ("🏆 League:", bet[3] or "Not specified"),
            ("⚽ Match:", bet[4]),
            ("🎯 Market:", bet[5]),
            ("📊 Odds:", f"{bet[6]:.2f}"),
            ("💰 Stake:", f"{bet[7]:.2f} units (${bet[7] * 1:.2f})"),
            ("🔢 Bet Type:", bet[8]),
            ("🏁 Result:", bet[9].upper() if bet[9] else "PENDING"),
            ("💵 Profit/Loss:", f"${float(bet[10]):+.2f}" if bet[10] else "$0.00"),
        ]
        
        for i, (label, value) in enumerate(labels):
            row = ctk.CTkFrame(details_frame, fg_color="transparent")
            row.pack(fill="x", pady=5)
            
            label_widget = ctk.CTkLabel(
                row,
                text=label,
                font=PremiumTheme.FONTS['body_bold'],
                text_color=PremiumTheme.COLORS['text_secondary'],
                width=120,
                anchor="w"
            )
            label_widget.pack(side="left")
            
            value_color = PremiumTheme.COLORS['text_light']
            if "Profit/Loss" in label and bet[10]:
                value_color = PremiumTheme.COLORS['win'] if float(bet[10]) > 0 else PremiumTheme.COLORS['loss']
            elif "Result" in label:
                if bet[9] == 'win':
                    value_color = PremiumTheme.COLORS['win']
                elif bet[9] == 'loss':
                    value_color = PremiumTheme.COLORS['loss']
                elif bet[9] == 'void':
                    value_color = PremiumTheme.COLORS['void']
            
            value_widget = ctk.CTkLabel(
                row,
                text=value,
                font=PremiumTheme.FONTS['body'],
                text_color=value_color,
                anchor="w"
            )
            value_widget.pack(side="left", padx=(10, 0))
        
        # Notes (if any)
        if bet[11]:
            notes_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
            notes_frame.pack(fill="x", pady=(20, 0))
            
            notes_label = ctk.CTkLabel(
                notes_frame,
                text="📝 Notes:",
                font=PremiumTheme.FONTS['body_bold'],
                text_color=PremiumTheme.COLORS['text_secondary'],
                anchor="w"
            )
            notes_label.pack(anchor="w")
            
            notes_text = ctk.CTkTextbox(
                notes_frame,
                font=PremiumTheme.FONTS['body'],
                fg_color=PremiumTheme.COLORS['primary_bg'],
                text_color=PremiumTheme.COLORS['text_light'],
                height=60,
                width=400
            )
            notes_text.pack(pady=(5, 0))
            notes_text.insert("1.0", bet[11])
            notes_text.configure(state="disabled")
        
        # Close button
        close_btn = ctk.CTkButton(
            dialog,
            text="Close",
            command=dialog.destroy,
            font=PremiumTheme.FONTS['body_bold'],
            fg_color=PremiumTheme.COLORS['button_primary'],
            hover_color=PremiumTheme.COLORS['button_hover'],
            text_color=PremiumTheme.COLORS['text_light'],
            height=40,
            width=100
        )
        close_btn.pack(pady=(20, 30))
    
    def clear_filters(self):
        """Clear all filters."""
        self.date_var.set("All Time")
        self.sport_var.set("All Sports")
        self.result_var.set("All Results")
        self.apply_filters()
    
    def export_to_csv(self):
        """Export filtered bets to CSV."""
        try:
            from tkinter import filedialog
            import csv
            
            # Ask for save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if not filename:
                return
            
            # Write to CSV
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header
                writer.writerow(["ID", "Date", "Sport", "League", "Match", "Market", 
                                "Odds", "Stake", "Bet Type", "Result", "Profit/Loss", "Notes"])
                
                # Write data
                for bet in self.filtered_bets:
                    writer.writerow(bet[:12])
            
            # Show success message
            messagebox.showinfo("Export Successful", 
                              f"Exported {len(self.filtered_bets)} bets to {filename}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {str(e)}")
