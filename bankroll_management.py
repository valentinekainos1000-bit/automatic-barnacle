"""
PREMIUM BANKROLL MANAGEMENT - Stage 4
Deep blue/gold theme with real-time updates and animations
"""

import customtkinter as ctk
from datetime import datetime
from decimal import Decimal, InvalidOperation
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import messagebox

from gui.themes import PremiumTheme, SoundEffects
from config import MINIMUM_DEPOSIT, MINIMUM_WITHDRAWAL


class BankrollManagementFrame(ctk.CTkFrame):
    """Premium bankroll management interface with your exact vision."""
    
    def __init__(self, parent, db, bankroll_manager):
        super().__init__(parent)
        
        self.db = db
        self.bankroll_manager = bankroll_manager
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)  # Main content area
        
        # Create UI components
        self.create_header()
        self.create_bankroll_summary()
        self.create_transaction_forms()
        self.create_history_table()
        self.create_graph_panel()
        self.create_footer()
        
        # Load initial data
        self.update_display()
    
    def create_header(self):
        """Create header with title and current date."""
        header = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            height=80,
            corner_radius=0
        )
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=(0, 20))
        header.grid_columnconfigure(0, weight=1)
        
        # Title with coin icon
        title = ctk.CTkLabel(
            header,
            text="💰 BANKROLL MANAGEMENT",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['coin_gold']
        )
        title.grid(row=0, column=0, padx=40, pady=20, sticky="w")
        
        # Current date
        today = datetime.now().strftime("%b %d, %Y")
        date_label = ctk.CTkLabel(
            header,
            text=f"📅 {today}",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        date_label.grid(row=0, column=1, padx=40, pady=20, sticky="e")
        
        # Gradient background
        gradient = PremiumTheme.create_gradient(
            PremiumTheme.COLORS['secondary_bg'],
            PremiumTheme.COLORS['gradient_end'],
            width=1920,
            height=80,
            direction='horizontal'
        )
        gradient_label = ctk.CTkLabel(header, image=gradient, text='')
        gradient_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        # Bring text to front
        title.lift()
        date_label.lift()
    
    def create_bankroll_summary(self):
        """Create animated bankroll summary panel."""
        summary_frame = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            corner_radius=20
        )
        summary_frame.grid(row=1, column=0, sticky="ew", padx=40, pady=(0, 20))
        
        # Configure 3 columns
        for i in range(3):
            summary_frame.grid_columnconfigure(i, weight=1)
        
        # Title
        title = ctk.CTkLabel(
            summary_frame,
            text="📊 BANKROLL SUMMARY",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.grid(row=0, column=0, columnspan=3, padx=20, pady=(20, 10), sticky="w")
        
        # Create 3 summary cards
        self.summary_cards = {}
        cards = [
            ("🏦 Current Balance", "$0.00", "balance", 0),
            ("📈 Total Profit", "$0.00", "profit", 1),
            ("💰 Starting Balance", "$0.00", "starting", 2),
        ]
        
        for text, value, key, col in cards:
            card = self.create_summary_card(summary_frame, text, value, col)
            self.summary_cards[key] = card
        
        # Bankroll meter (progress bar)
        meter_frame = ctk.CTkFrame(summary_frame, fg_color="transparent")
        meter_frame.grid(row=2, column=0, columnspan=3, padx=20, pady=(20, 20), sticky="ew")
        
        meter_label = ctk.CTkLabel(
            meter_frame,
            text="🏦 Bankroll Health:",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        meter_label.pack(side="left")
        
        self.bankroll_meter = ctk.CTkProgressBar(
            meter_frame,
            width=300,
            height=15,
            progress_color=PremiumTheme.COLORS['win'],
            corner_radius=7
        )
        self.bankroll_meter.pack(side="left", padx=(20, 10))
        self.bankroll_meter.set(0.5)  # Start at 50%
        
        self.meter_text = ctk.CTkLabel(
            meter_frame,
            text="Stable",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['win']
        )
        self.meter_text.pack(side="left")
    
    def create_summary_card(self, parent, title, value, column):
        """Create a premium summary card with animations."""
        card = ctk.CTkFrame(
            parent,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            corner_radius=15,
            border_width=1,
            border_color=PremiumTheme.COLORS['border'],
            height=100
        )
        card.grid(row=1, column=column, padx=10, pady=10, sticky="nsew")
        
        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title_label.pack(pady=(15, 5))
        
        # Value (will be updated)
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['coin_gold']
        )
        value_label.pack(pady=(0, 15))
        
        return value_label
    
    def create_transaction_forms(self):
        """Create deposit and withdrawal forms side by side."""
        forms_frame = ctk.CTkFrame(self, fg_color="transparent")
        forms_frame.grid(row=2, column=0, sticky="ew", padx=40, pady=(0, 20))
        
        # Configure 2 columns
        forms_frame.grid_columnconfigure(0, weight=1)
        forms_frame.grid_columnconfigure(1, weight=1)
        
        # Deposit Form
        deposit_frame = self.create_transaction_form(
            forms_frame,
            "💰 MAKE DEPOSIT",
            "deposit",
            "Reason (e.g., 'Monthly funding', 'Top up'):",
            0
        )
        
        # Withdrawal Form
        withdrawal_frame = self.create_transaction_form(
            forms_frame,
            "💳 MAKE WITHDRAWAL",
            "withdrawal",
            "Purpose (e.g., 'Profit taking', 'Emergency'):",
            1
        )
    
    def create_transaction_form(self, parent, title, txn_type, detail_label, column):
        """Create a transaction form (deposit or withdrawal)."""
        form = ctk.CTkFrame(
            parent,
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            corner_radius=20
        )
        form.grid(row=0, column=column, padx=10, pady=5, sticky="nsew")
        
        # Title
        title_label = ctk.CTkLabel(
            form,
            text=title,
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title_label.pack(pady=(20, 10))
        
        # Amount input with slider
        amount_frame = ctk.CTkFrame(form, fg_color="transparent")
        amount_frame.pack(pady=(0, 10), padx=20)
        
        amount_label = ctk.CTkLabel(
            amount_frame,
            text="Amount ($):",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        amount_label.pack(side="left", padx=(0, 10))
        
        # Amount entry
        amount_var = ctk.StringVar(value="0.00")
        amount_entry = ctk.CTkEntry(
            amount_frame,
            textvariable=amount_var,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['primary_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            width=120,
            height=35,
            corner_radius=10
        )
        amount_entry.pack(side="left")
        
        # Quick amount buttons
        quick_buttons_frame = ctk.CTkFrame(form, fg_color="transparent")
        quick_buttons_frame.pack(pady=(0, 15))
        
        quick_amounts = ["10", "25", "50", "100", "250", "500"]
        for amount in quick_amounts:
            btn = ctk.CTkButton(
                quick_buttons_frame,
                text=f"${amount}",
                width=60,
                height=30,
                font=PremiumTheme.FONTS['small'],
                fg_color=PremiumTheme.COLORS['button_primary'],
                hover_color=PremiumTheme.COLORS['button_hover'],
                command=lambda a=amount, var=amount_var: var.set(a)
            )
            btn.pack(side="left", padx=2)
        
        # Detail input
        detail_frame = ctk.CTkFrame(form, fg_color="transparent")
        detail_frame.pack(pady=(0, 10), padx=20, fill="x")
        
        detail_text = ctk.CTkLabel(
            detail_frame,
            text=detail_label,
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        detail_text.pack(anchor="w")
        
        detail_entry = ctk.CTkEntry(
            detail_frame,
            placeholder_text=f"Enter {detail_label.lower()}",
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['primary_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            height=35,
            corner_radius=10
        )
        detail_entry.pack(fill="x", pady=(5, 0))
        
        # Notes (optional)
        notes_frame = ctk.CTkFrame(form, fg_color="transparent")
        notes_frame.pack(pady=(0, 10), padx=20, fill="x")
        
        notes_label = ctk.CTkLabel(
            notes_frame,
            text="📝 Notes (optional):",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        notes_label.pack(anchor="w")
        
        notes_entry = ctk.CTkEntry(
            notes_frame,
            placeholder_text="Additional notes...",
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['primary_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            height=35,
            corner_radius=10
        )
        notes_entry.pack(fill="x", pady=(5, 0))
        
        # Submit button with gradient
        submit_gradient = PremiumTheme.create_gradient(
            PremiumTheme.COLORS['secondary_bg'] if txn_type == "deposit" else PremiumTheme.COLORS['button_primary'],
            PremiumTheme.COLORS['gradient_end'] if txn_type == "deposit" else PremiumTheme.COLORS['loss'],
            width=200,
            height=45
        )
        
        submit_btn = ctk.CTkButton(
            form,
            text=f"✅ {txn_type.upper()}",
            image=submit_gradient,
            command=lambda: self.process_transaction(
                txn_type,
                amount_var.get(),
                detail_entry.get(),
                notes_entry.get()
            ),
            font=PremiumTheme.FONTS['body_bold'],
            fg_color='transparent',
            hover_color=PremiumTheme.COLORS['button_hover'],
            text_color=PremiumTheme.COLORS['text_light'],
            height=45,
            corner_radius=15
        )
        submit_btn.pack(pady=(10, 20))
        
        # Store references
        if txn_type == "deposit":
            self.deposit_amount = amount_var
            self.deposit_reason = detail_entry
            self.deposit_notes = notes_entry
        else:
            self.withdrawal_amount = amount_var
            self.withdrawal_purpose = detail_entry
            self.withdrawal_notes = notes_entry
        
        return form
    
    def create_history_table(self):
        """Create transaction history table with filters."""
        history_frame = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            corner_radius=20
        )
        history_frame.grid(row=3, column=0, sticky="ew", padx=40, pady=(0, 20))
        history_frame.grid_columnconfigure(0, weight=1)
        history_frame.grid_rowconfigure(1, weight=1)
        
        # Title and filters
        title_frame = ctk.CTkFrame(history_frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        
        title = ctk.CTkLabel(
            title_frame,
            text="📜 TRANSACTION HISTORY",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.pack(side="left")
        
        # Filter buttons
        filter_frame = ctk.CTkFrame(title_frame, fg_color="transparent")
        filter_frame.pack(side="right")
        
        filters = ["All", "Deposits", "Withdrawals", "Last 7 Days", "Last 30 Days"]
        for filter_text in filters:
            btn = ctk.CTkButton(
                filter_frame,
                text=filter_text,
                width=80,
                height=30,
                font=PremiumTheme.FONTS['small'],
                fg_color=PremiumTheme.COLORS['button_primary'],
                hover_color=PremiumTheme.COLORS['button_hover'],
                command=lambda f=filter_text: self.filter_transactions(f)
            )
            btn.pack(side="left", padx=2)
        
        # Create treeview for transactions
        from tkinter import ttk
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure(
            "Bankroll.Treeview",
            background=PremiumTheme.COLORS['card_bg'],
            foreground=PremiumTheme.COLORS['text_light'],
            fieldbackground=PremiumTheme.COLORS['card_bg'],
            borderwidth=0,
            font=PremiumTheme.FONTS['body']
        )
        
        style.configure(
            "Bankroll.Treeview.Heading",
            background=PremiumTheme.COLORS['primary_bg'],
            foreground=PremiumTheme.COLORS['text_light'],
            font=PremiumTheme.FONTS['body_bold'],
            relief='flat'
        )
        
        # Create treeview
        columns = ("ID", "Date", "Type", "Amount", "Details", "Notes")
        self.tree = ttk.Treeview(
            history_frame,
            columns=columns,
            show="headings",
            style="Bankroll.Treeview",
            height=8
        )
        
        # Configure columns
        column_widths = [50, 120, 100, 100, 150, 150]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor='center')
        
        # Add scrollbars
        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Grid layout
        self.tree.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))
        scrollbar.grid(row=1, column=1, sticky="ns")
        
        # Summary row
        summary_frame = ctk.CTkFrame(history_frame, fg_color="transparent")
        summary_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        
        self.total_deposits = ctk.CTkLabel(
            summary_frame,
            text="Total Deposits: $0.00",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['win']
        )
        self.total_deposits.pack(side="left", padx=20)
        
        self.total_withdrawals = ctk.CTkLabel(
            summary_frame,
            text="Total Withdrawals: $0.00",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['loss']
        )
        self.total_withdrawals.pack(side="left", padx=20)
        
        self.net_flow = ctk.CTkLabel(
            summary_frame,
            text="Net Cash Flow: $0.00",
            font=PremiumTheme.FONTS['body_bold'],
            text_color=PremiumTheme.COLORS['coin_gold']
        )
        self.net_flow.pack(side="left", padx=20)
    
    def create_graph_panel(self):
        """Create bankroll growth graph."""
        graph_frame = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            corner_radius=20
        )
        graph_frame.grid(row=4, column=0, sticky="ew", padx=40, pady=(0, 20))
        graph_frame.grid_columnconfigure(0, weight=1)
        graph_frame.grid_rowconfigure(1, weight=1)
        
        # Title and period selector
        title_frame = ctk.CTkFrame(graph_frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        
        title = ctk.CTkLabel(
            title_frame,
            text="📈 BANKROLL GROWTH",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.pack(side="left")
        
        # Period selector
        period_frame = ctk.CTkFrame(title_frame, fg_color="transparent")
        period_frame.pack(side="right")
        
        periods = ["7D", "30D", "90D", "1Y", "ALL"]
        for period in periods:
            btn = ctk.CTkButton(
                period_frame,
                text=period,
                width=50,
                height=30,
                font=PremiumTheme.FONTS['small'],
                fg_color=PremiumTheme.COLORS['button_primary'],
                hover_color=PremiumTheme.COLORS['button_hover'],
                command=lambda p=period: self.update_graph(p)
            )
            btn.pack(side="left", padx=2)
        
        # Graph canvas
        self.graph_canvas_frame = ctk.CTkFrame(graph_frame, fg_color="transparent")
        self.graph_canvas_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
    
    def create_footer(self):
        """Create footer with daily stats."""
        footer = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            height=50,
            corner_radius=0
        )
        footer.grid(row=5, column=0, sticky="ew", padx=0, pady=(0, 0))
        
        # Configure 3 columns
        for i in range(3):
            footer.grid_columnconfigure(i, weight=1)
        
        # Today's transactions
        today = datetime.now().strftime("%Y-%m-%d")
        
        self.today_deposits = ctk.CTkLabel(
            footer,
            text="Today's Deposits: $0.00",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        self.today_deposits.grid(row=0, column=0, padx=20, pady=10)
        
        self.today_withdrawals = ctk.CTkLabel(
            footer,
            text="Today's Withdrawals: $0.00",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        self.today_withdrawals.grid(row=0, column=1, padx=20, pady=10)
        
        self.today_net = ctk.CTkLabel(
            footer,
            text="Today's Net: $0.00",
            font=PremiumTheme.FONTS['small_bold'],
            text_color=PremiumTheme.COLORS['coin_gold']
        )
        self.today_net.grid(row=0, column=2, padx=20, pady=10)
    
    # ========== BUSINESS LOGIC METHODS ==========
    
    def update_display(self):
        """Update all display elements with current data."""
        try:
            # Update bankroll summary
            if self.bankroll_manager.is_bankroll_set():
                bankroll = self.bankroll_manager.get_bankroll_summary()
                
                # Animate balance update
                current_balance = bankroll.get_balance()
                self.summary_cards['balance'].configure(
                    text=f"${current_balance:,.2f}",
                    text_color=PremiumTheme.COLORS['coin_gold']
                )
                
                # Update profit
                profit_loss = bankroll.get_profit_loss()
                profit_color = PremiumTheme.COLORS['win'] if profit_loss >= 0 else PremiumTheme.COLORS['loss']
                self.summary_cards['profit'].configure(
                    text=f"${profit_loss:+,.2f}",
                    text_color=profit_color
                )
                
                # Update starting balance
                self.summary_cards['starting'].configure(
                    text=f"${bankroll.starting_balance:,.2f}",
                    text_color=PremiumTheme.COLORS['text_light']
                )
                
                # Update bankroll meter
                if bankroll.starting_balance > 0:
                    progress = min(1.0, float(current_balance / (bankroll.starting_balance * 2)))
                    self.bankroll_meter.set(progress)
                    
                    # Update meter text
                    if progress > 0.7:
                        self.meter_text.configure(text="Excellent", text_color=PremiumTheme.COLORS['win'])
                    elif progress > 0.4:
                        self.meter_text.configure(text="Stable", text_color=PremiumTheme.COLORS['void'])
                    else:
                        self.meter_text.configure(text="Low", text_color=PremiumTheme.COLORS['loss'])
            
            # Update transaction history
            self.load_transactions()
            
            # Update graph
            self.update_graph("30D")
            
            # Update footer stats
            self.update_footer_stats()
            
        except Exception as e:
            print(f"❌ Error updating display: {e}")
    
    def process_transaction(self, txn_type, amount_str, detail, notes):
        """Process deposit or withdrawal."""
        try:
            # Validate amount
            amount = Decimal(amount_str.replace(',', ''))
            
            if amount <= Decimal('0.00'):
                messagebox.showerror("Error", "Amount must be greater than 0")
                return
            
            # Process based on type
            if txn_type == "deposit":
                # Validate minimum
                if amount < MINIMUM_DEPOSIT:
                    messagebox.showerror(
                        "Error",
                        f"Minimum deposit is {MINIMUM_DEPOSIT}"
                    )
                    return
                
                # Record deposit
                success, message = self.bankroll_manager.record_deposit(
                    amount, detail, notes
                )
                
                if success:
                    SoundEffects.play_coin_sound()
                    
                    # Animate deposit
                    self.show_transaction_animation("deposit", amount)
                    
                    # Clear form
                    self.deposit_amount.set("0.00")
                    self.deposit_reason.delete(0, 'end')
                    self.deposit_notes.delete(0, 'end')
                else:
                    messagebox.showerror("Deposit Failed", message)
                    return
                    
            else:  # withdrawal
                # Validate minimum
                if amount < MINIMUM_WITHDRAWAL:
                    messagebox.showerror(
                        "Error",
                        f"Minimum withdrawal is {MINIMUM_WITHDRAWAL}"
                    )
                    return
                
                # Record withdrawal
                success, message = self.bankroll_manager.record_withdrawal(
                    amount, detail, notes
                )
                
                if success:
                    SoundEffects.play_coin_sound()
                    
                    # Animate withdrawal
                    self.show_transaction_animation("withdrawal", amount)
                    
                    # Clear form
                    self.withdrawal_amount.set("0.00")
                    self.withdrawal_purpose.delete(0, 'end')
                    self.withdrawal_notes.delete(0, 'end')
                else:
                    messagebox.showerror("Withdrawal Failed", message)
                    return
            
            # Update display
            self.update_display()
            
            # Notify parent window to update bankroll elsewhere
            parent = self.master
            while parent and not hasattr(parent, 'update_bankroll_display'):
                parent = parent.master
            
            if parent and hasattr(parent, 'update_bankroll_display'):
                parent.update_bankroll_display()
            
            # Show success
            messagebox.showinfo("Success", message)
            
        except (InvalidOperation, ValueError) as e:
            messagebox.showerror("Invalid Amount", "Please enter a valid amount")
        except Exception as e:
            messagebox.showerror("Error", f"Transaction failed: {str(e)}")
    
    def show_transaction_animation(self, txn_type, amount):
        """Show animation for transaction."""
        # Create animation overlay
        anim_frame = ctk.CTkFrame(
            self,
            fg_color='transparent'
        )
        anim_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.3, relheight=0.2)
        
        # Content
        if txn_type == "deposit":
            text = "💰"
            color = PremiumTheme.COLORS['win']
        else:
            text = "💳"
            color = PremiumTheme.COLORS['loss']
        
        anim_label = ctk.CTkLabel(
            anim_frame,
            text=f"{text}\n${amount:,.2f}",
            font=PremiumTheme.FONTS['title'],
            text_color=color
        )
        anim_label.pack(expand=True)
        
        # Remove after animation
        self.after(1500, anim_frame.destroy)
    
    def load_transactions(self):
        """Load transactions into table."""
        try:
            # Clear table
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Get transactions
            transactions = self.bankroll_manager.get_transaction_history()
            
            # Calculate totals
            total_deposits = Decimal('0.00')
            total_withdrawals = Decimal('0.00')
            
            for txn in transactions:
                txn_id, date, txn_type, amount, reason, purpose, notes = txn[:7]
                
                # Format for display
                date_str = date[:16]
                amount_dec = Decimal(str(amount))
                details = reason if txn_type == "deposit" else purpose
                
                # Color code
                if txn_type == "deposit":
                    type_display = "💰 DEPOSIT"
                    amount_display = f"+${amount_dec:,.2f}"
                    total_deposits += amount_dec
                    tags = ('deposit',)
                else:
                    type_display = "💳 WITHDRAWAL"
                    amount_display = f"-${amount_dec:,.2f}"
                    total_withdrawals += amount_dec
                    tags = ('withdrawal',)
                
                # Insert row
                self.tree.insert(
                    "", "end",
                    values=(txn_id, date_str, type_display, amount_display, details, notes or ""),
                    tags=tags
                )
            
            # Configure tags
            self.tree.tag_configure('deposit', foreground=PremiumTheme.COLORS['win'])
            self.tree.tag_configure('withdrawal', foreground=PremiumTheme.COLORS['loss'])
            
            # Update totals
            self.total_deposits.configure(
                text=f"Total Deposits: ${total_deposits:,.2f}",
                text_color=PremiumTheme.COLORS['win']
            )
            self.total_withdrawals.configure(
                text=f"Total Withdrawals: ${total_withdrawals:,.2f}",
                text_color=PremiumTheme.COLORS['loss']
            )
            
            net_flow = total_deposits - total_withdrawals
            net_color = PremiumTheme.COLORS['win'] if net_flow >= 0 else PremiumTheme.COLORS['loss']
            self.net_flow.configure(
                text=f"Net Cash Flow: ${net_flow:+,.2f}",
                text_color=net_color
            )
            
        except Exception as e:
            print(f"❌ Error loading transactions: {e}")
    
    def filter_transactions(self, filter_type):
        """Filter transaction history."""
        # For now, just reload all
        self.load_transactions()
    
    def update_graph(self, period="30D"):
        """Update bankroll growth graph."""
        try:
            # Clear previous graph
            for widget in self.graph_canvas_frame.winfo_children():
                widget.destroy()
            
            # Get bankroll history
            # This would require a new method in bankroll_manager
            # For now, show a placeholder
            
            placeholder = ctk.CTkLabel(
                self.graph_canvas_frame,
                text="📊 Bankroll growth graph will appear here\n(Requires additional data tracking)",
                font=PremiumTheme.FONTS['body'],
                text_color=PremiumTheme.COLORS['text_light']
            )
            placeholder.pack(expand=True)
            
        except Exception as e:
            print(f"❌ Error updating graph: {e}")
    
    def update_footer_stats(self):
        """Update footer with today's stats."""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            
            # Get today's transactions
            self.db.cursor.execute('''
                SELECT transaction_type, SUM(amount)
                FROM transactions
                WHERE DATE(date) = ?
                GROUP BY transaction_type
            ''', (today,))
            
            results = self.db.cursor.fetchall()
            
            today_deposits = Decimal('0.00')
            today_withdrawals = Decimal('0.00')
            
            for txn_type, amount in results:
                if txn_type == "deposit":
                    today_deposits = Decimal(str(amount))
                else:
                    today_withdrawals = Decimal(str(amount))
            
            # Update labels
            self.today_deposits.configure(
                text=f"Today's Deposits: ${today_deposits:,.2f}"
            )
            self.today_withdrawals.configure(
                text=f"Today's Withdrawals: ${today_withdrawals:,.2f}"
            )
            
            today_net = today_deposits - today_withdrawals
            self.today_net.configure(
                text=f"Today's Net: ${today_net:+,.2f}",
                text_color=PremiumTheme.COLORS['win'] if today_net >= 0 else PremiumTheme.COLORS['loss']
            )
            
        except Exception as e:
            print(f"❌ Error updating footer stats: {e}")


# ========== MAIN WINDOW INTEGRATION ==========
# To use this frame, we need a main window that includes it
# We'll create that next

if __name__ == "__main__":
    # Test the frame
    import sys
    from data.database import Database
    from data.bankroll_manager import BankrollManager
    
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    root = ctk.CTk()
    root.title("Bankroll Management Test")
    root.geometry("1200x800")
    
    # Initialize database and bankroll manager
    db = Database()
    bankroll_manager = BankrollManager(db)
    
    # Create frame
    frame = BankrollManagementFrame(root, db, bankroll_manager)
    frame.pack(fill="both", expand=True)
    
    root.mainloop()
