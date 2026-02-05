"""
Main application entry point for Betting Tracker Pro.
This is the ONE file you should run to start the app.
"""
import sys
import traceback
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Launch the application with proper error handling."""
    print("🚀 Starting Betting Tracker Pro...")
    
    try:
        # Import here to catch import errors
        import customtkinter as ctk
        
        # Setup GUI theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        # Now import and create the main window
        from gui.main_window import MainWindow
        
        print("✅ Initializing GUI...")
        app = MainWindow()
        print("✅ Application started successfully!")
        app.mainloop()
        
    except Exception as e:
        # This prints the error and waits for you to press Enter
        print(f"\n❌ CRITICAL ERROR: The application failed to start.")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Details: {e}")
        print("\n" + "="*60)
        print("FULL ERROR TRACE (for debugging):")
        traceback.print_exc()
        print("="*60)
        
        # This line is CRITICAL - it keeps the window open
        input("\n⚠️  Press the ENTER key to close this window...")
        sys.exit(1)

if __name__ == "__main__":
    main()
