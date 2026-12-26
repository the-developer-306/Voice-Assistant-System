# JAARVIS 2.0 — What Changed and How It Works Now

This file explains the project after the JAARVIS 2.0 update. It covers:

1. What the old project looked like
2. What was moved or rewritten
3. How the program now starts and runs
4. How each new feature is implemented
5. Which Python and SQL concepts each part uses

The original voice assistant behaviour is still present. The new work mainly reorganises the files and adds five features: contacts, notes, activity log, system information, and help.

---

## 1. Old project structure

Before the update, almost everything lived in three Python files in the project root:

| Old file               | Old responsibility                                                                                            |
| ---------------------- | ------------------------------------------------------------------------------------------------------------- |
| `JAARVIS_brain_gui.py` | Started the PyQt5 window and launched the voice loop on a background thread                                   |
| `JAARVISgui.py`        | Contained the HUD layout generated from Qt Designer                                                           |
| `main.py`              | Contained speech, greeting, command matching, app launching, wikiHow, Google search, and MySQL contact insert |

Images were stored in `gui_images/`.

The old database code could only **insert** a contact. Fetch, search, update, and delete were not implemented. Database username and password were written directly in `main.py`. Zoom and Telegram paths were hardcoded to one Windows user folder.

---

## 2. New project structure

The project is now split by responsibility.

```
JAARVIS/
├── main.py                      # Current entry point
├── JAARVIS_brain_gui.py          # Old launcher, still works
├── gui/
│   ├── main_window.py           # HUD controller and feature buttons
│   ├── gui_design.py            # Original HUD layout
│   ├── dialogs.py               # Contacts, notes, log, system, help windows
│   └── gui_images/              # Original HUD images
├── modules/
│   ├── voice.py                 # speak(), takeCommand(), wishme()
│   ├── commands.py              # Command matching and existing features
│   ├── contacts.py              # MySQL contact CRUD
│   ├── notes.py                 # CSV notes manager
│   ├── activity_log.py          # CSV activity log
│   ├── system_info.py           # Computer information
│   ├── help.py                  # Central command list
│   ├── paths.py                 # Project folder paths
│   └── app_bridge.py            # Lets voice commands open GUI windows
├── database/
│   ├── connection.py            # MySQL connection helpers
│   ├── setup.sql                # Database and table setup
│   ├── db_config.example.txt    # Sample login file
│   └── db_config.txt            # Local MySQL login details
├── data/
│   ├── notes.csv
│   └── activity_log.csv
└── documentation/
```

### File movement map

| Old location                              | New location                                       | Why it moved                                         |
| ----------------------------------------- | -------------------------------------------------- | ---------------------------------------------------- |
| `JAARVISgui.py`                           | `gui/gui_design.py`                                | GUI layout belongs with the other GUI files          |
| `gui_images/`                             | `gui/gui_images/`                                  | Images stay next to the GUI layout                   |
| Voice and command code from old `main.py` | `modules/voice.py` and `modules/commands.py`       | Speech and command handling are now separate         |
| Database code from old `main.py`          | `database/connection.py` and `modules/contacts.py` | Connection logic is separate from contact operations |
| Old `JAARVIS_brain_gui.py` window code    | `gui/main_window.py`                               | The HUD controller now lives in the `gui` folder     |
| Old `main.py`                             | Replaced by a short starter file                   | `main.py` now only starts the application            |

`JAARVIS_brain_gui.py` was kept so older instructions still work. Both `python main.py` and `python JAARVIS_brain_gui.py` open the same program.

---

## 3. How the program starts now

1. You run `python main.py` from the project root.
2. `main.py` adds the project folder to Python’s import path and calls `run_application()` from `gui/main_window.py`.
3. The HUD is drawn using `gui/gui_design.py`.
4. New buttons are added: **CONTACTS**, **NOTES**, **ACTIVITY LOG**, **SYSTEM INFO**, and **HELP**.
5. A **Features** menu is also added at the top of the window.
6. When you click **TRIGGER JAARVIS**, a background thread starts `modules.commands.executer()`.
7. JAARVIS speaks the startup lines, greets you, and then repeatedly listens for commands.

The original HUD design, GIFs, **TRIGGER JAARVIS**, and **SHUT ENGINE** are still used. The miscellaneous panel now shows short status messages such as the last command.

### How voice commands reach the GUI

Voice work runs on a background thread. GUI windows must be opened on the main thread. `modules/app_bridge.py` stores two GUI functions:

- one function asks the HUD to open a named window
- one function asks the HUD to update the status text

When you say a command such as “Add a contact”, `modules/commands.py` asks the bridge to open the contact window. The HUD then shows `ContactsDialog`.

---

## 4. Changes to existing features

These original features were kept, with a few implementation changes.

