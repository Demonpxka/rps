#!/usr/bin/env python3
"""
Standalone RPS Game Launcher
Embeds and runs the pygame RPS game without requiring external Python installation.
"""
import subprocess
import sys
import os

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
game_script = os.path.join(script_dir, "rps_pygame.py")

# Run the game
if os.path.exists(game_script):
    subprocess.run([sys.executable, game_script])
else:
    print("Error: rps_pygame.py not found in the same directory!")
    sys.exit(1)
