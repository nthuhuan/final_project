"""Run the campus exploration prototype: python main.py."""
import os
from pathlib import Path
import sys

# Show native OS IME candidate window on Windows before SDL/pygame initializes.
os.environ.setdefault("SDL_IME_SHOW_UI", "1")

# Optional project-local dependency installation, useful on managed computers.
sys.path.insert(0, str(Path(__file__).parent / ".deps"))

from nthu_quest.game import main

if __name__ == "__main__":
    main()
