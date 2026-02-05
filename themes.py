"""
PREMIUM THEME - Fixed version with apply_theme() method
"""

import customtkinter as ctk


class PremiumTheme:
    """Premium betting tracker theme."""
    
    # Color palette
    COLORS = {
        'primary_bg': '#0D47A1',      # Deep Blue
        'secondary_bg': '#00B050',    # Green
        'gradient_end': '#7CFC00',    # Neon Green
        'button_primary': '#1976D2',  # Bright Blue
        'button_hover': '#1E88E5',    # Lighter Blue
        'win': '#32CD32',             # Neon Green
        'loss': '#FF4C4C',            # Bright Red
        'void': '#FFD700',            # Gold/Yellow
        'coin_gold': '#FFD700',       # Gold
        'text_light': '#FFFFFF',      # White
        'text_dark': '#333333',       # Dark Gray
        'graph_positive': '#00C853',  # Green bars
        'graph_negative': '#D50000',  # Red bars
        'card_bg': '#1A237E',         # Darker blue
        'border': '#3949AB',          # Border color
        'bg_dark': '#0D47A1',         # Dark background
        'bg_medium': '#1A237E',       # Medium background
        'bg_light': '#3949AB',        # Light background
        'success': '#32CD32',         # Success
        'danger': '#FF4C4C',          # Danger
        'warning': '#FFD700',         # Warning
        'text_primary': '#FFFFFF',    # Primary text
        'text_secondary': '#CCCCCC',  # Secondary text
        'border_light': '#64B5F6',    # Light border
    }
    
    # Fonts
    FONTS = {
        'title': ('Segoe UI', 28, 'bold'),
        'heading': ('Segoe UI', 20, 'bold'),
        'subheading': ('Segoe UI', 16, 'bold'),
        'body': ('Segoe UI', 12),
        'body_bold': ('Segoe UI', 12, 'bold'),
        'small': ('Segoe UI', 10),
    }
    
    # Corner radius
    CORNER_RADIUS = {
        'small': 6,
        'medium': 12,
        'large': 20,
    }
    
    @classmethod
    def apply_theme(cls):
        """Apply the custom theme to CustomTkinter."""
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
    
    @classmethod
    def create_premium_button(cls, master, text, command, gradient=False):
        """Create a styled button."""
        return ctk.CTkButton(
            master,
            text=text,
            command=command,
            font=cls.FONTS['body_bold'],
            fg_color=cls.COLORS['button_primary'],
            hover_color=cls.COLORS['button_hover'],
            text_color=cls.COLORS['text_light'],
            corner_radius=cls.CORNER_RADIUS['medium'],
            height=40
        )
    
    @classmethod
    def create_card_frame(cls, master, **kwargs):
        """Create a card-style frame."""
        return ctk.CTkFrame(
            master,
            fg_color=cls.COLORS['card_bg'],
            border_color=cls.COLORS['border'],
            border_width=1,
            corner_radius=cls.CORNER_RADIUS['medium'],
            **kwargs
        )
