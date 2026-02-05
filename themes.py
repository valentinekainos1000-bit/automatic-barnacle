"""
PREMIUM THEME - Fixed version with all required classes
"""

import customtkinter as ctk


class PremiumTheme:
    """Premium betting tracker theme."""
    
    # Color palette
    COLORS = {
        'primary': '#1976D2',          # Bright Blue for active buttons
        'primary_bg': '#0D47A1',       # Deep Blue
        'secondary_bg': '#00B050',     # Green
        'gradient_end': '#7CFC00',     # Neon Green
        'button_primary': '#1976D2',   # Bright Blue
        'button_hover': '#1E88E5',     # Lighter Blue
        'win': '#32CD32',              # Neon Green
        'loss': '#FF4C4C',             # Bright Red
        'void': '#FFD700',             # Gold/Yellow
        'coin_gold': '#FFD700',        # Gold
        'text_light': '#FFFFFF',       # White
        'text_dark': '#333333',        # Dark Gray
        'graph_positive': '#00C853',   # Green bars
        'graph_negative': '#D50000',   # Red bars
        'graph_line': '#64B5F6',       # ADD THIS LINE - Blue graph line
        'card_bg': '#1A237E',          # Darker blue
        'border': '#3949AB',           # Border color
        'bg_dark': '#0D47A1',          # Dark background
        'bg_medium': '#1A237E',        # Medium background
        'bg_light': '#3949AB',         # Light background
        'success': '#32CD32',          # Success
        'danger': '#FF4C4C',           # Danger
        'warning': '#FFD700',          # Warning
        'text_primary': '#FFFFFF',     # Primary text
        'text_secondary': '#CCCCCC',   # Secondary text
        'text_muted': '#888888',       # Muted text for version label
        'border_light': '#64B5F6',     # Light border
    }
    
    # Fonts
    FONTS = {
        'title': ('Segoe UI', 28, 'bold'),
        'heading': ('Segoe UI', 20, 'bold'),
        'subheading': ('Segoe UI', 16, 'bold'),
        'body': ('Segoe UI', 12),
        'body_bold': ('Segoe UI', 12, 'bold'),
        'small': ('Segoe UI', 10),
        'small_bold': ('Segoe UI', 10, 'bold'),  # ADD THIS LINE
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
        pass
    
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
    
    @classmethod
    def create_gradient(cls, color1, color2, width=200, height=50, direction='horizontal'):
        """Create a gradient image (placeholder)."""
        # This is a dummy gradient for now - just returns a solid color
        import customtkinter as ctk
        from PIL import Image, ImageDraw
        import numpy as np
        
        # Create a simple gradient image
        image = Image.new("RGB", (width, height), color1)
        return ctk.CTkImage(light_image=image, dark_image=image, size=(width, height))
    
    @classmethod
    def create_metric_card(cls, parent, title, value, change=None):
        """Create a metric card for dashboard."""
        card = ctk.CTkFrame(
            parent,
            fg_color=cls.COLORS['card_bg'],
            border_color=cls.COLORS['border'],
            border_width=1,
            corner_radius=cls.CORNER_RADIUS['medium']
        )
        
        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=cls.FONTS['small'],
            text_color=cls.COLORS['text_secondary']
        )
        title_label.pack(pady=(10, 5))
        
        # Value
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=cls.FONTS['heading'],
            text_color=cls.COLORS['text_primary']
        )
        value_label.pack(pady=(0, 10))
        
        return card
    
    @classmethod
    def create_quick_bet_button(cls, parent, text, odds, command):
        """Create a quick bet button."""
        return ctk.CTkButton(
            parent,
            text=f"{text}\n@{odds}",
            command=command,
            font=cls.FONTS['body'],
            fg_color=cls.COLORS['button_primary'],
            hover_color=cls.COLORS['button_hover'],
            text_color=cls.COLORS['text_light'],
            height=60,
            corner_radius=10
        )
    
    @classmethod
    def create_shine_effect(cls, width, height):
        """Create a shine effect image (placeholder)."""
        from PIL import Image
        import customtkinter as ctk
        
        image = Image.new("RGB", (width, height), cls.COLORS['coin_gold'])
        return ctk.CTkImage(light_image=image, dark_image=image, size=(width, height))


# Dummy classes that other files expect
class StreakBadges:
    @staticmethod
    def create_badge_widget(parent, streak_count):
        """Create a streak badge widget (placeholder)."""
        import customtkinter as ctk
        badge = ctk.CTkFrame(
            parent,
            fg_color="#FF9900",
            corner_radius=15,
            height=40
        )
        label = ctk.CTkLabel(
            badge,
            text=f"🔥 {streak_count} WIN STREAK!",
            font=('Segoe UI', 14, 'bold'),
            text_color="#FFFFFF"
        )
        label.pack(padx=15, pady=5)
        return badge


class ConfettiAnimation:
    @staticmethod
    def show_confetti(canvas):
        """Show confetti animation (placeholder - just prints)."""
        print("[DEBUG] Confetti animation would play here")
        # Create a simple text on canvas
        canvas.create_text(100, 50, text="🎉", font=("Arial", 24), fill="#FFD700")


class SoundEffects:
    @staticmethod
    def play_coin_sound():
        """Play coin sound (placeholder - just prints)."""
        print("[DEBUG] Coin sound would play here")
    
    @staticmethod
    def play_win_sound():
        """Play win sound (placeholder - just prints)."""
        print("[DEBUG] Win sound would play here")
    
    @staticmethod
    def play_loss_sound():
        """Play loss sound (placeholder - just prints)."""
        print("[DEBUG] Loss sound would play here")