| Feature              | Where it lives now                              | What changed                                                               |
| -------------------- | ----------------------------------------------- | -------------------------------------------------------------------------- |
| Text-to-speech       | `modules/voice.py` → `speak()`                  | Same SAPI5 method, moved out of old `main.py`                              |
| Speech recognition   | `modules/voice.py` → `takeCommand()`            | Same Google recognition flow; failures still return `"none"`               |
| Greeting             | `modules/voice.py` → `wishme()`                 | Same morning / afternoon / evening logic                                   |
| Open Chrome / Google | `modules/commands.py` → `open_google_chrome()`  | Still opens Google in the default browser                                  |
| Open Zoom            | `modules/commands.py` → `open_zoom()`           | Path is built from the current user folder instead of `C:\Users\prath\...` |
| Open Telegram        | `modules/commands.py` → `open_telegram()`       | Same idea; still checks whether the file exists                            |
| Method mode          | `modules/commands.py` → `run_method_mode()`     | wikiHow lookup is unchanged                                                |
| Search mode          | `modules/commands.py` → `run_search_mode()`     | Google search is unchanged                                                 |
| Connect to database  | `modules/commands.py` → `connect_to_database()` | Now uses the new connection module and can continue into contact actions   |
| Go to sleep          | `modules/commands.py` → `process_command()`     | Still speaks the shutdown lines and exits                                  |

Command matching now uses `if` / `elif` / `else` in `process_command()`. Longer phrases such as `search my notes` are checked before shorter phrases such as `search mode`, so one command does not accidentally start another.

---

## 5. New feature 1: Complete contact management

### What it does

You can add, display, search, update, and delete contacts. The same operations are available from the GUI and from voice commands.

### Where it is implemented

| Part                | File                                                                                            |
| ------------------- | ----------------------------------------------------------------------------------------------- |
| Database connection | `database/connection.py`                                                                        |
| Table setup         | `database/setup.sql`                                                                            |
| Login details       | `database/db_config.txt`                                                                        |
| Contact operations  | `modules/contacts.py`                                                                           |
| Contact window      | `gui/dialogs.py` → `ContactsDialog`                                                             |
| Voice handling      | `modules/commands.py` → `handle_add_contact()`, `handle_show_contacts()`, and related functions |
| HUD buttons         | `gui/main_window.py` → **CONTACTS** and **DataBase**                                            |

### How it works

1. `load_db_config()` reads host, user, password, and database name from `database/db_config.txt` using `open()` and string splitting.
2. `get_connection()` opens MySQL. If MySQL is not running, it returns `None` and the program shows an error instead of crashing.
3. `ensure_contacts_table()` creates the `contacts` table if needed.
4. Contact functions then run SQL through `cursor.execute()`.

| Operation   | Main function         | SQL used                                                                    |
| ----------- | --------------------- | --------------------------------------------------------------------------- |
| Add         | `add_contact()`       | `INSERT INTO contacts ... VALUES (%s, %s, %s, %s)`                          |
| Display all | `get_all_contacts()`  | `SELECT ... FROM contacts`                                                  |
| Count       | `get_contact_count()` | `SELECT COUNT(*) FROM contacts`                                             |
| Search      | `search_contacts()`   | `SELECT ... WHERE NAME LIKE %s OR SURNAME LIKE %s OR MOBILE_NUMBER LIKE %s` |
| Update      | `update_contact()`    | `UPDATE contacts SET ... WHERE CONTACT_ID = %s`                             |
| Delete      | `delete_contact()`    | `DELETE FROM contacts WHERE CONTACT_ID = %s`                                |

Before insert or update, `validate_contact()` checks that the name, surname, and mobile number are present and that the mobile number contains 10 to 15 digits. Duplicate mobile numbers are rejected.

In the GUI:

- **Add Contact** saves the form values
- **Show All** reloads the table
- **Search** filters by name, surname, or mobile number
- Clicking a row selects that contact
- **Update Selected** changes the selected `CONTACT_ID`
- **Delete Selected** asks for confirmation first

Voice commands such as “Add a contact” open this same window, because typing a full contact is easier than speaking every field.

### Database change

The original table stored:

```sql
NAME, SURNAME, MOBILE_NUMBER, bio
```

JAARVIS 2.0 adds:

```sql
CONTACT_ID INT AUTO_INCREMENT PRIMARY KEY
```

This was needed because update and delete must identify exactly one row. Two people could otherwise share the same name.

### Concepts used

- Python–MySQL connectivity
- Parameterised queries with `%s`
- `cursor.execute()`, `fetchone()`, `fetchall()`, `commit()`
- `INSERT`, `SELECT`, `UPDATE`, `DELETE`
- `LIKE` and `COUNT(*)`
- Functions, dictionaries, validation, exception handling

---

## 6. New feature 2: Personal notes manager

### What it does

