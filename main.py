"""Run the campus exploration prototype: python main.py."""
from pathlib import Path
import sys

# Optional project-local dependency installation, useful on managed computers.
sys.path.insert(0, str(Path(__file__).parent / ".deps"))

from nthu_quest.game import main

if __name__ == "__main__":
    main()
