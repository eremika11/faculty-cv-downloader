#!/usr/bin/env python3
"""
Setup script for Faculty CV Downloader
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing requirements: {e}")
        return False

def test_installation():
    """Test if the installation works"""
    print("Testing installation...")
    try:
        import requests
        import bs4
        import tkinter
        print("✓ All dependencies are available!")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        return False

def main():
    print("Faculty CV Downloader - Setup")
    print("=" * 40)
    
    # Check Python version
    if sys.version_info < (3, 6):
        print("✗ Python 3.6 or higher is required")
        sys.exit(1)
    
    print(f"✓ Python {sys.version.split()[0]} detected")
    
    # Install requirements
    if not install_requirements():
        print("Setup failed. Please install requirements manually:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    
    # Test installation
    if not test_installation():
        print("Setup failed. Please check the error messages above.")
        sys.exit(1)
    
    print("\n" + "=" * 40)
    print("Setup completed successfully!")
    print("\nTo run the program:")
    print("  python cv_downloader.py          # GUI mode")
    print("  python cv_downloader.py --cli    # Command line mode")
    print("  python example_usage.py          # See examples")

if __name__ == "__main__":
    main()