You can create a note, view all notes, search by title or keyword, and delete a note. Notes stay saved after the program is closed.

### Where it is implemented

| Part           | File                                                                                                                   |
| -------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Notes logic    | `modules/notes.py`                                                                                                     |
| Storage file   | `data/notes.csv`                                                                                                       |
| Notes window   | `gui/dialogs.py` → `NotesDialog`                                                                                       |
| Voice handling | `modules/commands.py` → `handle_create_note()`, `handle_show_notes()`, `handle_search_notes()`, `handle_delete_note()` |
| HUD button     | `gui/main_window.py` → **NOTES**                                                                                       |

### How it works

Each note stores four values:

- Note ID
- Title
- Content
- Date of creation

`create_notes_file_if_missing()` creates `data/notes.csv` with a header if the file does not exist.

| Operation      | Function           | File mode                                                             |
| -------------- | ------------------ | --------------------------------------------------------------------- |
| Read all notes | `read_all_notes()` | `r` with `csv.reader()`                                               |
| Create a note  | `create_note()`    | `a` with `csv.writer()`                                               |
| Search notes   | `search_notes()`   | Reads all rows, then checks title and content with `in` and `lower()` |
| Delete a note  | `delete_note()`    | Rewrites the file in `w` mode without the selected note               |

The next note ID is found by reading existing IDs and adding 1 to the highest value.

Voice commands such as “Create a note” open the notes window so the title and content can be typed.

### Concepts used

- CSV file handling
- `open()`, `csv.reader()`, `csv.writer()`
- File modes `r`, `w`, and `a`
- Lists, loops, dictionaries, string methods, exception handling

---

## 7. New feature 3: Activity log

### What it does

JAARVIS automatically records important actions in a CSV file. You do not have to start logging yourself.

### Where it is implemented

| Part              | File                                            |
| ----------------- | ----------------------------------------------- |
| Logging functions | `modules/activity_log.py`                       |
| Storage file      | `data/activity_log.csv`                         |
| Log window        | `gui/dialogs.py` → `ActivityLogDialog`          |
| Voice handling    | `modules/commands.py` → `handle_activity_log()` |
| HUD buttons       | **ACTIVITY LOG** and **Entry Log Time**         |

### How it works

Each row contains:

- Log ID
- Activity description
- Date
- Time
- Status (`Success` or `Failed`)

If `activity_log.csv` is missing, `create_log_file_if_missing()` creates it and writes the header.

`log_activity(activity, status)` then:

1. Finds the next log ID
2. Gets the current date and time
3. Opens the file in append mode (`a`)
4. Writes one row with `csv.writer()`

Examples of recorded activities:

- Application launched
- Voice command recognised
- Application opened
- Google search initiated
- Contact added / updated / deleted
- Note created / deleted
- System information requested

The log stores the action name, not passwords or full contact details.

The GUI can show the latest 10 records or the complete log. Saying “Show activity log” opens the same window.

### Concepts used

- CSV writing in append mode
- Automatic file creation
- Date and time formatting
- Lists, loops, exception handling

---

## 8. New feature 4: System information

### What it does

JAARVIS displays basic information about the computer:

- Host name
- Operating system name
- Operating system version
- Operating system release
- Machine architecture
- Python version

### Where it is implemented

| Part                 | File                                                  |
| -------------------- | ----------------------------------------------------- |
| Collection functions | `modules/system_info.py`                              |
| Display window       | `gui/dialogs.py` → `SystemInfoDialog`                 |
| Voice handling       | `modules/commands.py` → `handle_system_information()` |
| HUD buttons          | **SYSTEM INFO** and **Temperature**                   |

### How it works

`get_system_information()` uses only built-in modules:

- `socket.gethostname()`
- `platform.system()`
- `platform.version()`
- `platform.release()`
- `platform.machine()`
- `platform.python_version()`

The result is stored in a dictionary. `format_system_information()` converts that dictionary into readable text for the GUI. `get_short_system_summary()` returns a short sentence that JAARVIS can speak.

Saying “Show system information” opens the window and speaks the short summary.

### Concepts used

- Built-in modules `platform`, `socket`, and `sys`
- Dictionaries
- Functions with return values
- String concatenation

---

## 9. New feature 5: Help command

### What it does

When you say “Help”, “What can you do?”, or “Show available commands”, JAARVIS speaks a short introduction and shows the full command list in the GUI.

### Where it is implemented

| Part                       | File                                    |
| -------------------------- | --------------------------------------- |
| Command list and help text | `modules/help.py`                       |
| Help window                | `gui/dialogs.py` → `HelpDialog`         |
| Voice handling             | `modules/commands.py` → `handle_help()` |
| HUD buttons                | **HELP** and **JAARVIS**                |

### How it works

