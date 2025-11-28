"""
Build script to create a single executable using PyInstaller.
Run this script to build the network scanner tool as an .exe file.
"""

import PyInstaller.__main__
import os
import sys

# Get the current directory
current_dir = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(current_dir, 'static')

# Determine path separator for --add-data
# On Windows use semicolon, on Unix use colon
path_sep = ';' if sys.platform == 'win32' else ':'

# PyInstaller arguments
args = [
    'app.py',  # Main script
    '--name=NetworkScanner',  # Name of the executable
    '--onefile',  # Create a single file executable
    '--windowed',  # No console window (use --noconsole on Windows)
    '--add-data', f'static{path_sep}static',  # Include static files
    '--hidden-import=flask',  # Ensure Flask is included
    '--hidden-import=flask_cors',  # Ensure flask-cors is included
    '--hidden-import=ping3',  # Ensure ping3 is included
    '--hidden-import=speedtest',  # Ensure speedtest is included
    '--hidden-import=psutil',  # Ensure psutil is included
    '--hidden-import=network_scanner',  # Ensure network_scanner module is included
    '--hidden-import=network_info',  # Ensure network_info module is included
    '--collect-all=ping3',  # Collect all ping3 dependencies
    '--collect-all=speedtest',  # Collect all speedtest dependencies
    '--clean',  # Clean PyInstaller cache
]

# On Windows, use --noconsole instead of --windowed
if sys.platform == 'win32':
    args[2] = '--noconsole'

print("Building executable...")
print("This may take a few minutes...")

try:
    PyInstaller.__main__.run(args)
    print("\nBuild complete! Executable should be in the 'dist' folder.")
except Exception as e:
    print(f"\nBuild failed: {e}")
    print("\nMake sure you have installed all requirements:")
    print("pip install -r requirements.txt")

