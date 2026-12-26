# This module stores folder paths used by the rest of the project.
# Paths are built from the project root so the program does not depend
# on a hardcoded folder such as C:\Users\...

import os

# The project root is the folder that contains main.py.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DATABASE_DIR = os.path.join(PROJECT_ROOT, "database")
GUI_IMAGE_DIR = os.path.join(PROJECT_ROOT, "gui", "gui_images")

NOTES_FILE = os.path.join(DATA_DIR, "notes.csv")
ACTIVITY_LOG_FILE = os.path.join(DATA_DIR, "activity_log.csv")
DB_CONFIG_FILE = os.path.join(DATABASE_DIR, "db_config.txt")
DB_CONFIG_EXAMPLE_FILE = os.path.join(DATABASE_DIR, "db_config.example.txt")


def ensure_data_folder():
    """Create the data folder if it does not already exist."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
