"""Run the campus exploration prototype: python main.py."""
import os
from pathlib import Path
import subprocess
import sys

# Show native OS IME candidate window on Windows before SDL/pygame initializes.
os.environ.setdefault("SDL_IME_SHOW_UI", "1")

# Optional project-local dependency installation, useful on managed computers.
sys.path.insert(0, str(Path(__file__).parent / ".deps"))

# svgelements looks for numpy again for every point of the maps. The game does without it,
# and saying so once cuts the loading time to about a third.
sys.modules.setdefault("numpy", None)

from nthu_quest import language


def restart(argv):
    """Begin a new game in a process of its own, which can ask for the language again."""
    subprocess.Popen([sys.executable, str(Path(__file__).resolve()), *argv])


def main(argv):
    if language.choose(argv):
        # Only now: importing the game already reads texts in the chosen language.
        from nthu_quest.game import main as play
        play(argv, restart)


if __name__ == "__main__":
    main(sys.argv[1:])
