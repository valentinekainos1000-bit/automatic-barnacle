"""
PREMIUM BET ENTRY FORM - Real-time calculations, validation, stunning UI
"""

import customtkinter as ctk
from datetime import datetime
from decimal import Decimal, InvalidOperation
import re
from tkinter import messagebox

from gui.themes import PremiumTheme, SoundEffects
from config import SPORTS_CATEGORIES, VALID_BET_TYPES, VALID_RESULTS, DEFAULT_UNIT_VALUE


class BetEntryFrame(ctk.CTkFrame):
    """Premium bet entry form with real-time calculations."""
    
    def __init__(self, parent, db, bankroll_manager):
        super().__init__(parent)
        
        self.db = db
        self.bankroll_manager = bankroll_manager
        
        # Current bankroll for validation
        self.current_bankroll = Decimal('0.00')
        if self.bankroll_manager.is_bankroll_set():
            self.current_bankroll = self.bankroll_manager.get_bankroll_summary().get_balance()
        
        # Form data
        self.form_data = {
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'sport': '',
            'league': '',
            'match': '',
            'market': '',
            'odds': Decimal('0.00'),
            'stake': Decimal('0.00'),
            'bet_type': 'single',
            'result': None,
            'notes': '',
            'profit_loss': Decimal('0.00')
        }
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)  # Main form area
        
        # Create UI
        self.create_header()
        self.create_main_form()
        self.create_calculation_panel()
        self.create_quick_actions()
        
        # Start real-time updates
        self.start_real_time_updates()
    
    def create_header(self):
        """Create header with title and back button."""
        header = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            height=80,
            corner_radius=0
        )
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=(0, 20))
        header.grid_columnconfigure(0, weight=1)
        
        # Back button
        back_btn = ctk.CTkButton(
            header,
            text="← Back to Dashboard",
            command=self.go_back,
            font=PremiumTheme.FONTS['body'],
            fg_color='transparent',
            hover_color=PremiumTheme.COLORS['button_hover'],
            text_color=PremiumTheme.COLORS['text_light'],
            width=150,
            height=40
        )
        back_btn.grid(row=0, column=0, padx=30, pady=20, sticky="w")
        
        # Title
        title = ctk.CTkLabel(
            header,
            text="➕ ADD NEW BET",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.grid(row=0, column=1, padx=0, pady=20, sticky="ew")
        
        # Current bankroll
        bankroll_text = f"Current Bankroll: ${self.current_bankroll:,.2f}"
        bankroll_label = ctk.CTkLabel(
            header,
            text=bankroll_text,
            font=PremiumTheme.FONTS['body_bold'],
            text_color=PremiumTheme.COLORS['coin_gold']
        )
        bankroll_label.grid(row=0, column=2, padx=30, pady=20, sticky="e")
    
    def create_main_form(self):
        """Create the main form with input fields."""
        main_form = ctk.CTkFrame(self, fg_color="transparent")
        main_form.grid(row=1, column=0, sticky="nsew", padx=40, pady=(0, 20))
        
        # Configure grid (2 columns for responsive layout)
        main_form.grid_columnconfigure(0, weight=1)
        main_form.grid_columnconfigure(1, weight=1)
        main_form.grid_rowconfigure(7, weight=1)
        
        # ========== LEFT COLUMN ==========
        
        # Sport Selection
        sport_label = ctk.CTkLabel(
            main_form,
            text="🎯 Sport *",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        sport_label.grid(row=0, column=0, padx=(0, 20), pady=(0, 10), sticky="w")
        
        self.sport_var = ctk.StringVar(value="Football")
        self.sport_menu = ctk.CTkOptionMenu(
            main_form,
            values=SPORTS_CATEGORIES,
            variable=self.sport_var,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            dropdown_fg_color=PremiumTheme.COLORS['card_bg'],
            dropdown_font=PremiumTheme.FONTS['body'],
            width=300,
            height=40,
            corner_radius=10,
            command=self.on_sport_change
        )
        self.sport_menu.grid(row=1, column=0, padx=(0, 20), pady=(0, 20), sticky="w")
        
        # League (Optional)
        league_label = ctk.CTkLabel(
            main_form,
            text="🏆 League (Optional)",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        league_label.grid(row=2, column=0, padx=(0, 20), pady=(0, 10), sticky="w")
        
        self.league_entry = ctk.CTkEntry(
            main_form,
            placeholder_text="e.g., Premier League, NBA",
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            width=300,
            height=40,
            corner_radius=10
        )
        self.league_entry.grid(row=3, column=0, padx=(0, 20), pady=(0, 20), sticky="w")
        self.league_entry.bind('<KeyRelease>', self.on_league_change)
        
        # Match/Event
        match_label = ctk.CTkLabel(
            main_form,
            text="⚽ Match/Event *",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        match_label.grid(row=4, column=0, padx=(0, 20), pady=(0, 10), sticky="w")
        
        self.match_entry = ctk.CTkEntry(
            main_form,
            placeholder_text="e.g., Arsenal vs Chelsea",
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            width=300,
            height=40,
            corner_radius=10
        )
        self.match_entry.grid(row=5, column=0, padx=(0, 20), pady=(0, 20), sticky="w")
        self.match_entry.bind('<KeyRelease>', self.on_match_change)
        
        # Market
        market_label = ctk.CTkLabel(
            main_form,
            text="🎯 Market/Bet Type *",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        market_label.grid(row=6, column=0, padx=(0, 20), pady=(0, 10), sticky="w")
        
        self.market_entry = ctk.CTkEntry(
            main_form,
            placeholder_text="e.g., Over 2.5 Goals, 1X2",
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            width=300,
            height=40,
            corner_radius=10
        )
        self.market_entry.grid(row=7, column=0, padx=(0, 20), pady=(0, 20), sticky="w")
        self.market_entry.bind('<KeyRelease>', self.on_market_change)
        
        # ========== RIGHT COLUMN ==========
        
        # Odds
        odds_label = ctk.CTkLabel(
            main_form,
            text="📊 Odds *",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        odds_label.grid(row=0, column=1, padx=(20, 0), pady=(0, 10), sticky="w")
        
        self.odds_entry = ctk.CTkEntry(
            main_form,
            placeholder_text="e.g., 1.85",
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            width=300,
            height=40,
            corner_radius=10
        )
        self.odds_entry.grid(row=1, column=1, padx=(20, 0), pady=(0, 20), sticky="w")
        self.odds_entry.bind('<KeyRelease>', self.on_odds_change)
        
        # Stake (in units)
        stake_label = ctk.CTkLabel(
            main_form,
            text="💰 Stake (Units) *",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        stake_label.grid(row=2, column=1, padx=(20, 0), pady=(0, 10), sticky="w")
        
        stake_frame = ctk.CTkFrame(main_form, fg_color="transparent")
        stake_frame.grid(row=3, column=1, padx=(20, 0), pady=(0, 20), sticky="w")
        
        self.stake_entry = ctk.CTkEntry(
            stake_frame,
            placeholder_text="e.g., 2.5",
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            width=200,
            height=40,
            corner_radius=10
        )
        self.stake_entry.pack(side="left")
        self.stake_entry.bind('<KeyRelease>', self.on_stake_change)
        
        # Unit value display
        self.unit_label = ctk.CTkLabel(
            stake_frame,
            text=f"= ${DEFAULT_UNIT_VALUE:.2f}/unit",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        self.unit_label.pack(side="left", padx=(10, 0))
        
        # Bet Type
        bet_type_label = ctk.CTkLabel(
            main_form,
            text="🔢 Bet Type *",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        bet_type_label.grid(row=4, column=1, padx=(20, 0), pady=(0, 10), sticky="w")
        
        self.bet_type_var = ctk.StringVar(value="single")
        self.bet_type_menu = ctk.CTkOptionMenu(
            main_form,
            values=VALID_BET_TYPES,
            variable=self.bet_type_var,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            dropdown_fg_color=PremiumTheme.COLORS['card_bg'],
            dropdown_font=PremiumTheme.FONTS['body'],
            width=300,
            height=40,
            corner_radius=10,
            command=self.on_bet_type_change
        )
        self.bet_type_menu.grid(row=5, column=1, padx=(20, 0), pady=(0, 20), sticky="w")
        
        # Result (Optional - for pending bets)
        result_label = ctk.CTkLabel(
            main_form,
            text="🏁 Result (Optional)",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        result_label.grid(row=6, column=1, padx=(20, 0), pady=(0, 10), sticky="w")
        
        self.result_var = ctk.StringVar(value="")
        self.result_menu = ctk.CTkOptionMenu(
            main_form,
            values=[""] + VALID_RESULTS,
            variable=self.result_var,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            dropdown_fg_color=PremiumTheme.COLORS['card_bg'],
            dropdown_font=PremiumTheme.FONTS['body'],
            width=300,
            height=40,
            corner_radius=10,
            command=self.on_result_change
        )
        self.result_menu.grid(row=7, column=1, padx=(20, 0), pady=(0, 20), sticky="w")
        
        # Notes
        notes_label = ctk.CTkLabel(
            main_form,
            text="📝 Notes (Optional)",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        notes_label.grid(row=8, column=0, columnspan=2, padx=0, pady=(20, 10), sticky="w")
        
        self.notes_text = ctk.CTkTextbox(
            main_form,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            text_color=PremiumTheme.COLORS['text_light'],
            width=640,
            height=100,
            corner_radius=10
        )
        self.notes_text.grid(row=9, column=0, columnspan=2, padx=0, pady=(0, 20), sticky="w")
        self.notes_text.bind('<KeyRelease>', self.on_notes_change)
        
        # Form validation indicators
        self.create_validation_indicators(main_form)
    
    def create_validation_indicators(self, parent):
        """Create validation indicators for required fields."""
        # We'll create a frame at the bottom to show validation status
        self.validation_frame = ctk.CTkFrame(parent, fg_color="transparent", height=50)
        self.validation_frame.grid(row=10, column=0, columnspan=2, padx=0, pady=(20, 0), sticky="w")
        
        # Required fields label
        required_label = ctk.CTkLabel(
            self.validation_frame,
            text="* Required fields",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        required_label.pack(side="left", padx=(0, 20))
        
        # Validation status
        self.validation_status = ctk.CTkLabel(
            self.validation_frame,
            text="❌ Form incomplete",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['loss']
        )
        self.validation_status.pack(side="left")
    
    def create_calculation_panel(self):
        """Create real-time calculation panel."""
        calc_frame = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['card_bg'],
            corner_radius=20,
            border_width=2,
            border_color=PremiumTheme.COLORS['border']
        )
        calc_frame.grid(row=2, column=0, sticky="ew", padx=40, pady=(0, 20))
        calc_frame.grid_columnconfigure(0, weight=1)
        
        # Title
        calc_title = ctk.CTkLabel(
            calc_frame,
            text="🧮 Real-time Calculations",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        calc_title.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Calculation grid
        calc_grid = ctk.CTkFrame(calc_frame, fg_color="transparent")
        calc_grid.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        # Configure 4 columns
        for i in range(4):
            calc_grid.grid_columnconfigure(i, weight=1)
        
        # Stake in USD
        self.stake_usd_label = self.create_calc_card(
            calc_grid, 
            "💰 Stake in USD", 
            "$0.00", 
            0
        )
        
        # Potential Profit
        self.profit_label = self.create_calc_card(
            calc_grid, 
            "📈 Potential Profit", 
            "$0.00", 
            1
        )
        
        # Potential Loss
        self.loss_label = self.create_calc_card(
            calc_grid, 
            "📉 Potential Loss", 
            "$0.00", 
            2
        )
        
        # ROI if Win
        self.roi_label = self.create_calc_card(
            calc_grid, 
            "🎯 ROI if Win", 
            "0%", 
            3
        )
        
        # Risk/Reward Ratio
        self.risk_reward_label = ctk.CTkLabel(
            calc_grid,
            text="⚖️ Risk/Reward: 0.00",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        self.risk_reward_label.grid(row=2, column=0, columnspan=4, padx=10, pady=(10, 0))
        
        # Bankroll Percentage
        self.bankroll_percent_label = ctk.CTkLabel(
            calc_grid,
            text="🏦 Stake is 0% of bankroll",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        self.bankroll_percent_label.grid(row=3, column=0, columnspan=4, padx=10, pady=(5, 0))
    
    def create_calc_card(self, parent, title, value, column):
        """Create a calculation card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            corner_radius=12,
            width=150,
            height=80
        )
        card.grid(row=1, column=column, padx=10, pady=5, sticky="nsew")
        
        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        title_label.pack(pady=(10, 5))
        
        # Value
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=PremiumTheme.FONTS['body_bold'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        value_label.pack(pady=(0, 10))
        
        return value_label
    
    def create_quick_actions(self):
        """Create quick action buttons at the bottom."""
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.grid(row=3, column=0, sticky="ew", padx=40, pady=(0, 20))
        
        # Configure 3 columns
        for i in range(3):
            actions_frame.grid_columnconfigure(i, weight=1)
        
        # Clear Form Button
        clear_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️ Clear Form",
            command=self.clear_form,
            font=PremiumTheme.FONTS['body_bold'],
            fg_color=PremiumTheme.COLORS['loss'],
            hover_color="#FF3333",
            text_color=PremiumTheme.COLORS['text_light'],
            height=50,
            corner_radius=15,
            width=200
        )
        clear_btn.grid(row=0, column=0, padx=10, pady=10)
        
        # Save as Pending Button
        pending_btn = ctk.CTkButton(
            actions_frame,
            text="⏳ Save as Pending",
            command=lambda: self.save_bet(pending=True),
            font=PremiumTheme.FONTS['body_bold'],
            fg_color=PremiumTheme.COLORS['void'],
            hover_color="#FFE44D",
            text_color=PremiumTheme.COLORS['text_dark'],
            height=50,
            corner_radius=15,
            width=200
        )
        pending_btn.grid(row=0, column=1, padx=10, pady=10)
        
        # Save Bet Button (with gradient)
        save_gradient = PremiumTheme.create_gradient(
            PremiumTheme.COLORS['secondary_bg'],
            PremiumTheme.COLORS['gradient_end'],
            width=200,
            height=50
        )
        
        self.save_btn = ctk.CTkButton(
            actions_frame,
            text="✅ SAVE BET",
            command=lambda: self.save_bet(pending=False),
            image=save_gradient,
            font=PremiumTheme.FONTS['body_bold'],
            fg_color='transparent',
            hover_color=PremiumTheme.COLORS['button_hover'],
            text_color=PremiumTheme.COLORS['text_light'],
            height=50,
            corner_radius=15,
            width=200,
            state="disabled"  # Initially disabled
        )
        self.save_btn.grid(row=0, column=2, padx=10, pady=10)
    
    def start_real_time_updates(self):
        """Start real-time calculation updates."""
        self.update_calculations()
        self.validate_form()
    
    # ========== EVENT HANDLERS ==========
    
    def on_sport_change(self, choice):
        """Handle sport selection change."""
        self.form_data['sport'] = choice
        self.validate_form()
    
    def on_league_change(self, event):
        """Handle league input change."""
        self.form_data['league'] = self.league_entry.get()
    
    def on_match_change(self, event):
        """Handle match input change."""
        self.form_data['match'] = self.match_entry.get()
        self.validate_form()
    
    def on_market_change(self, event):
        """Handle market input change."""
        self.form_data['market'] = self.market_entry.get()
        self.validate_form()
    
    def on_odds_change(self, event):
        """Handle odds input change with validation."""
        try:
            value = self.odds_entry.get().strip()
            if value:
                odds = Decimal(value)
                if odds >= Decimal('1.01'):
                    self.form_data['odds'] = odds
                    # Visual feedback for good odds
                    self.odds_entry.configure(
                        border_color=PremiumTheme.COLORS['win'],
                        text_color=PremiumTheme.COLORS['win']
                    )
                else:
                    self.odds_entry.configure(
                        border_color=PremiumTheme.COLORS['loss'],
                        text_color=PremiumTheme.COLORS['loss']
                    )
            else:
                self.form_data['odds'] = Decimal('0.00')
                self.odds_entry.configure(
                    border_color=PremiumTheme.COLORS['border'],
                    text_color=PremiumTheme.COLORS['text_light']
                )
        except (InvalidOperation, ValueError):
            self.odds_entry.configure(
                border_color=PremiumTheme.COLORS['loss'],
                text_color=PremiumTheme.COLORS['loss']
            )
        
        self.update_calculations()
        self.validate_form()
    
    def on_stake_change(self, event):
        """Handle stake input change with validation."""
        try:
            value = self.stake_entry.get().strip()
            if value:
                stake = Decimal(value)
                if stake > Decimal('0.00'):
                    self.form_data['stake'] = stake
                    
                    # Check if stake is within bankroll
                    stake_usd = stake * DEFAULT_UNIT_VALUE
                    if self.current_bankroll > 0:
                        percent = (stake_usd / self.current_bankroll) * 100
                        
                        # Color code based on risk
                        if percent <= 5:
                            color = PremiumTheme.COLORS['win']
                        elif percent <= 10:
                            color = PremiumTheme.COLORS['void']
                        else:
                            color = PremiumTheme.COLORS['loss']
                        
                        self.stake_entry.configure(
                            border_color=color,
                            text_color=color
                        )
                else:
                    self.stake_entry.configure(
                        border_color=PremiumTheme.COLORS['loss'],
                        text_color=PremiumTheme.COLORS['loss']
                    )
            else:
                self.form_data['stake'] = Decimal('0.00')
                self.stake_entry.configure(
                    border_color=PremiumTheme.COLORS['border'],
                    text_color=PremiumTheme.COLORS['text_light']
                )
        except (InvalidOperation, ValueError):
            self.stake_entry.configure(
                border_color=PremiumTheme.COLORS['loss'],
                text_color=PremiumTheme.COLORS['loss']
            )
        
        self.update_calculations()
        self.validate_form()
    
    def on_bet_type_change(self, choice):
        """Handle bet type selection change."""
        self.form_data['bet_type'] = choice
    
    def on_result_change(self, choice):
        """Handle result selection change."""
        self.form_data['result'] = choice if choice else None
        self.update_calculations()
    
    def on_notes_change(self, event):
        """Handle notes text change."""
        self.form_data['notes'] = self.notes_text.get("1.0", "end-1c")
    
    # ========== CALCULATION METHODS ==========
    
    def update_calculations(self):
        """Update all real-time calculations."""
        try:
            odds = self.form_data['odds']
            stake = self.form_data['stake']
            result = self.form_data['result']
            
            # Stake in USD
            stake_usd = stake * DEFAULT_UNIT_VALUE
            self.stake_usd_label.configure(
                text=f"${stake_usd:.2f}",
                text_color=PremiumTheme.COLORS['coin_gold']
            )
            
            # Potential profit (if win)
            if odds > Decimal('0.00') and stake > Decimal('0.00'):
                potential_profit = (odds * stake_usd) - stake_usd
                self.profit_label.configure(
                    text=f"${potential_profit:+,.2f}",
                    text_color=PremiumTheme.COLORS['win']
                )
                
                # Potential loss (if loss)
                potential_loss = -stake_usd
                self.loss_label.configure(
                    text=f"${potential_loss:+,.2f}",
                    text_color=PremiumTheme.COLORS['loss']
                )
                
                # ROI if win
                roi = (potential_profit / stake_usd) * 100 if stake_usd > 0 else 0
                self.roi_label.configure(
                    text=f"{roi:+.1f}%",
                    text_color=PremiumTheme.COLORS['win'] if roi > 0 else PremiumTheme.COLORS['loss']
                )
                
                # Risk/Reward ratio
                if potential_loss != 0:
                    risk_reward = abs(potential_profit / potential_loss)
                    self.risk_reward_label.configure(
                        text=f"⚖️ Risk/Reward: {risk_reward:.2f}"
                    )
                
                # Bankroll percentage
                if self.current_bankroll > 0:
                    percent = (stake_usd / self.current_bankroll) * 100
                    if percent <= 5:
                        color = PremiumTheme.COLORS['win']
                        risk_level = "Low"
                    elif percent <= 10:
                        color = PremiumTheme.COLORS['void']
                        risk_level = "Medium"
                    else:
                        color = PremiumTheme.COLORS['loss']
                        risk_level = "High"
                    
                    self.bankroll_percent_label.configure(
                        text=f"🏦 Stake is {percent:.1f}% of bankroll ({risk_level} Risk)",
                        text_color=color
                    )
                
                # If result is set, show actual profit/loss
                if result:
                    if result == 'win':
                        actual_profit = potential_profit
                        self.profit_label.configure(
                            text=f"✅ ${actual_profit:+,.2f}",
                            text_color=PremiumTheme.COLORS['win']
                        )
                    elif result == 'loss':
                        actual_loss = potential_loss
                        self.loss_label.configure(
                            text=f"❌ ${actual_loss:+,.2f}",
                            text_color=PremiumTheme.COLORS['loss']
                        )
                    elif result == 'void':
                        self.profit_label.configure(
                            text="⚖️ $0.00",
                            text_color=PremiumTheme.COLORS['void']
                        )
                        self.loss_label.configure(
                            text="⚖️ $0.00",
                            text_color=PremiumTheme.COLORS['void']
                        )
            
        except Exception as e:
            print(f"Calculation error: {e}")
    
    def validate_form(self):
        """Validate the form and update save button state."""
        try:
            # Check required fields
            errors = []
            
            if not self.form_data['sport']:
                errors.append("Sport is required")
            
            if not self.form_data['match']:
                errors.append("Match/Event is required")
            
            if not self.form_data['market']:
                errors.append("Market is required")
            
            if self.form_data['odds'] <= Decimal('1.00'):
                errors.append("Odds must be greater than 1.00")
            
            if self.form_data['stake'] <= Decimal('0.00'):
                errors.append("Stake must be greater than 0")
            
            # Check if stake exceeds bankroll
            stake_usd = self.form_data['stake'] * DEFAULT_UNIT_VALUE
            if stake_usd > self.current_bankroll:
                errors.append(f"Stake (${stake_usd:.2f}) exceeds bankroll (${self.current_bankroll:.2f})")
            
            if errors:
                self.validation_status.configure(
                    text=f"❌ {len(errors)} error(s): {', '.join(errors[:2])}",
                    text_color=PremiumTheme.COLORS['loss']
                )
                self.save_btn.configure(state="disabled")
                return False
            else:
                self.validation_status.configure(
                    text="✅ Form is valid",
                    text_color=PremiumTheme.COLORS['win']
                )
                self.save_btn.configure(state="normal")
                return True
                
        except Exception as e:
            print(f"Validation error: {e}")
            return False
    
    # ========== ACTION METHODS ==========
    
    def clear_form(self):
        """Clear the entire form."""
        # Reset form data
        self.form_data = {
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'sport': 'Football',
            'league': '',
            'match': '',
            'market': '',
            'odds': Decimal('0.00'),
            'stake': Decimal('0.00'),
            'bet_type': 'single',
            'result': None,
            'notes': '',
            'profit_loss': Decimal('0.00')
        }
        
        # Reset UI
        self.sport_var.set("Football")
        self.league_entry.delete(0, 'end')
        self.match_entry.delete(0, 'end')
        self.market_entry.delete(0, 'end')
        self.odds_entry.delete(0, 'end')
        self.stake_entry.delete(0, 'end')
        self.bet_type_var.set("single")
        self.result_var.set("")
        self.notes_text.delete("1.0", "end")
        
        # Reset validation
        self.odds_entry.configure(
            border_color=PremiumTheme.COLORS['border'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        self.stake_entry.configure(
            border_color=PremiumTheme.COLORS['border'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        
        # Update calculations
        self.update_calculations()
        self.validate_form()
        
        # Play sound
        SoundEffects.play_coin_sound()
    
    def save_bet(self, pending=False):
        """Save the bet to database."""
        if not self.validate_form():
            messagebox.showerror("Validation Error", "Please fix all errors before saving.")
            return
        
        try:
            # Calculate profit/loss if result is set
            profit_loss = Decimal('0.00')
            if self.form_data['result']:
                stake_usd = self.form_data['stake'] * DEFAULT_UNIT_VALUE
                
                if self.form_data['result'] == 'win':
                    profit_loss = (self.form_data['odds'] * stake_usd) - stake_usd
                elif self.form_data['result'] == 'loss':
                    profit_loss = -stake_usd
                elif self.form_data['result'] == 'void':
                    profit_loss = Decimal('0.00')
                # Note: cashout and 2UP need special handling
            
            # Prepare bet data
            bet_data = {
                'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'sport': self.form_data['sport'],
                'league': self.form_data['league'],
                'match': self.form_data['match'],
                'market': self.form_data['market'],
                'odds': float(self.form_data['odds']),
                'stake': float(self.form_data['stake']),
                'bet_type': self.form_data['bet_type'],
                'result': self.form_data['result'] if not pending else None,
                'profit_loss': float(profit_loss),
                'notes': self.form_data['notes']
            }
            
            # Save to database
            bet_id = self.db.add_bet(bet_data)
            
            if bet_id:
                # Update bankroll if result is set
                if self.form_data['result'] and not pending:
                    success, message = self.bankroll_manager.update_bankroll_from_bet(profit_loss)
                
                # Show success message
                if pending:
                    message = f"✅ Bet #{bet_id} saved as PENDING"
                    SoundEffects.play_coin_sound()
                else:
                    message = f"✅ Bet #{bet_id} saved successfully!"
                    if self.form_data['result'] == 'win':
                        SoundEffects.play_win_sound()
                    elif self.form_data['result'] == 'loss':
                        SoundEffects.play_loss_sound()
                    else:
                        SoundEffects.play_coin_sound()
                
                # Show notification
                self.show_success_notification(message)
                
                # Clear form for next bet
                if not pending:
                    self.clear_form()
                
                # Update bankroll display in parent if possible
                parent = self.master
                while parent and not hasattr(parent, 'update_bankroll_display'):
                    parent = parent.master
                
                if parent and hasattr(parent, 'update_bankroll_display'):
                    parent.update_bankroll_display()
            
            else:
                raise Exception("Failed to save bet to database")
                
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save bet: {str(e)}")
    
    def show_success_notification(self, message):
        """Show a success notification."""
        # Create notification overlay
        notification = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['win'],
            corner_radius=20,
            border_width=2,
            border_color=PremiumTheme.COLORS['border']
        )
        
        # Center the notification
        notification.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.6, relheight=0.2)
        
        # Message
        msg_label = ctk.CTkLabel(
            notification,
            text=message,
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        msg_label.pack(expand=True)
        
        # Auto-remove after 3 seconds
        self.after(3000, notification.destroy)
    
    def go_back(self):
        """Navigate back to dashboard."""
        parent = self.master
        while parent and not hasattr(parent, 'show_dashboard'):
            parent = parent.master
        
        if parent and hasattr(parent, 'show_dashboard'):
            parent.show_dashboard()
    
    def prefill_market(self, market):
        """Prefill market field (for quick bet buttons)."""
        self.market_entry.delete(0, 'end')
        self.market_entry.insert(0, market)
        self.form_data['market'] = market
        self.validate_form()
