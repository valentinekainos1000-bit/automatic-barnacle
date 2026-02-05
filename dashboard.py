"""
PREMIUM DASHBOARD - Live metrics, graphs, and quick actions
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from datetime import datetime, timedelta
import threading

from gui.themes import PremiumTheme, StreakBadges, ConfettiAnimation, SoundEffects


class DashboardFrame(ctk.CTkFrame):
    """Premium dashboard with live metrics and interactive features."""
    
    def __init__(self, parent, db, bankroll_manager, analytics):
        super().__init__(parent)
        
        self.db = db
        self.bankroll_manager = bankroll_manager
        self.analytics = analytics
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)  # Main content area
        
        # Header with current bankroll
        self.create_header()
        
        # Main content area
        self.create_main_content()
        
        # Footer with daily stats
        self.create_footer()
        
        # Start live updates
        self.update_dashboard()
        
        # Animation thread
        self.animation_running = False
    
    def create_header(self):
        """Create header with app name and current bankroll."""
        header = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            height=100,
            corner_radius=0
        )
        header.grid(row=0, column=0, sticky="ew", padx=0, pady=(0, 20))
        header.grid_columnconfigure(0, weight=1)
        
        # App name with glow effect
        app_name = ctk.CTkLabel(
            header,
            text="🏆 BETTING TRACKER PRO",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        app_name.grid(row=0, column=0, padx=40, pady=20, sticky="w")
        
        # Current bankroll display (animated)
        self.bankroll_display = ctk.CTkLabel(
            header,
            text="Loading...",
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['coin_gold']
        )
        self.bankroll_display.grid(row=0, column=1, padx=40, pady=20, sticky="e")
        
        # Add subtle gradient background
        gradient = PremiumTheme.create_gradient(
            PremiumTheme.COLORS['secondary_bg'],
            PremiumTheme.COLORS['gradient_end'],
            width=1920,
            height=100,
            direction='horizontal'
        )
        gradient_label = ctk.CTkLabel(header, image=gradient, text='')
        gradient_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        # Bring text to front
        app_name.lift()
        self.bankroll_display.lift()
    
    def create_main_content(self):
        """Create main content area with metrics, graphs, and quick actions."""
        main_content = ctk.CTkFrame(self, fg_color="transparent")
        main_content.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # Configure grid (3 columns for responsive layout)
        for i in range(3):
            main_content.grid_columnconfigure(i, weight=1)
        main_content.grid_rowconfigure(0, weight=1)  # Top metrics row
        main_content.grid_rowconfigure(1, weight=2)  # Graph row
        main_content.grid_rowconfigure(2, weight=1)  # Quick actions row
        
        # ========== TOP METRICS ROW ==========
        metrics_frame = ctk.CTkFrame(main_content, fg_color="transparent")
        metrics_frame.grid(row=0, column=0, columnspan=3, sticky="nsew", pady=(0, 20))
        
        # Create 4 metric cards
        self.metric_cards = {}
        metrics = [
            ("Total Profit", "$0.00", 0, "💰"),
            ("Win Rate", "0%", 1, "🎯"),
            ("Current Streak", "0", 2, "🔥"),
            ("ROI", "0%", 3, "📈"),
        ]
        
        for i, (title, value, col, icon) in enumerate(metrics):
            card = PremiumTheme.create_metric_card(
                metrics_frame,
                title=title,
                value=value,
                change=None
            )
            card.grid(row=0, column=col, padx=10, pady=5, sticky="nsew")
            metrics_frame.grid_columnconfigure(col, weight=1)
            self.metric_cards[title] = card
        
        # ========== GRAPH ROW ==========
        graph_frame = ctk.CTkFrame(
            main_content,
            fg_color=PremiumTheme.COLORS['card_bg'],
            corner_radius=20,
            border_width=2,
            border_color=PremiumTheme.COLORS['border']
        )
        graph_frame.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=(0, 20))
        graph_frame.grid_columnconfigure(0, weight=1)
        graph_frame.grid_rowconfigure(0, weight=1)
        
        # Graph title
        graph_title = ctk.CTkLabel(
            graph_frame,
            text="📊 Profit/Loss Graph (Last 30 Days)",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        graph_title.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        # Graph controls
        controls = ctk.CTkFrame(graph_frame, fg_color="transparent")
        controls.grid(row=0, column=0, padx=20, pady=10, sticky="e")
        
        time_periods = ["7D", "30D", "90D", "1Y"]
        for i, period in enumerate(time_periods):
            btn = ctk.CTkButton(
                controls,
                text=period,
                width=50,
                height=30,
                font=PremiumTheme.FONTS['small'],
                fg_color=PremiumTheme.COLORS['button_primary'],
                hover_color=PremiumTheme.COLORS['button_hover'],
                command=lambda p=period: self.update_graph(p)
            )
            btn.grid(row=0, column=i, padx=5)
        
        # Graph canvas
        self.graph_canvas_frame = ctk.CTkFrame(graph_frame, fg_color="transparent")
        self.graph_canvas_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # ========== QUICK ACTIONS ROW ==========
        actions_frame = ctk.CTkFrame(main_content, fg_color="transparent")
        actions_frame.grid(row=2, column=0, columnspan=3, sticky="nsew")
        
        # Quick bet buttons (as per your request)
        quick_bets_label = ctk.CTkLabel(
            actions_frame,
            text="⚡ Quick Bet Buttons:",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        quick_bets_label.grid(row=0, column=0, columnspan=6, pady=(0, 10), sticky="w")
        
        # Define quick bets
        quick_bet_options = [
            ("1X2", 1.85, lambda: self.quick_bet("1X2")),
            ("OVER 2.5", 1.95, lambda: self.quick_bet("OVER 2.5")),
            ("UNDER 2.5", 1.85, lambda: self.quick_bet("UNDER 2.5")),
            ("BTTS", 1.75, lambda: self.quick_bet("BTTS")),
            ("DOUBLE CHANCE", 1.35, lambda: self.quick_bet("DOUBLE CHANCE")),
            ("CORRECT SCORE", 8.50, lambda: self.quick_bet("CORRECT SCORE")),
        ]
        
        for i, (text, odds, command) in enumerate(quick_bet_options):
            btn = PremiumTheme.create_quick_bet_button(
                actions_frame,
                text=text,
                odds=odds,
                command=command
            )
            btn.grid(row=1, column=i, padx=5, pady=5, sticky="nsew")
            actions_frame.grid_columnconfigure(i, weight=1)
    
    def create_footer(self):
        """Create footer with daily stats and milestone tracker."""
        footer = ctk.CTkFrame(
            self,
            fg_color=PremiumTheme.COLORS['card_bg'],
            height=80,
            corner_radius=0
        )
        footer.grid(row=2, column=0, sticky="ew", padx=0, pady=0)
        
        # Configure grid (3 columns)
        for i in range(3):
            footer.grid_columnconfigure(i, weight=1)
        
        # Daily stats
        daily_stats = [
            ("📅 Today's P/L", "$0.00", 0),
            ("🎯 Today's Bets", "0", 1),
            ("💰 Bankroll Change", "0%", 2),
        ]
        
        self.footer_labels = {}
        for text, value, col in daily_stats:
            frame = ctk.CTkFrame(footer, fg_color="transparent")
            frame.grid(row=0, column=col, padx=20, pady=20, sticky="nsew")
            
            label = ctk.CTkLabel(
                frame,
                text=text,
                font=PremiumTheme.FONTS['small'],
                text_color=PremiumTheme.COLORS['text_light']
            )
            label.pack()
            
            value_label = ctk.CTkLabel(
                frame,
                text=value,
                font=PremiumTheme.FONTS['body_bold'],
                text_color=PremiumTheme.COLORS['text_light']
            )
            value_label.pack()
            
            self.footer_labels[text] = value_label
        
        # Milestone progress bar
        self.milestone_frame = ctk.CTkFrame(footer, fg_color="transparent")
        self.milestone_frame.grid(row=0, column=3, padx=20, pady=20, sticky="nsew")
        
        milestone_label = ctk.CTkLabel(
            self.milestone_frame,
            text="🎯 Next Milestone:",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        milestone_label.pack(side="left", padx=(0, 10))
        
        self.milestone_progress = ctk.CTkProgressBar(
            self.milestone_frame,
            width=150,
            height=10,
            progress_color=PremiumTheme.COLORS['win']
        )
        self.milestone_progress.pack(side="left")
        self.milestone_progress.set(0)
        
        self.milestone_text = ctk.CTkLabel(
            self.milestone_frame,
            text="$0/$100",
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        self.milestone_text.pack(side="left", padx=(10, 0))
    
    def update_dashboard(self):
        """Update all dashboard metrics and graphs."""
        # Update bankroll display
        self.update_bankroll_display()
        
        # Update metric cards
        self.update_metrics()
        
        # Update graph
        self.update_graph("30D")
        
        # Update footer stats
        self.update_footer_stats()
        
        # Update milestone progress
        self.update_milestone()
        
        # Check for streak badges
        self.check_streaks()
        
        # Schedule next update
        self.after(5000, self.update_dashboard)  # Update every 5 seconds
    
    def update_bankroll_display(self):
        """Update bankroll display with animation."""
        try:
            if self.bankroll_manager.is_bankroll_set():
                bankroll = self.bankroll_manager.get_bankroll_summary()
                current_balance = bankroll.get_balance()
                
                # Animate number change
                current_text = self.bankroll_display.cget("text")
                if current_text != "Loading...":
                    current_value = float(current_text.replace('$', '').replace(',', ''))
                    
                    # Smooth animation to new value
                    steps = 10
                    increment = (current_balance - current_value) / steps
                    
                    def animate_step(step):
                        if step < steps:
                            animated_value = current_value + (increment * step)
                            self.bankroll_display.configure(
                                text=f"${animated_value:,.2f}",
                                text_color=PremiumTheme.COLORS['coin_gold']
                            )
                            self.after(50, lambda: animate_step(step + 1))
                        else:
                            self.bankroll_display.configure(
                                text=f"${current_balance:,.2f}",
                                text_color=PremiumTheme.COLORS['coin_gold']
                            )
                    
                    animate_step(1)
                else:
                    self.bankroll_display.configure(
                        text=f"${current_balance:,.2f}",
                        text_color=PremiumTheme.COLORS['coin_gold']
                    )
                
                # Add sparkle effect for big increases
                if hasattr(self, 'last_balance'):
                    if current_balance > self.last_balance:
                        self.show_sparkle_effect(self.bankroll_display)
                self.last_balance = current_balance
                
        except Exception as e:
            print(f"Error updating bankroll display: {e}")
    
    def update_metrics(self):
        """Update all metric cards."""
        try:
            # Get total profit
            self.db.cursor.execute('SELECT SUM(profit_loss) FROM bets')
            total_pl = self.db.cursor.fetchone()[0] or 0
            
            # Get win rate
            self.db.cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN result = 'win' THEN 1 ELSE 0 END) as wins
                FROM bets 
                WHERE result IS NOT NULL
            ''')
            win_data = self.db.cursor.fetchone()
            win_rate = (win_data[1] / win_data[0] * 100) if win_data[0] > 0 else 0
            
            # Get current streak
            self.db.cursor.execute('''
                SELECT result FROM bets 
                WHERE result IN ('win', 'loss')
                ORDER BY date DESC
                LIMIT 10
            ''')
            recent_results = self.db.cursor.fetchall()
            
            streak = 0
            if recent_results:
                current_result = recent_results[0][0]
                for result in recent_results:
                    if result[0] == current_result:
                        streak += 1
                    else:
                        break
            
            # Get ROI
            self.db.cursor.execute('SELECT SUM(stake) FROM bets WHERE result IS NOT NULL')
            total_stake = self.db.cursor.fetchone()[0] or 0
            roi = (total_pl / total_stake * 100) if total_stake > 0 else 0
            
            # Update metric cards
            metrics = [
                ("Total Profit", f"${total_pl:+,.2f}", total_pl),
                ("Win Rate", f"{win_rate:.1f}%", win_rate - 50),  # Change from 50% baseline
                ("Current Streak", f"{streak}", 0),
                ("ROI", f"{roi:+.1f}%", roi),
            ]
            
            for i, (title, value, change) in enumerate(metrics):
                # Find and update the card
                for widget in self.metric_cards[title].winfo_children():
                    if isinstance(widget, ctk.CTkLabel) and widget.cget("text") not in [title, "↗", "↘"]:
                        # Animate value change
                        old_text = widget.cget("text")
                        if old_text != value:
                            widget.configure(text=value)
                            
                            # Color code
                            if "Profit" in title or "ROI" in title:
                                color = PremiumTheme.COLORS['win'] if float(value.replace('$', '').replace('%', '').replace('+', '')) > 0 else PremiumTheme.COLORS['loss']
                                widget.configure(text_color=color)
                            elif "Win Rate" in title:
                                color = PremiumTheme.COLORS['win'] if float(value.replace('%', '')) > 50 else PremiumTheme.COLORS['loss']
                                widget.configure(text_color=color)
                            elif "Streak" in title:
                                color = PremiumTheme.COLORS['streak_fire'] if int(value) >= 3 else PremiumTheme.COLORS['text_light']
                                widget.configure(text_color=color)
            
        except Exception as e:
            print(f"Error updating metrics: {e}")
    
    def update_graph(self, period="30D"):
        """Update the profit/loss graph."""
        try:
            # Clear previous graph
            for widget in self.graph_canvas_frame.winfo_children():
                widget.destroy()
            
            # Get data for period
            if period == "7D":
                days = 7
            elif period == "30D":
                days = 30
            elif period == "90D":
                days = 90
            else:  # 1Y
                days = 365
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # Get daily profit/loss
            self.db.cursor.execute('''
                SELECT DATE(date), SUM(profit_loss)
                FROM bets
                WHERE date BETWEEN ? AND ?
                GROUP BY DATE(date)
                ORDER BY DATE(date)
            ''', (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")))
            
            data = self.db.cursor.fetchall()
            
            if not data:
                # Show empty state
                empty_label = ctk.CTkLabel(
                    self.graph_canvas_frame,
                    text="No data for selected period",
                    font=PremiumTheme.FONTS['body'],
                    text_color=PremiumTheme.COLORS['text_light']
                )
                empty_label.pack(expand=True)
                return
            
            # Prepare data for plotting
            dates = [row[0] for row in data]
            profits = [row[1] for row in data]
            
            # Calculate cumulative profit
            cumulative = []
            running_total = 0
            for profit in profits:
                running_total += profit
                cumulative.append(running_total)
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Set dark theme
            fig.patch.set_facecolor('#0D47A1')
            ax.set_facecolor('#1A237E')
            
            # Plot cumulative profit
            ax.plot(dates, cumulative, color=PremiumTheme.COLORS['graph_line'], 
                   linewidth=3, marker='o', markersize=4)
            
            # Fill area under curve
            ax.fill_between(dates, cumulative, alpha=0.3, color=PremiumTheme.COLORS['graph_line'])
            
            # Color bars for daily profit
            bars = ax.bar(dates, profits, alpha=0.7, width=0.8)
            for i, bar in enumerate(bars):
                bar.set_color(PremiumTheme.COLORS['graph_positive'] if profits[i] >= 0 
                            else PremiumTheme.COLORS['graph_negative'])
            
            # Styling
            ax.set_xlabel('Date', color='white', fontsize=12)
            ax.set_ylabel('Profit/Loss ($)', color='white', fontsize=12)
            ax.set_title(f'Profit/Loss Over Time ({period})', color='white', fontsize=14, pad=20)
            
            # Grid
            ax.grid(True, alpha=0.3, color='white')
            
            # Rotate x-axis labels
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right', color='white')
            plt.setp(ax.get_yticklabels(), color='white')
            
            # Adjust layout
            fig.tight_layout()
            
            # Embed in tkinter
            canvas = FigureCanvasTkAgg(fig, self.graph_canvas_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
        except Exception as e:
            print(f"Error updating graph: {e}")
    
    def update_footer_stats(self):
        """Update footer statistics."""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            
            # Today's P/L
            self.db.cursor.execute('''
                SELECT SUM(profit_loss) FROM bets
                WHERE DATE(date) = ?
            ''', (today,))
            today_pl = self.db.cursor.fetchone()[0] or 0
            
            # Today's bets count
            self.db.cursor.execute('''
                SELECT COUNT(*) FROM bets
                WHERE DATE(date) = ?
            ''', (today,))
            today_bets = self.db.cursor.fetchone()[0] or 0
            
            # Bankroll change (today vs yesterday)
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            self.db.cursor.execute('''
                SELECT SUM(profit_loss) FROM bets
                WHERE DATE(date) = ?
            ''', (yesterday,))
            yesterday_pl = self.db.cursor.fetchone()[0] or 0
            
            bankroll_change = ((today_pl - yesterday_pl) / abs(yesterday_pl) * 100) if yesterday_pl != 0 else 0
            
            # Update labels
            self.footer_labels["📅 Today's P/L"].configure(
                text=f"${today_pl:+,.2f}",
                text_color=PremiumTheme.COLORS['win'] if today_pl >= 0 else PremiumTheme.COLORS['loss']
            )
            
            self.footer_labels["🎯 Today's Bets"].configure(
                text=str(today_bets),
                text_color=PremiumTheme.COLORS['text_light']
            )
            
            self.footer_labels["💰 Bankroll Change"].configure(
                text=f"{bankroll_change:+.1f}%",
                text_color=PremiumTheme.COLORS['win'] if bankroll_change >= 0 else PremiumTheme.COLORS['loss']
            )
            
        except Exception as e:
            print(f"Error updating footer stats: {e}")
    
    def update_milestone(self):
        """Update milestone progress."""
        try:
            if self.bankroll_manager.is_bankroll_set():
                bankroll = self.bankroll_manager.get_bankroll_summary()
                current = bankroll.get_balance()
                
                # Define milestones
                milestones = [100, 250, 500, 1000, 2500, 5000, 10000]
                
                # Find next milestone
                next_milestone = None
                for milestone in milestones:
                    if current < milestone:
                        next_milestone = milestone
                        break
                
                if next_milestone:
                    progress = current / next_milestone
                    self.milestone_progress.set(progress)
                    self.milestone_text.configure(text=f"${current:,.0f}/${next_milestone:,.0f}")
                    
                    # Check if milestone reached
                    if progress >= 1 and not hasattr(self, f'milestone_{next_milestone}_celebrated'):
                        self.celebrate_milestone(next_milestone)
                        setattr(self, f'milestone_{next_milestone}_celebrated', True)
        
        except Exception as e:
            print(f"Error updating milestone: {e}")
    
    def check_streaks(self):
        """Check and display streak badges."""
        try:
            # Get current win streak
            self.db.cursor.execute('''
                SELECT result FROM bets 
                WHERE result IN ('win', 'loss')
                ORDER BY date DESC
            ''')
            results = self.db.cursor.fetchall()
            
            win_streak = 0
            if results and results[0][0] == 'win':
                for result in results:
                    if result[0] == 'win':
                        win_streak += 1
                    else:
                        break
            
            # Show badge if streak >= 3
            if win_streak >= 3:
                # Find existing badge frame
                for widget in self.winfo_children():
                    if isinstance(widget, ctk.CTkFrame) and hasattr(widget, '_is_streak_badge'):
                        widget.destroy()
                
                # Create new badge
                badge = StreakBadges.create_badge_widget(self, win_streak)
                if badge:
                    badge._is_streak_badge = True
                    badge.place(relx=0.95, rely=0.15, anchor="ne")
        
        except Exception as e:
            print(f"Error checking streaks: {e}")
    
    def quick_bet(self, bet_type):
        """Handle quick bet button click."""
        # Show bet entry form with pre-filled market
        from gui.bet_entry import BetEntryFrame
        parent = self.master.master  # Navigate to main window
        
        # Switch to bet entry tab
        if hasattr(parent, 'show_bet_entry'):
            parent.show_bet_entry()
            
            # Pre-fill the market field if possible
            if hasattr(parent.frames['bet_entry'], 'market_entry'):
                parent.frames['bet_entry'].market_entry.delete(0, 'end')
                parent.frames['bet_entry'].market_entry.insert(0, bet_type)
    
    def show_sparkle_effect(self, widget):
        """Show sparkle effect on widget."""
        # Create temporary sparkle overlay
        sparkle = PremiumTheme.create_shine_effect(50, 50)
        sparkle_label = ctk.CTkLabel(
            self,
            image=sparkle,
            text='',
            fg_color='transparent'
        )
        
        # Position near widget
        x = widget.winfo_x() + widget.winfo_width() - 25
        y = widget.winfo_y() + 25
        
        sparkle_label.place(x=x, y=y)
        
        # Remove after animation
        self.after(1000, sparkle_label.destroy)
    
    def celebrate_milestone(self, milestone):
        """Celebrate reaching a milestone."""
        # Play sound
        SoundEffects.play_coin_sound()
        
        # Show confetti
        canvas = ctk.CTkCanvas(
            self,
            bg=PremiumTheme.COLORS['primary_bg'],
            highlightthickness=0
        )
        canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        ConfettiAnimation.show_confetti(canvas)
        
        # Show celebration message
        message = ctk.CTkLabel(
            self,
            text=f"🎉 MILESTONE REACHED: ${milestone:,.0f}! 🎉",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['coin_gold']
        )
        message.place(relx=0.5, rely=0.5, anchor='center')
        
        # Remove after celebration
        self.after(3000, lambda: [canvas.destroy(), message.destroy()])
