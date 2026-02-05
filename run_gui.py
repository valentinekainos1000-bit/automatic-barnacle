"""
DIAGNOSE GUI ISSUES
"""

import sys
import os

print("🔍 DIAGNOSING GUI SETUP")
print("="*50)

# Check current directory
print(f"Current directory: {os.getcwd()}")
print(f"Script location: {os.path.dirname(os.path.abspath(__file__))}")

# Check folder structure
folders = ['gui', 'data', 'models', 'utils', 'assets']
files = ['config.py', 'requirements.txt']

print("\n📁 Checking folder structure:")
for folder in folders:
    if os.path.exists(folder):
        print(f"✅ {folder}/")
    else:
        print(f"❌ {folder}/ - MISSING!")

print("\n📄 Checking essential files:")
for file in files:
    if os.path.exists(file):
        print(f"✅ {file}")
    else:
        print(f"❌ {file} - MISSING!")

# Check GUI files
print("\n🎨 Checking GUI files:")
gui_files = ['gui/main_window.py', 'gui/dashboard.py', 'gui/themes.py']
for file in gui_files:
    if os.path.exists(file):
        print(f"✅ {file}")
    else:
        print(f"❌ {file} - MISSING!")

# Test imports
print("\n🧪 Testing imports:")
try:
    import customtkinter as ctk
    print(f"✅ customtkinter {ctk.__version__}")
except ImportError as e:
    print(f"❌ customtkinter: {e}")

try:
    import matplotlib
    print(f"✅ matplotlib {matplotlib.__version__}")
except ImportError as e:
    print(f"❌ matplotlib: {e}")

try:
    from gui.themes import PremiumTheme
    print("✅ PremiumTheme")
except ImportError as e:
    print(f"❌ PremiumTheme: {e}")

try:
    from gui.main_window import MainWindow
    print("✅ MainWindow")
except ImportError as e:
    print(f"❌ MainWindow: {e}")

print("\n" + "="*50)
print("💡 RECOMMENDATIONS:")

# Check if customtkinter is installed
try:
    import customtkinter
    print("1. ✅ customtkinter is installed")
except:
    print("1. ❌ Install: pip install customtkinter")

# Check if PIL/Pillow is installed
try:
    from PIL import Image
    print("2. ✅ Pillow (PIL) is installed")
except:
    print("2. ❌ Install: pip install Pillow")

print("\n" + "="*50)
print("To fix everything, run:")
print("pip install customtkinter Pillow matplotlib numpy pandas")
print("\nThen run:")
print("python run_gui.py")
print("="*50)

input("\nPress Enter to run installation fix...")

# Run installation
print("\n📦 Installing missing packages...")
os.system("pip install customtkinter Pillow")
print("\n✅ Installation complete!")

input("\nPress Enter to try launching GUI...")

# Try to launch GUI
print("\n🚀 Attempting to launch GUI...")
try:
    from gui.main_window import MainWindow
    from gui.themes import PremiumTheme
    
    PremiumTheme.apply_theme()
    app = MainWindow()
    print("✅ GUI launched successfully!")
    app.mainloop()
except Exception as e:
    print(f"❌ Failed to launch GUI: {e}")
    import traceback
    traceback.print_exc()
    input("\nPress Enter to exit...")
