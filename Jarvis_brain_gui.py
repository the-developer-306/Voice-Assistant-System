# Compatibility launcher.
# Older instructions started JAARVIS with JAARVIS_brain_gui.py.
# The current entry point is main.py, but this file still opens the same application.

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from gui.main_window import run_application


if __name__ == "__main__":
    run_application()