`COMMAND_CATEGORIES` is a list of dictionaries. Each dictionary has a category name and a list of command pairs.

The categories are:

1. General commands
2. Application launching
3. Web search and information
4. Contact management
5. Personal notes
6. Activity log
7. System information

`get_help_text()` loops through that list and builds the help screen. Because the GUI and the spoken help both use this one list, the displayed commands stay consistent with the commands actually implemented in `process_command()`.

### Concepts used

- Lists and dictionaries
- Nested loops
- String joining
- One central data structure used by more than one part of the program

---

## 10. GUI integration

The original HUD was kept. New controls were added around it.

| Control            | What it opens             |
| ------------------ | ------------------------- |
| **CONTACTS**       | Contact management window |
| **NOTES**          | Notes manager             |
| **ACTIVITY LOG**   | Activity log window       |
| **SYSTEM INFO**    | System information window |
| **HELP**           | Command list              |
| **DataBase**       | Contact management window |
| **JAARVIS**        | Help window               |
| **Entry Log Time** | Activity log window       |
| **Temperature**    | System information window |
| **Features** menu  | Same five new windows     |

`gui/dialogs.py` contains the new windows. They use ordinary PyQt5 widgets such as `QDialog`, `QLineEdit`, `QTableWidget`, and `QPushButton`.

The database status label now changes to **ONLINE** after a successful MySQL connection. The miscellaneous panel shows short messages such as the last recognised command.

If the screen is smaller than the original HUD size, `fit_window_to_screen()` resizes the window so the main controls remain reachable.

---

## 11. Voice command flow for new features

```
Microphone
    → modules.voice.takeCommand()
    → modules.commands.process_command()
    → matching if / elif branch
    → feature function
    → GUI window and/or spoken reply
    → modules.activity_log.log_activity()
```

Examples:

| Spoken command          | Function called               | Result                                                      |
| ----------------------- | ----------------------------- | ----------------------------------------------------------- |
| Add a contact           | `handle_add_contact()`        | Opens the contact form                                      |
| Show all contacts       | `handle_show_contacts()`      | Loads contacts and opens the contact window                 |
| Search contact          | `handle_search_contact()`     | Opens contact search                                        |
| Update contact          | `handle_update_contact()`     | Opens the contact window for editing                        |
| Delete contact          | `handle_delete_contact()`     | Opens the contact window for confirmed deletion             |
| Create a note           | `handle_create_note()`        | Opens the notes form                                        |
| Show my notes           | `handle_show_notes()`         | Displays saved notes                                        |
| Search my notes         | `handle_search_notes()`       | Opens note search                                           |
| Delete a note           | `handle_delete_note()`        | Opens the notes window for confirmed deletion               |
| Show activity log       | `handle_activity_log()`       | Opens the activity log                                      |
| Show system information | `handle_system_information()` | Shows computer details and speaks a short summary           |
| Help                    | `handle_help()`               | Speaks a short introduction and shows the full command list |

If speech is not recognised, `takeCommand()` still returns `"none"` and JAARVIS listens again.

---

## 12. Important helper files

### `modules/paths.py`

Builds file paths from the project root. This avoids hardcoded folders such as `C:\Users\prath\...`.

Important paths:

- `data/notes.csv`
- `data/activity_log.csv`
- `database/db_config.txt`

### `database/connection.py`

Handles MySQL login and connection. Credentials are read from a text file instead of being written in the Python source.

`use_pure=True` is used when connecting. This keeps the MySQL connection in pure Python, which is more stable when the connection is opened from the PyQt5 window.

### `modules/app_bridge.py`

Connects the voice thread to the GUI without putting window code inside the command module.

---

## 13. How to explain the update in a viva

A short way to describe the change:

> Earlier, JAARVIS was stored in three files and could only insert a contact. Now the project is modular. The GUI is in `gui/`, the features are in `modules/`, and MySQL connection code is in `database/`. Contacts use SQL CRUD operations, notes and the activity log use CSV files, system information uses built-in Python modules, and help uses one central command list. Voice commands and HUD buttons both call the same feature functions.

Useful files to open during explanation:

1. `main.py` — shows the new entry point
2. `modules/commands.py` — shows command matching
3. `modules/contacts.py` — shows SQL CRUD
4. `modules/notes.py` — shows CSV file handling
5. `modules/activity_log.py` — shows append-mode logging
6. `modules/help.py` — shows the central command list
7. `database/setup.sql` — shows the contacts table

---

## 14. Related documents

| File                                          | Purpose                                               |
| --------------------------------------------- | ----------------------------------------------------- |
| `README.md`                                   | Installation, MySQL setup, and how to run the program |
| `documentation/project_documentation.md`      | Short project overview                                |
| `documentation/viva_guide.md`                 | Function-by-function viva notes                       |
| `documentation/changes_and_implementation.md` | This file                                             |
