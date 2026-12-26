# JAARVIS 2.0 entry point.
# Run this file from the project root:
#     python main.py

import os
import sys

# Make sure imports work even if the program is started from another folder.
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from gui.main_window import run_application


if __name__ == "__main__":
    run_application()
