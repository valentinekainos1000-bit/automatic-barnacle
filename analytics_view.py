"""
PREMIUM ANALYTICS VIEW - Stage 4
Advanced analytics with interactive charts and filters
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from decimal import Decimal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

from gui.themes import PremiumTheme, StreakBadges
from gui.charts import ChartFactory, ChartCanvas
from config import REPORT_PERIODS, MINIMUM_BETS_FOR_ROI


class AnalyticsViewFrame(ctk.CTkFrame):
    """Premium analytics dashboard with interactive charts."""
    
    def __init__(self, parent, db, analytics):
        super().__init__(parent)
        
        self.db = db
        self.analytics = analytics
        self.current_charts = []
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)  # Chart area
        
        # Create UI
        self.create_header()
        self.create_controls()
        self.create_main_area()
        self.create_footer()
        
        # Load initial data
        self.load_analytics()
    
    def create_header(self):
        """Create header with title and refresh button."""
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
            text="📈 ADVANCED ANALYTICS",
            font=PremiumTheme.FONTS['title'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.grid(row=0, column=0, padx=40, pady=20, sticky="w")
        
        # Export button
        export_btn = ctk.CTkButton(
            header,
            text="📤 Export Report",
            command=self.export_report,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['button_primary'],
            hover_color=PremiumTheme.COLORS['button_hover'],
            text_color=PremiumTheme.COLORS['text_light'],
            width=150,
            height=40
        )
        export_btn.grid(row=0, column=1, padx=40, pady=20, sticky="e")
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            header,
            text="🔄 Refresh",
            command=self.load_analytics,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['button_primary'],
            hover_color=PremiumTheme.COLORS['button_hover'],
            text_color=PremiumTheme.COLORS['text_light'],
            width=120,
            height=40
        )
        refresh_btn.grid(row=0, column=2, padx=40, pady=20, sticky="e")
    
    def create_controls(self):
        """Create filter and period controls."""
        controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        controls_frame.grid(row=1, column=0, sticky="ew", padx=40, pady=(0, 20))
        
        # Period selector
        period_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        period_frame.pack(side="left", fill="x", expand=True)
        
        period_label = ctk.CTkLabel(
            period_frame,
            text="📅 Period:",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        period_label.pack(side="left", padx=(0, 10))
        
        self.period_var = ctk.StringVar(value="Last 30 Days")
        period_menu = ctk.CTkOptionMenu(
            period_frame,
            values=["Last 7 Days", "Last 30 Days", "Last 90 Days", "This Month", "This Year", "All Time"],
            variable=self.period_var,
            command=self.on_period_change,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            width=150,
            height=35
        )
        period_menu.pack(side="left", padx=(0, 20))
        
        # Sport filter
        sport_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        sport_frame.pack(side="left", fill="x", expand=True)
        
        sport_label = ctk.CTkLabel(
            sport_frame,
            text="🎯 Sport:",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        sport_label.pack(side="left", padx=(0, 10))
        
        self.sport_var = ctk.StringVar(value="All Sports")
        self.sport_menu = ctk.CTkOptionMenu(
            sport_frame,
            values=["All Sports"],
            variable=self.sport_var,
            command=self.on_filter_change,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            width=150,
            height=35
        )
        self.sport_menu.pack(side="left", padx=(0, 20))
        
        # View type
        view_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        view_frame.pack(side="right")
        
        view_label = ctk.CTkLabel(
            view_frame,
            text="👁️ View:",
            font=PremiumTheme.FONTS['body'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        view_label.pack(side="left", padx=(0, 10))
        
        self.view_var = ctk.StringVar(value="Charts")
        view_menu = ctk.CTkOptionMenu(
            view_frame,
            values=["Charts", "Tables", "Summary"],
            variable=self.view_var,
            command=self.on_view_change,
            font=PremiumTheme.FONTS['body'],
            fg_color=PremiumTheme.COLORS['card_bg'],
            button_color=PremiumTheme.COLORS['button_primary'],
            button_hover_color=PremiumTheme.COLORS['button_hover'],
            width=120,
            height=35
        )
        view_menu.pack(side="left")
    
        def create_main_area(self):
        """Create main area with tabs for different analytics."""
        # Create notebook (tabs)
        self.notebook = ctk.CTkTabview(
            self,
            fg_color=PremiumTheme.COLORS['card_bg'],
            border_color=PremiumTheme.COLORS['border'],
            border_width=2,
            corner_radius=20
        )
        self.notebook.grid(row=2, column=0, sticky="nsew", padx=40, pady=(0, 20))
        self.grid_rowconfigure(2, weight=1)
        
        # Add tabs
        self.notebook.add("Overview")
        self.notebook.add("Performance")
        self.notebook.add("Risk Analysis")
        self.notebook.add("Trends")
        self.notebook.add("Psychology")
        
        # Store tab names for reference
        self.tab_names = ["Overview", "Performance", "Risk Analysis", "Trends", "Psychology"]
        
        # Configure all tabs to expand
        for tab_name in self.tab_names:
            self.notebook.tab(tab_name).grid_columnconfigure(0, weight=1)
            self.notebook.tab(tab_name).grid_rowconfigure(0, weight=1)
        
        # Placeholder content (will be filled by load_analytics)
        for tab_name in self.tab_names:
            placeholder = ctk.CTkLabel(
                self.notebook.tab(tab_name),
                text="Loading analytics...",
                font=PremiumTheme.FONTS['body'],
                text_color=PremiumTheme.COLORS['text_light']
            )
            placeholder.pack(expand=True)
    
    def create_footer(self):
        """Create footer with quick stats."""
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
        
        # Quick stats
        self.quick_stats = {}
        stats = [
            ("📊 Total Bets", "0", 0),
            ("📈 Win Rate", "0%", 1),
            ("📉 Avg ROI", "0%", 2),
            ("💰 Total P/L", "$0.00", 3),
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
            
            self.quick_stats[text] = value_label
    
    def load_analytics(self):
        """Load and display analytics data."""
        try:
            # Get total bet count
            total_bets = self.db.get_bet_count()
            
            if total_bets < MINIMUM_BETS_FOR_ROI:
                self.show_insufficient_data()
                return
            
            # Generate advanced report
            report = self.analytics.generate_advanced_report()
            
            if not report:
                self.show_insufficient_data()
                return
            
            # Update quick stats
            self.update_quick_stats(report)
            
            # Update each tab
            self.update_overview_tab(report)
            self.update_performance_tab(report)
            self.update_risk_tab(report)
            self.update_trends_tab(report)
            self.update_psychology_tab(report)
            
        except Exception as e:
            print(f"❌ Error loading analytics: {e}")
            self.show_error(str(e))
    
        def show_insufficient_data(self):
        """Show message when insufficient data is available."""
        message = "📊 Need more data!\n\nPlace at least 10 bets to see detailed analytics."
        
        for tab_name in self.tab_names:  # Changed from self.notebook._tab_names
            # Clear tab
            for widget in self.notebook.tab(tab_name).winfo_children():
                widget.destroy()
            
            # Add message
            label = ctk.CTkLabel(
                self.notebook.tab(tab_name),
                text=message,
                font=PremiumTheme.FONTS['heading'],
                text_color=PremiumTheme.COLORS['text_light'],
                justify="center"
            )
            label.pack(expand=True)
    
        def show_error(self, error_msg):
        """Show error message."""
        for tab_name in self.tab_names:  # Changed from self.notebook._tab_names
            # Clear tab
            for widget in self.notebook.tab(tab_name).winfo_children():
                widget.destroy()
            
            # Add error message
            label = ctk.CTkLabel(
                self.notebook.tab(tab_name),
                text=f"❌ Error loading analytics:\n\n{error_msg}",
                font=PremiumTheme.FONTS['body'],
                text_color=PremiumTheme.COLORS['loss'],
                justify="center"
            )
            label.pack(expand=True)
    
    def update_quick_stats(self, report):
        """Update footer quick stats."""
        try:
            # Total bets
            total_bets = report.get('yearly_summary', {}).get('total_bets', 0)
            self.quick_stats["📊 Total Bets"].configure(text=str(total_bets))
            
            # Win rate
            win_rate = report.get('yearly_summary', {}).get('win_rate_percent', 0)
            win_rate_color = PremiumTheme.COLORS['win'] if win_rate > 50 else PremiumTheme.COLORS['loss']
            self.quick_stats["📈 Win Rate"].configure(
                text=f"{float(win_rate):.1f}%",
                text_color=win_rate_color
            )
            
            # Avg ROI
            roi = report.get('yearly_summary', {}).get('roi_percent', 0)
            roi_color = PremiumTheme.COLORS['win'] if roi > 0 else PremiumTheme.COLORS['loss']
            self.quick_stats["📉 Avg ROI"].configure(
                text=f"{float(roi):+.1f}%",
                text_color=roi_color
            )
            
            # Total P/L
            total_pl = report.get('yearly_summary', {}).get('total_profit_loss', 0)
            pl_color = PremiumTheme.COLORS['win'] if total_pl >= 0 else PremiumTheme.COLORS['loss']
            self.quick_stats["💰 Total P/L"].configure(
                text=f"${float(total_pl):+,.2f}",
                text_color=pl_color
            )
            
        except Exception as e:
            print(f"Error updating quick stats: {e}")
    
    def update_overview_tab(self, report):
        """Update overview tab with key metrics."""
        tab = self.notebook.tab("Overview")
        
        # Clear tab
        for widget in tab.winfo_children():
            widget.destroy()
        
        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            scroll_frame,
            text="📊 PERFORMANCE OVERVIEW",
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.pack(pady=(0, 20))
        
        # Key metrics in grid
        metrics_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        metrics_frame.pack(fill="x", pady=(0, 20))
        
        # Configure 3 columns
        for i in range(3):
            metrics_frame.grid_columnconfigure(i, weight=1)
        
        # Define metrics
        yearly = report.get('yearly_summary', {})
        risk = report.get('risk_exposure', {})
        drawdown = report.get('drawdown_analysis', {})
        
        metrics = [
            ("Total Bets", f"{yearly.get('total_bets', 0)}", 0),
            ("Winning Bets", f"{yearly.get('winning_bets', 0)}", 0),
            ("Losing Bets", f"{yearly.get('losing_bets', 0)}", 0),
            ("Win Rate", f"{float(yearly.get('win_rate_percent', 0)):.1f}%", 1),
            ("Avg Odds", f"{float(yearly.get('avg_odds', 0)):.2f}", 1),
            ("Avg Stake", f"${float(risk.get('avg_stake', 0)):.2f}", 1),
            ("Total Profit/Loss", f"${float(yearly.get('total_profit_loss', 0)):+,.2f}", 2),
            ("ROI", f"{float(yearly.get('roi_percent', 0)):+.1f}%", 2),
            ("Max Drawdown", f"${float(drawdown.get('max_drawdown', 0)):.2f}", 2),
        ]
        
        # Create metric cards
        row = 0
        col = 0
        for label, value, target_col in metrics:
            if col != target_col:
                row = 0
                col = target_col
            
            card = self.create_metric_card(metrics_frame, label, value, row, col)
            row += 1
        
        # Add monthly performance chart
        monthly_data = report.get('monthly_summaries', [])
        if monthly_data:
            # Extract data for chart
            months = []
            profits = []
            
            for month_data in monthly_data[-12:]:  # Last 12 months
                month_name = f"{month_data['month']}/{str(month_data['year'])[-2:]}"
                months.append(month_name)
                profits.append(float(month_data['total_profit_loss']))
            
            # Create chart
            fig = ChartFactory.create_profit_loss_chart(months, profits, "Monthly Performance")
            chart_canvas = ChartCanvas(scroll_frame, fig, width=800, height=400)
            chart_canvas.pack(fill="x", pady=20)
            self.current_charts.append(fig)
    
    def create_metric_card(self, parent, label, value, row, col):
        """Create a metric card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            corner_radius=10,
            border_width=1,
            border_color=PremiumTheme.COLORS['border']
        )
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        # Label
        label_widget = ctk.CTkLabel(
            card,
            text=label,
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        label_widget.pack(pady=(10, 5))
        
        # Value
        value_widget = ctk.CTkLabel(
            card,
            text=value,
            font=PremiumTheme.FONTS['body_bold'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        value_widget.pack(pady=(0, 10))
        
        return card
    
    def update_performance_tab(self, report):
        """Update performance tab with charts."""
        tab = self.notebook.tab("Performance")
        
        # Clear tab
        for widget in tab.winfo_children():
            widget.destroy()
        
        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            scroll_frame,
            text="🎯 PERFORMANCE ANALYTICS",
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.pack(pady=(0, 20))
        
        # Performance by sport chart
        sport_data = report.get('performance_by_sport', [])
        if sport_data:
            fig1 = ChartFactory.create_performance_by_sport_chart(sport_data)
            if fig1:
                chart1 = ChartCanvas(scroll_frame, fig1, width=800, height=400)
                chart1.pack(fill="x", pady=(0, 20))
                self.current_charts.append(fig1)
        
        # Odds range analysis chart
        odds_data = report.get('odds_range_analysis', [])
        if odds_data:
            fig2 = ChartFactory.create_odds_analysis_chart(odds_data)
            if fig2:
                chart2 = ChartCanvas(scroll_frame, fig2, width=800, height=400)
                chart2.pack(fill="x", pady=(0, 20))
                self.current_charts.append(fig2)
        
        # Single vs combo analysis
        combo_data = report.get('single_vs_combo', [])
        if combo_data:
            # Create pie chart for bet type distribution
            labels = [item['bet_type'].upper() for item in combo_data]
            sizes = [item['total_bets'] for item in combo_data]
            
            fig3 = ChartFactory.create_pie_chart(labels, sizes, "Bet Type Distribution")
            if fig3:
                chart3 = ChartCanvas(scroll_frame, fig3, width=600, height=400)
                chart3.pack(fill="x", pady=(0, 20))
                self.current_charts.append(fig3)
    
    def update_risk_tab(self, report):
        """Update risk analysis tab."""
        tab = self.notebook.tab("Risk Analysis")
        
        # Clear tab
        for widget in tab.winfo_children():
            widget.destroy()
        
        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            scroll_frame,
            text="⚠️ RISK ANALYSIS",
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.pack(pady=(0, 20))
        
        # Risk metrics
        risk_data = report.get('risk_exposure', {})
        drawdown_data = report.get('drawdown_analysis', {})
        
        if risk_data and drawdown_data:
            # Create metrics grid
            metrics_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            metrics_frame.pack(fill="x", pady=(0, 20))
            
            # Configure 2 columns
            for i in range(2):
                metrics_frame.grid_columnconfigure(i, weight=1)
            
            # Risk metrics
            risk_metrics = [
                ("Average Stake", f"${float(risk_data.get('avg_stake', 0)):.2f}", 0),
                ("Maximum Stake", f"${float(risk_data.get('max_stake', 0)):.2f}", 0),
                ("Total Exposure", f"${float(risk_data.get('total_exposure', 0)):.2f}", 0),
                ("Avg Risk per Bet", f"${float(risk_data.get('avg_risk_per_bet', 0)):.2f}", 0),
                ("Average Odds", f"{float(risk_data.get('avg_odds', 0)):.2f}", 1),
                ("Maximum Drawdown", f"${float(drawdown_data.get('max_drawdown', 0)):.2f}", 1),
                ("Current Drawdown", f"${float(drawdown_data.get('current_drawdown', 0)):.2f}", 1),
                ("Recovery Needed", f"${float(drawdown_data.get('recovery_needed', 0)):.2f}", 1),
            ]
            
            # Create cards
            row = 0
            for label, value, col in risk_metrics:
                card = self.create_risk_card(metrics_frame, label, value, row, col)
                row += 1 if col == 0 else 0
            
            # Drawdown periods
            if drawdown_data.get('drawdown_periods'):
                periods_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
                periods_frame.pack(fill="x", pady=(0, 20))
                
                periods_title = ctk.CTkLabel(
                    periods_frame,
                    text="📉 Drawdown Periods:",
                    font=PremiumTheme.FONTS['subheading'],
                    text_color=PremiumTheme.COLORS['text_light']
                )
                periods_title.pack(anchor="w", pady=(0, 10))
                
                for i, period in enumerate(drawdown_data['drawdown_periods'][:5]):  # Show last 5
                    period_text = f"{i+1}. {period['start']} to {period['end']}: ${period['max_drawdown']:.2f}"
                    period_label = ctk.CTkLabel(
                        periods_frame,
                        text=period_text,
                        font=PremiumTheme.FONTS['body'],
                        text_color=PremiumTheme.COLORS['loss']
                    )
                    period_label.pack(anchor="w", pady=2)
    
    def create_risk_card(self, parent, label, value, row, col):
        """Create a risk metric card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            corner_radius=10,
            border_width=1,
            border_color=PremiumTheme.COLORS['border']
        )
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        # Label
        label_widget = ctk.CTkLabel(
            card,
            text=label,
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        label_widget.pack(pady=(10, 5))
        
        # Value (color code based on risk)
        value_color = PremiumTheme.COLORS['text_light']
        if "Drawdown" in label or "Risk" in label:
            value_color = PremiumTheme.COLORS['loss']
        elif "Average" in label and "Odds" not in label:
            value_color = PremiumTheme.COLORS['void']
        
        value_widget = ctk.CTkLabel(
            card,
            text=value,
            font=PremiumTheme.FONTS['body_bold'],
            text_color=value_color
        )
        value_widget.pack(pady=(0, 10))
        
        return card
    
    def update_trends_tab(self, report):
        """Update trends analysis tab."""
        tab = self.notebook.tab("Trends")
        
        # Clear tab
        for widget in tab.winfo_children():
            widget.destroy()
        
        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            scroll_frame,
            text="📈 TREND ANALYSIS",
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.pack(pady=(0, 20))
        
        # Get daily activity for last 60 days
        daily_activity = self.analytics.get_daily_activity(days=60)
        
        if daily_activity:
            # Extract data for charts
            dates = []
            daily_pl = []
            
            for date_str, bets_count, pl, is_no_bet, reason in daily_activity:
                dates.append(date_str[5:])  # MM-DD format
                daily_pl.append(float(pl))
            
            # Create profit/loss trend chart
            fig1 = ChartFactory.create_profit_loss_chart(dates, daily_pl, "Daily P/L Trend (60 Days)")
            if fig1:
                chart1 = ChartCanvas(scroll_frame, fig1, width=800, height=400)
                chart1.pack(fill="x", pady=(0, 20))
                self.current_charts.append(fig1)
            
            # Create activity heatmap
            fig2 = ChartFactory.create_heatmap_days(daily_activity)
            if fig2:
                chart2 = ChartCanvas(scroll_frame, fig2, width=800, height=200)
                chart2.pack(fill="x", pady=(0, 20))
                self.current_charts.append(fig2)
    
    def update_psychology_tab(self, report):
        """Update psychology and discipline tab."""
        tab = self.notebook.tab("Psychology")
        
        # Clear tab
        for widget in tab.winfo_children():
            widget.destroy()
        
        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            scroll_frame,
            text="🧠 PSYCHOLOGY & DISCIPLINE",
            font=PremiumTheme.FONTS['heading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        title.pack(pady=(0, 20))
        
        # Psychology metrics
        psychology_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        psychology_frame.pack(fill="x", pady=(0, 20))
        
        # Calculate streak
        self.db.cursor.execute('''
            SELECT result FROM bets 
            WHERE result IN ('win', 'loss')
            ORDER BY date DESC
            LIMIT 10
        ''')
        recent_results = self.db.cursor.fetchall()
        
        current_streak = 0
        streak_type = None
        
        if recent_results:
            current_result = recent_results[0][0]
            for result in recent_results:
                if result[0] == current_result:
                    current_streak += 1
                else:
                    break
            streak_type = current_result
        
        # Calculate discipline score (no-bet days / total days)
        daily_activity = self.analytics.get_daily_activity(days=30)
        no_bet_days = sum(1 for day in daily_activity if bool(day[3]))
        total_days = len(daily_activity)
        discipline_score = (no_bet_days / total_days * 100) if total_days > 0 else 0
        
        # Psychology metrics
        metrics = [
            ("Current Streak", f"{current_streak} {streak_type.upper() if streak_type else ''}", 0),
            ("Discipline Score", f"{discipline_score:.0f}%", 0),
            ("No-Bet Days (30d)", str(no_bet_days), 1),
            ("Betting Days (30d)", str(total_days - no_bet_days), 1),
        ]
        
        # Configure 2 columns
        for i in range(2):
            psychology_frame.grid_columnconfigure(i, weight=1)
        
        # Create cards
        row = 0
        for label, value, col in metrics:
            card = self.create_psychology_card(psychology_frame, label, value, row, col)
            row += 1 if col == 0 else 0
        
        # Add streak badge if applicable
        if current_streak >= 3 and streak_type == 'win':
            badge = StreakBadges.create_badge_widget(scroll_frame, current_streak)
            if badge:
                badge.pack(pady=20)
        
        # Tips and recommendations
        tips_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        tips_frame.pack(fill="x", pady=(20, 0))
        
        tips_title = ctk.CTkLabel(
            tips_frame,
            text="💡 RECOMMENDATIONS:",
            font=PremiumTheme.FONTS['subheading'],
            text_color=PremiumTheme.COLORS['text_light']
        )
        tips_title.pack(anchor="w", pady=(0, 10))
        
        # Generate tips based on performance
        tips = self.generate_psychology_tips(report)
        for i, tip in enumerate(tips):
            tip_label = ctk.CTkLabel(
                tips_frame,
                text=f"• {tip}",
                font=PremiumTheme.FONTS['body'],
                text_color=PremiumTheme.COLORS['text_light'],
                justify="left"
            )
            tip_label.pack(anchor="w", pady=2)
    
    def create_psychology_card(self, parent, label, value, row, col):
        """Create a psychology metric card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=PremiumTheme.COLORS['primary_bg'],
            corner_radius=10,
            border_width=1,
            border_color=PremiumTheme.COLORS['border']
        )
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        # Label
        label_widget = ctk.CTkLabel(
            card,
            text=label,
            font=PremiumTheme.FONTS['small'],
            text_color=PremiumTheme.COLORS['text_secondary']
        )
        label_widget.pack(pady=(10, 5))
        
        # Value with special coloring
        value_color = PremiumTheme.COLORS['text_light']
        if "Streak" in label and "win" in value.lower():
            value_color = PremiumTheme.COLORS['win']
        elif "Streak" in label and "loss" in value.lower():
            value_color = PremiumTheme.COLORS['loss']
        elif "Score" in label:
            score = float(value.replace('%', ''))
            if score >= 70:
                value_color = PremiumTheme.COLORS['win']
            elif score >= 40:
                value_color = PremiumTheme.COLORS['void']
            else:
                value_color = PremiumTheme.COLORS['loss']
        
        value_widget = ctk.CTkLabel(
            card,
            text=value,
            font=PremiumTheme.FONTS['body_bold'],
            text_color=value_color
        )
        value_widget.pack(pady=(0, 10))
        
        return card
    
    def generate_psychology_tips(self, report):
        """Generate psychology tips based on performance."""
        tips = []
        
        # Check ROI
        roi = report.get('yearly_summary', {}).get('roi_percent', 0)
        if roi < 0:
            tips.append("Review your betting strategy - negative ROI detected")
        elif roi > 10:
            tips.append("Excellent ROI! Consider increasing unit size slightly")
        
        # Check win rate
        win_rate = report.get('yearly_summary', {}).get('win_rate_percent', 0)
        if win_rate < 40:
            tips.append("Low win rate - focus on higher probability bets")
        elif win_rate > 60:
            tips.append("High win rate! Consider betting more selectively")
        
        # Check drawdown
        max_drawdown = report.get('drawdown_analysis', {}).get('max_drawdown', 0)
        if max_drawdown > 100:
            tips.append("Large drawdown detected - implement stricter stop-loss rules")
        
        # Check bet frequency
        total_bets = report.get('yearly_summary', {}).get('total_bets', 0)
        if total_bets > 365:
            tips.append("High betting frequency - consider quality over quantity")
        
        # General tips
        tips.append("Always stick to your unit sizing strategy")
        tips.append("Take regular breaks to avoid tilt")
        tips.append("Review losing bets to identify patterns")
        tips.append("Celebrate milestones but don't get overconfident")
        
        return tips[:5]  # Return top 5 tips
    
    def on_period_change(self, choice):
        """Handle period selection change."""
        self.load_analytics()
    
    def on_filter_change(self, choice):
        """Handle filter change."""
        self.load_analytics()
    
    def on_view_change(self, choice):
        """Handle view type change."""
        # For now, just reload
        self.load_analytics()
    
    def export_report(self):
        """Export analytics report to PDF/CSV."""
        # Placeholder - would implement actual export
        from tkinter import messagebox
        messagebox.showinfo(
            "Export",
            "Export functionality will be added in Stage 5 (Reports & Export)"
        )
