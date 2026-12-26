# JAARVIS 2.0 — Project Documentation

JAARVIS is a Windows desktop voice assistant. The original HUD, speech recognition, text-to-speech, wikiHow method mode, Google search mode, Zoom launch and Telegram launch are preserved. Version 2.0 adds modular folders and five new features: complete contact management, personal notes, CSV activity logging, system information, and help.

## How the program starts

1. Run `python main.py` from the project root.
2. `gui/main_window.py` opens the PyQt5 HUD.
3. **TRIGGER JAARVIS** starts a background thread that calls `modules.commands.executer()`.
4. JAARVIS greets the user and enters the listen-and-act loop.

## Folder responsibilities

| Folder / file    | Role                                                                        |
| ---------------- | --------------------------------------------------------------------------- |
| `main.py`        | Application entry point                                                     |
| `gui/`           | HUD layout, main window and feature dialogs                                 |
| `modules/`       | Voice, commands, contacts, notes, activity log, system information and help |
| `database/`      | MySQL connection and setup script                                           |
| `data/`          | `notes.csv` and `activity_log.csv`                                          |
| `documentation/` | Project notes and viva guide                                                |

## Existing features retained

- Greeting by time of day
- Open Chrome / Google
- Open Zoom
- Open Telegram
- Method mode using wikiHow
- Search mode using Google
- Connect to the MySQL database
- Go to sleep / SHUT ENGINE

## New features

### Contact management

Uses the existing `datatank.contacts` table. Operations: add, display, search, update and delete. Queries use `%s` placeholders.

### Personal notes

Stored in `data/notes.csv` with note ID, title, content and creation date.

### Activity log

Stored in `data/activity_log.csv`. Important actions are recorded automatically.

### System information

Uses `platform`, `socket` and `sys`.

### Help

Shows the actual supported commands, grouped by category.

## Database note

The original contacts table used `NAME`, `SURNAME`, `MOBILE_NUMBER` and `bio`. `CONTACT_ID` was added as a primary key so update and delete can identify one row correctly.

MySQL login details are stored in `database/db_config.txt`, not in the Python source files.
