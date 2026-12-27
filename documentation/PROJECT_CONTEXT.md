# JAARVIS 2.0 — Project Context Document

**Document purpose:** Primary technical reference for preparing a CBSE Class 12 Computer Science project report.  
**Inspection date:** 27 December 2026  
**Inspection method:** Source files, configuration files, CSV data files, existing documentation, and recorded runtime output were read directly. Live MySQL table contents could **not** be queried because the MySQL server was not running at inspection time.

**Naming note:** The running application titles itself **JAARVIS**. Some older files and comments still use **JARVIS**. This document uses **JAARVIS** for the current product name.

---

## 1. Project Overview

### 1.1 Project title / name

**JAARVIS 2.0** — a Windows desktop voice assistant with a graphical HUD, MySQL contact management, CSV notes, and an activity log.

Suggested formal report title: see [Section 12](#12-report-preparation-reference).

### 1.2 Problem statement

A user who wants to perform everyday computer tasks — opening applications, searching the web, looking up how-to steps, storing contacts, and keeping short notes — normally has to switch between several programs and type every detail. There is no single, simple desktop assistant in this project that:

- accepts spoken commands,
- speaks replies,
- stores personal contacts in a database,
- stores notes in a file,
- and records what the assistant has done.

JAARVIS 2.0 addresses this by combining speech input/output, a PyQt5 interface, MySQL, and CSV file storage in one Windows application.

### 1.3 Motivation

The project is a practical Computer Science application that demonstrates:

- Python functions and modules,
- file handling,
- exception handling,
- and Python–MySQL connectivity,

while remaining usable as a desktop assistant. Version 2.0 keeps the original voice and HUD features and adds complete contact CRUD, notes, logging, system information, and help.

### 1.4 Main objectives

These objectives are supported by the current code:

1. Accept spoken commands through the microphone and convert them to text.
2. Speak replies using the Windows text-to-speech engine.
3. Greet the user according to the time of day.
4. Carry out a fixed list of commands (open Google, Zoom, Telegram; search; wikiHow; contacts; notes; help; system information; activity log).
5. Store contacts in MySQL and support add, display, search, update, and delete.
6. Store personal notes in a CSV file so they remain after restart.
7. Record important actions in a CSV activity log.
8. Provide a GUI so longer input (contact forms, notes) can be typed instead of spoken.
9. Handle common failures (unrecognised speech, missing applications, database offline, invalid contact details) without crashing the whole program.

### 1.5 Intended users and use cases

| User | Use case |
| --- | --- |
| Student / home user on Windows | Start JAARVIS, speak a command, hear a reply |
| User who keeps a personal contact list | Add, view, search, update, or delete contacts |
| User who wants short reminders | Create, view, search, or delete notes |
| Teacher / examiner | Observe GUI, voice commands, MySQL operations, and CSV files |
| User checking recent actions | Open the activity log |

The assistant addresses the user as **BOSS** / **Sir**.

### 1.6 Scope

**In scope (implemented):**

- Windows desktop GUI (PyQt5 HUD plus feature dialogs)
- Voice recognition and text-to-speech
- Command matching for a fixed phrase list
- Opening Google in the default browser
- Launching Zoom and Telegram from the current Windows user profile, if installed
- Google search mode and wikiHow method mode
- MySQL contact management
- CSV notes and CSV activity log
- System information display
- Help / command list

**Out of scope / not implemented:**

- Wake-word engine (listening starts only after **TRIGGER JAARVIS**)
- Natural-language understanding beyond substring matching
- Note update / edit
- Weather or temperature sensing (HUD shows a fixed `27°C`)
- Live clock after trigger (time is written once)
- macOS / Linux support (SAPI5, `os.startfile`, `pythoncom`)
- User accounts, encryption, or multi-user databases
- Automated unit-test suite
- Mobile or web interface

### 1.7 Limitations

- Speech recognition uses Google’s web API and needs internet.
- Command matching is phrase-based. For example, the matcher looks for `update contact`. A spoken sentence such as `update a contact` does **not** contain that exact substring and is treated as an unknown command. This was observed in a recorded runtime session on 26 December 2026.
- Zoom and Telegram must be installed in the usual per-user AppData locations.
- “Open Chrome” opens `https://google.com` in the **default browser**; it does not start `chrome.exe` by path.
- Contact operations require a running MySQL server and a correctly filled `database/db_config.txt`.
- At inspection time, MySQL on `localhost:3306` was **not running**, so current live contact rows could not be confirmed.
- The HUD temperature value is hardcoded.
- `README.md` and some documentation files name the compatibility launcher `JAARVIS_brain_gui.py`. The actual file on disk is `Jarvis_brain_gui.py`.
- No `LICENSE` file was found in the workspace. Current `README.md` does not state a license.

### 1.8 Key features and functionalities

| Feature | What the user can do |
| --- | --- |
| Voice I/O | Speak commands; hear spoken replies |
| Time-based greeting | Hear morning / afternoon / evening greeting after trigger |
| HUD | See animations, status, and feature buttons |
| Application launching | Open Google, Zoom, Telegram |
| Search mode | Speak queries; Google results open in the browser |
| Method mode | Speak a how-to topic; wikiHow summary is spoken |
| Database connect | Test MySQL connection and continue into feed/fetch dialogue |
| Contacts | Add, show, search, update, delete |
| Notes | Create, show, search, delete |
| Activity log | View recent or complete action history |
| System information | View host name, OS, architecture, Python version |
| Help | Hear a short summary and see the full command list |
| Shutdown | Say **go to sleep** or click **SHUT ENGINE** |

---

## 2. Technology Stack

### 2.1 Programming language

| Technology | Role in this project |
| --- | --- |
| **Python 3.11** (verified: 3.11.7 in the local `venv`) | Entire application logic: GUI control, speech, commands, database access, CSV files |

No other programming language is used in the application source. SQL appears in `database/setup.sql` and in query strings inside Python.

### 2.2 Libraries and frameworks

Directly imported by project source:

| Library | Where used | Role |
| --- | --- | --- |
| **PyQt5** | `gui/main_window.py`, `gui/gui_design.py`, `gui/dialogs.py` | Desktop window, buttons, tables, dialogs, GIF playback, background thread |
| **SpeechRecognition** | `modules/voice.py` | Capture microphone audio and send it to Google Speech Recognition |
| **PyAudio** | Used by SpeechRecognition for microphone access | Required for `sr.Microphone()`; listed in `requirements.txt` |
| **pyttsx3** | `modules/voice.py` | Text-to-speech through Windows SAPI5 |
| **pywin32** (`pythoncom`) | `gui/main_window.py` (`MainThread.run`) | Initialise COM on the voice thread so SAPI5 can speak |
| **mysql-connector-python** | `database/connection.py` | Open MySQL connections and run SQL |
| **pywikihow** | `modules/commands.py` | Search wikiHow and read an article summary |
| **beautifulsoup4** | Used by pywikihow and by the local wikiHow image-parsing patch | Parse wikiHow HTML |
| **webbrowser** (standard library) | `modules/commands.py` | Open Google homepage and search URLs |
| **csv** (standard library) | `modules/notes.py`, `modules/activity_log.py` | Read and write notes and activity records |
| **datetime** | voice, GUI, notes, activity log | Greeting hour, timestamps, note dates |
| **os / sys** | many modules | Paths, process launch, import path |
| **platform / socket** | `modules/system_info.py` | Host name, OS, architecture, Python version |

`requirements.txt` is a frozen environment and also lists transitive packages (`requests`, `urllib3`, `PyQt5-sip`, and others). Those packages support the libraries above; they are not called directly by project source.

### 2.3 Database and storage mechanisms

| Store | Type | What is stored |
| --- | --- | --- |
| MySQL database `datatank` | Relational database | `contacts` table |
| `database/db_config.txt` | Text file (`key=value`) | MySQL host, user, password, database name |
| `data/notes.csv` | CSV file | Personal notes |
| `data/activity_log.csv` | CSV file | Action history |

There is no SQLite database and no JSON document store.

### 2.4 External APIs and integrations

| Integration | Role | Needs internet? |
| --- | --- | --- |
| Google Web Speech API (`recognize_google`, language `en-in`) | Convert speech to text | Yes |
| Google Search URLs | Open search results in the browser | Yes, to load results |
| wikiHow via `pywikihow` | Fetch how-to articles | Yes |
| Windows SAPI5 | Speak replies | No |
| Local MySQL Server | Contact storage | No (local) |
| Zoom / Telegram executables | Launch desktop apps | No |

### 2.5 Development tools and platforms

| Item | Evidence |
| --- | --- |
| Operating system | Windows (user environment and Windows-only APIs) |
| Editor settings | `.vscode/settings.json` |
| Virtual environment | `venv/` (Python 3.11) |
| Qt Designer origin | `gui/gui_design.py` header says it was generated from `JAARVIS_GUI.ui` by PyQt5 UI code generator 5.15.4. The `.ui` file itself was **not found** in the workspace. |
| MySQL / XAMPP | XAMPP MySQL files exist under `C:\xampp\mysql`. At inspection time the server was not accepting connections on port 3306. |
| Git | Repository present; recent commits include `upgrade feature and directory structure` and `update` |

### 2.6 Other relevant technologies

- **CSV** as a simple persistent file format for Class 12 file-handling demonstration.
- **Parameterized SQL** (`%s` placeholders) to pass values safely into queries.
- **Qt signals** (`pyqtSignal`) so the voice thread can ask the GUI thread to open a window.

---

## 3. System Architecture and Workflow

### 3.1 Overall application architecture

JAARVIS is a **single-process desktop application** with four layers:

1. **Entry layer** — `main.py` (or compatibility launcher `Jarvis_brain_gui.py`)
2. **Presentation layer** — `gui/`
3. **Application / command layer** — `modules/`
4. **Storage layer** — `database/` (MySQL) and `data/` (CSV)

```mermaid
flowchart TB
    subgraph Entry
        MAIN["main.py"]
        COMPAT["Jarvis_brain_gui.py"]
    end

    subgraph GUI["gui/"]
        MW["main_window.py<br/>HUD controller"]
        DESIGN["gui_design.py<br/>HUD layout"]
        DLG["dialogs.py<br/>feature windows"]
    end

    subgraph MOD["modules/"]
        CMD["commands.py"]
        VOICE["voice.py"]
        CONTACTS["contacts.py"]
        NOTES["notes.py"]
        LOG["activity_log.py"]
        SYS["system_info.py"]
        HELP["help.py"]
        BRIDGE["app_bridge.py"]
        PATHS["paths.py"]
    end

    subgraph STORE["Storage"]
        MYSQL[("MySQL datatank.contacts")]
        NOTESCSV["data/notes.csv"]
        LOGCSV["data/activity_log.csv"]
        CFG["database/db_config.txt"]
    end

    MAIN --> MW
    COMPAT --> MW
    MW --> DESIGN
    MW --> DLG
    MW --> CMD
    CMD --> VOICE
    CMD --> CONTACTS
    CMD --> NOTES
    CMD --> HELP
    CMD --> SYS
    CMD --> BRIDGE
    BRIDGE --> MW
    CONTACTS --> MYSQL
    DLG --> CONTACTS
    DLG --> NOTES
    DLG --> LOG
    NOTES --> NOTESCSV
    LOG --> LOGCSV
    CONTACTS --> CFG
    PATHS --> NOTES
    PATHS --> LOG
```

### 3.2 Major components and responsibilities

| Component | Responsibility |
| --- | --- |
| `main.py` | Add project root to `sys.path` and start the GUI |
| `gui/main_window.py` | Show HUD, start voice thread, open dialogs, update status |
| `gui/gui_design.py` | Place HUD widgets and load images |
| `gui/dialogs.py` | Contacts, notes, activity log, system info, help windows |
| `modules/voice.py` | Speak, greet, listen |
| `modules/commands.py` | Match phrases and call feature functions |
| `modules/app_bridge.py` | Let the voice thread request GUI actions |
| `modules/contacts.py` | Validate contacts and run SQL CRUD |
| `database/connection.py` | Read config, connect, close, ensure table |
| `modules/notes.py` | CSV note create / read / search / delete |
| `modules/activity_log.py` | Append and read activity records |
| `modules/help.py` | Central command catalogue |
| `modules/system_info.py` | Collect computer details |
| `modules/paths.py` | Build project-relative file paths |

### 3.3 How components communicate

- **Direct imports:** GUI and command modules import the feature modules they need.
- **Function calls:** `process_command()` calls handlers such as `handle_add_contact()`.
- **Bridge callbacks:** On startup, the GUI registers two functions with `app_bridge`. Later, a voice command calls `open_gui_panel("contacts_add")`. The bridge emits a Qt signal so the dialog opens on the GUI thread.
- **Return values:** Contact and note functions return success flags and messages, for example `(True, "Contact added successfully.")`.
- **Shared files / database:** Notes and logs are shared through CSV files. Contacts are shared through MySQL.

Voice work runs on `MainThread` (`QThread`) so the HUD stays responsive while JAARVIS listens and speaks.

### 3.4 Complete execution workflow

```mermaid
sequenceDiagram
    actor User
    participant Main as main.py
    participant HUD as Gui_start
    participant Thread as MainThread
    participant Exec as executer / process_command
    participant Voice as voice.py
    participant Store as MySQL / CSV

    User->>Main: python main.py
    Main->>HUD: run_application()
    HUD->>HUD: setup HUD, buttons, log "Application launched"
    User->>HUD: click TRIGGER JAARVIS
    HUD->>HUD: show time, ONLINE, temperature, DB status
    HUD->>Thread: start()
    Thread->>Thread: pythoncom.CoInitialize()
    Thread->>Exec: executer()
    Exec->>Voice: startup speech + wishme()
    loop Listen until sleep or window close
        Exec->>Voice: takeCommand()
        Voice-->>Exec: lowercase text or "none"
        Exec->>Exec: process_command()
        Exec->>Store: contacts / notes / log as needed
        Exec->>HUD: open panel / update status via bridge
        Exec->>Voice: speak result
    end
```

Step by step:

1. User runs `python main.py` from the project root.
2. `main.py` inserts the project folder into `sys.path` and calls `gui.main_window.run_application()`.
3. Qt creates the HUD. GIFs start. Feature buttons and the **Features** menu are added.
4. `log_activity("Application launched", "Success")` writes a CSV row.
5. User clicks **TRIGGER JAARVIS**.
6. HUD writes the current time (`HH:MM:SS`), sets JAARVIS status to `ONLINE`, shows `27°C`, and sets database status to `ONLINE` or `OFFLINE`.
7. If the voice thread is already running, the HUD shows `JAARVIS is already running` and does not start a second thread.
8. Otherwise `MainThread` starts, initialises COM, and calls `executer()`.
9. JAARVIS speaks the startup lines, greets the user, logs `JAARVIS voice engine started`, and enters the listen loop.
10. Each recognised phrase is shown on the HUD miscellaneous panel and passed to `process_command()`.
11. The matching handler performs the action, updates storage if needed, and speaks a reply.
12. **go to sleep** speaks shutdown lines, logs the request, and calls `exit()`.
13. **SHUT ENGINE** closes the Qt window.

### 3.5 How data enters, is processed, and produces output

| Input | Processing | Output |
| --- | --- | --- |
| Microphone audio | `takeCommand()` → Google STT → lowercase text | Command string, console print, activity log |
| Spoken command | `process_command()` phrase matching | Function call |
| Contact form fields | `validate_contact()` then SQL | MySQL row; GUI message; spoken message |
| Note title and content | `validate_note()` then CSV append | `data/notes.csv` row |
| Any logged action | `log_activity()` | `data/activity_log.csv` row |
| System request | `platform` / `socket` / `sys` | GUI text and spoken summary |
| Search-mode query | URL built as `https://google.com/search?q=` + query | Browser window |
| Method-mode topic | `search_wikihow()` | Console article + spoken summary |

### 3.6 Database interaction and data flow

```mermaid
flowchart LR
    GUI["ContactsDialog / voice handler"] --> CONTACTS["modules/contacts.py"]
    CONTACTS --> VALID["validate_contact()"]
    CONTACTS --> CONN["database/connection.py"]
    CONN --> CFG["db_config.txt"]
    CONN --> MYSQL[("datatank.contacts")]
    CONTACTS --> LOG["activity_log.csv"]
```

Typical add-contact flow:

1. User opens the contact window by button or by saying **add a contact**.
2. User types first name, surname, mobile number, and bio.
3. `add_contact()` calls `ensure_contacts_table()`.
4. Details are validated.
5. Duplicate mobile numbers are rejected.
6. `INSERT` runs with `%s` placeholders.
7. `commit()` saves the row.
8. Activity log records Success or Failed.
9. The dialog reloads the table.

If MySQL is unavailable, `get_connection()` returns `None`. The GUI shows a connection error. The rest of the application can still run.

### 3.7 Voice-to-GUI bridge

```mermaid
flowchart LR
    VT["Voice thread<br/>commands.py"] --> BR["app_bridge.open_gui_panel"]
    BR --> SIG["panel_requested signal"]
    SIG --> HUD["Gui_start.open_requested_panel"]
    HUD --> DLG["Contacts / Notes / Help / ... dialog"]
```

This exists because Qt windows must be opened on the main GUI thread, while listening runs on a background thread.

---

## 4. Detailed Module-Wise Explanation

### 4.1 `main.py`

**Purpose:** Current application entry point.

**Main logic:**

- Finds the project root from the file location.
- Adds that folder to `sys.path` if needed.
- Imports `run_application` from `gui.main_window`.
- Starts the GUI only when the file is run directly (`if __name__ == "__main__"`).

**Inputs:** none beyond being launched by Python.  
**Outputs:** opens the JAARVIS window.  
**Depends on:** `gui.main_window`.  
**Contribution:** recommended way to start the program.

### 4.2 `Jarvis_brain_gui.py`

**Purpose:** Compatibility launcher. Older instructions started the assistant from a root GUI file. This file now only starts the same `run_application()`.

**Note:** `README.md` refers to `JAARVIS_brain_gui.py`. The file present in the workspace is `Jarvis_brain_gui.py`.

### 4.3 `gui/main_window.py`

**Purpose:** Main window controller.

**Important class / functions:**

| Name | Role |
| --- | --- |
| `gui_image(name)` | Build a path under `gui/gui_images/` |
| `MainThread` | Background thread; COM init; calls `executer()` |
| `Gui_start` | HUD window class |
| `run_application()` | Create `QApplication` and show the window |

**`Gui_start` behaviour:**

- Loads `Ui_MainWindow` and sets the window title to `JAARVIS`.
- Connects **TRIGGER JAARVIS**, **SHUT ENGINE**, and the four original HUD labels (`DataBase`, `JAARVIS`, `Entry Log Time`, `Temperature`).
- Adds **CONTACTS**, **NOTES**, **ACTIVITY LOG**, **SYSTEM INFO**, **HELP**.
- Adds a **Features** menu with the same five actions.
- Fits the window to the screen. If screen width is below 1900 pixels, trigger and shut buttons move to the lower-left area.
- Registers bridge handlers.
- Logs application launch.

**`startTask()` inputs:** button click.  
**Outputs:** HUD status text and a running voice thread.

**`database()`** exists and can set the database label to `ONLINE`, but no other module currently calls it.

### 4.4 `gui/gui_design.py`

**Purpose:** HUD layout generated from Qt Designer.

**Important class:** `Ui_MainWindow`

- `setupUi()` creates labels, movies, text browsers, and buttons with fixed geometry.
- `_fit_hud_text()` centres readout text and hides scroll bars.
- `retranslateUi()` sets captions: **TRIGGER JAARVIS**, **SHUT ENGINE**, **DataBase**, **JAARVIS**, **Entry Log Time**, **Temperature**.

**Inputs:** image files in `gui/gui_images/`.  
**Outputs:** a fully built main window.  
**Depends on:** PyQt5 and the four image assets.

Running this file directly opens a layout preview. That preview does **not** start the voice engine.

### 4.5 `gui/dialogs.py`

**Purpose:** Feature windows used for typing and viewing data.

| Class | Purpose |
| --- | --- |
| `ContactsDialog` | Add, view, search, update, delete contacts |
| `NotesDialog` | Create, view, search, delete notes |
| `ActivityLogDialog` | Show recent 10 records or the complete log |
| `SystemInfoDialog` | Show formatted system information |
| `HelpDialog` | Show the command list |

Helper functions:

- `show_message()` — information box
- `ask_confirmation()` — Yes/No box used before delete

**Contacts dialog inputs:** typed form fields and table row clicks.  
**Outputs:** table of contacts and message boxes.  
**Validation:** empty search is rejected by `search_contacts()`. Update/delete require a selected row. Delete asks for confirmation.

**Notes dialog:** similar pattern. Notes table is read-only; a row click fills the form. There is **no Update Note button**.

### 4.6 `modules/voice.py`

**Purpose:** Speech output, greeting, and speech input.

| Function | Input | Output | Logic |
| --- | --- | --- | --- |
| `speak(audio)` | text | spoken audio | SAPI5, first installed voice, wait until finished |
| `wishme()` | current hour | spoken greeting | 0–11 morning, 12–17 afternoon, otherwise evening; then “greetings from JAARVIS” |
| `takeCommand()` | microphone | lowercase string or `"none"` | pause 1 s, energy threshold 800, Google `en-in`; strip commas and full stops |

On recognition failure, JAARVIS speaks a retry message, logs `Voice command recognition` as `Failed`, and returns `"none"`.

### 4.7 `modules/commands.py`

**Purpose:** Command matching and feature handlers. This is the control centre of the voice loop.

**Important functions:**

- `get_user_home_path()` — build Zoom/Telegram paths from the current user folder
- `open_google_chrome()`, `open_zoom()`, `open_telegram()`
- `connect_to_database()`
- contact / note / log / system / help handlers
- `run_method_mode()`, `run_search_mode()`
- `process_command(userinput)`
- `executer()`

**`process_command()` logic:** uses `if` / `elif` / `else`. More specific phrases are checked first. Example: `search my notes` is tested before `search mode`.

If no phrase matches, JAARVIS says the command is not in the list and suggests **help**.

**wikiHow patch:** `_wikihow_parse_pictures()` replaces the library method so missing images do not crash method mode.

**Database flag:** `database_variable` is set to `1` or `0` by `mark_database_status()`.

### 4.8 `modules/contacts.py`

**Purpose:** All contact CRUD and validation.

| Function | Role |
| --- | --- |
| `validate_contact()` | Empty-field checks, digit extraction, 10–15 digit rule, length limits |
| `clean_mobile_number()` | Keep digits only |
| `add_contact()` | Validate, reject duplicates, `INSERT` |
| `get_all_contacts()` | `SELECT ... ORDER BY NAME, SURNAME` |
| `get_contact_count()` | `SELECT COUNT(*)` |
| `search_contacts()` | `LIKE` search on name, surname, mobile |
| `get_contact_by_id()` | Fetch one row by primary key |
| `update_contact()` | `UPDATE ... WHERE CONTACT_ID = %s` |
| `delete_contact()` | `DELETE ... WHERE CONTACT_ID = %s` |
| `format_contact_list()` | Console-friendly text |

**Inputs:** contact fields or IDs.  
**Outputs:** `(success, message)` or `(success, message, data)`.

### 4.9 `database/connection.py`

**Purpose:** MySQL configuration and connection helpers.

| Function | Role |
| --- | --- |
| `create_config_file_if_missing()` | Copy example config or write defaults |
| `load_db_config()` | Parse `key=value` lines; ignore blanks and `#` comments |
| `get_connection()` | Connect with `use_pure=True`; set `database_online` |
| `close_connection()` | Close cursor and connection |
| `is_database_online()` | Return last connection result |
| `ensure_contacts_table()` | Create table if needed; add `CONTACT_ID` to an older table if missing |

`use_pure=True` is used because the comment in the file states that the C extension can crash when MySQL is opened from the PyQt5 window.

### 4.10 `modules/notes.py`

**Purpose:** Personal notes stored in CSV.

| Function | File mode / logic |
| --- | --- |
| `create_notes_file_if_missing()` | Create file with header |
| `read_all_notes()` | `r`, `csv.reader`, skip header |
| `write_all_notes()` | `w`, rewrite whole file after delete |
| `get_next_note_id()` | highest existing ID + 1 |
| `create_note()` | `a`, append one row |
| `search_notes()` | case-insensitive keyword in title or content |
| `delete_note()` | rebuild file without that ID |

There is no update-note function.

### 4.11 `modules/activity_log.py`

**Purpose:** Append-only action history.

`log_activity(activity, status)` writes:

`log_id, activity, date, time, status`

Date format: `YYYY-MM-DD`. Time format: `HH:MM:SS`.  
`get_recent_logs(limit=10)` returns the last records using a `while` loop.

### 4.12 `modules/system_info.py`

**Purpose:** Read computer details with built-in modules only.

Returned dictionary keys: `hostname`, `os_name`, `os_version`, `os_release`, `architecture`, `python_version`.

If a call fails, the value becomes `"Not available"` (Python version falls back to `sys.version`).

### 4.13 `modules/help.py`

**Purpose:** Single source of truth for supported commands.

`COMMAND_CATEGORIES` is a list of dictionaries. Each dictionary has a category name and a list of `(spoken_command, meaning)` pairs.

`get_help_text()` builds the GUI help page.  
`get_short_help_speech()` returns the spoken introduction.

### 4.14 `modules/paths.py`

**Purpose:** Keep file locations independent of the current working directory.

Defines `PROJECT_ROOT`, `DATA_DIR`, `NOTES_FILE`, `ACTIVITY_LOG_FILE`, `DB_CONFIG_FILE`, and `ensure_data_folder()`.

### 4.15 `modules/app_bridge.py`

**Purpose:** Small callback store between voice thread and GUI.

If no GUI handler is registered, `open_gui_panel()` returns `False`. Command handlers then fall back to voice collection where that fallback exists (add contact, search contact, create note, search notes). Update/delete of contacts and delete of notes tell the user to use the window.

### 4.16 Package markers

- `gui/__init__.py`
- `modules/__init__.py`
- `database/__init__.py`

These files only contain a short comment. They mark the folders as Python packages.

### 4.17 Directory structure

```
Jarvis/
├── main.py                         # Recommended entry point
├── Jarvis_brain_gui.py             # Compatibility launcher
├── README.md
├── requirements.txt
├── .gitignore                      # Ignores venv, __pycache__, *.pyc, *.pyo
│
├── gui/
│   ├── __init__.py
│   ├── main_window.py
│   ├── gui_design.py
│   ├── dialogs.py
│   └── gui_images/
│       ├── background.gif
│       ├── system initialising.gif
│       ├── tumblr_nrqm32yH3W1r6xm5co1_640.gif
│       └── d8oq3pw-f464437c-92a3-49f3-ba8e-bbfd3d52f543.png
│
├── modules/
│   ├── __init__.py
│   ├── voice.py
│   ├── commands.py
│   ├── contacts.py
│   ├── notes.py
│   ├── activity_log.py
│   ├── system_info.py
│   ├── help.py
│   ├── paths.py
│   └── app_bridge.py
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── setup.sql
│   ├── db_config.example.txt
│   └── db_config.txt
│
├── data/
│   ├── notes.csv
│   └── activity_log.csv
│
├── documentation/
│   ├── PROJECT_CONTEXT.md          # This file
│   ├── project_documentation.md
│   ├── changes_and_implementation.md
│   └── viva_guide.md
│
├── .vscode/settings.json
└── venv/                           # Local virtual environment
```

---

## 5. Database Design

### 5.1 Database name and type

| Item | Value |
| --- | --- |
| DBMS | MySQL |
| Database name | `datatank` (from `setup.sql` and current `db_config.txt`) |
| Connector | `mysql.connector` |
| Config file | `database/db_config.txt` |

Current config values observed (password is empty in the local file):

```
host=localhost
user=root
password=
database=datatank
```

### 5.2 Tables and purpose

Only one application table is defined: **`contacts`**.

Purpose: store a personal contact list used by the contact manager.

No other tables (for example notes or activity log) exist in MySQL. Those features use CSV files.

### 5.3 Fields, types, keys, relationships

From `database/setup.sql` and `ensure_contacts_table()`:

| Field | Data type | Constraint | Purpose |
| --- | --- | --- | --- |
| `CONTACT_ID` | `INT` | `AUTO_INCREMENT PRIMARY KEY` | Unique ID used by update and delete |
| `NAME` | `VARCHAR(100)` | `NOT NULL` | First name |
| `SURNAME` | `VARCHAR(100)` | `NOT NULL` | Surname |
| `MOBILE_NUMBER` | `VARCHAR(20)` | `NOT NULL` | Mobile number, stored as digits |
| `bio` | `VARCHAR(255)` | optional | Short description |

**Relationships:** none. There is only one table, so there are no foreign keys.

**Uniqueness of mobile number:** enforced in Python (`mobile_number_exists()`), not by a SQL `UNIQUE` constraint in `setup.sql`.

### 5.4 CRUD operations

| Operation | SQL | Python function |
| --- | --- | --- |
| Create table | `CREATE TABLE IF NOT EXISTS contacts (...)` | `ensure_contacts_table()` |
| Create contact | `INSERT INTO contacts(NAME, SURNAME, MOBILE_NUMBER, bio) VALUES(%s, %s, %s, %s)` | `add_contact()` |
| Read all | `SELECT CONTACT_ID, NAME, SURNAME, MOBILE_NUMBER, bio FROM contacts ORDER BY NAME, SURNAME` | `get_all_contacts()` |
| Read count | `SELECT COUNT(*) FROM contacts` | `get_contact_count()` |
| Search | `SELECT ... WHERE NAME LIKE %s OR SURNAME LIKE %s OR MOBILE_NUMBER LIKE %s` | `search_contacts()` |
| Read one | `SELECT ... FROM contacts WHERE CONTACT_ID = %s` | `get_contact_by_id()` |
| Update | `UPDATE contacts SET NAME=%s, SURNAME=%s, MOBILE_NUMBER=%s, bio=%s WHERE CONTACT_ID=%s` | `update_contact()` |
| Delete | `DELETE FROM contacts WHERE CONTACT_ID = %s` | `delete_contact()` |

### 5.5 Sample / representative records

**Current live MySQL contents: Requires confirmation.**  
At inspection on 27 December 2026, connecting to `localhost:3306` failed with error 2003 (connection refused). The server was not running, so the table could not be queried.

**Historical runtime observation (26 December 2026 terminal session):** after the command `jarvis show all contacts`, the console printed:

```
ID: 3 | Name: kapil | Surname: khanna | Mobile: 9450157110 | Bio: father
ID: 1 | Name: Kashika | Surname: Khanna | Mobile: 9335614231 | Bio: sister
ID: 2 | Name: Manika | Surname: Khanna | Mobile: 7905922903 | Bio: mother
```

These rows show the display format produced by `format_contact_list()`. They are **not** a live dump taken during this inspection.

### 5.6 CSV storage used alongside the database

#### `data/notes.csv` (verified current file)

Header: `note_id,title,content,created_date`

Current records:

| note_id | title | content | created_date |
| --- | --- | --- | --- |
| 1 | hello | sample note | 2026-12-26 |
| 2 | helllll | sssssssssskjkjnkjx | 2026-12-26 |

#### `data/activity_log.csv` (verified current file)

Header: `log_id,activity,date,time,status`

The file currently contains records from 25–26 December 2026, including application launch, voice recognition success/failure, contact add, note create/delete, help, system information, and shutdown. Last stored ID at inspection: **118** (`Help requested`, Success, 2026-12-26 14:27:46).

Representative rows:

| log_id | activity | date | time | status |
| --- | --- | --- | --- | --- |
| 1 | Application launched | 2026-12-25 | 23:35:15 | Success |
| 23 | Voice command recognition | 2026-12-26 | 13:10:25 | Failed |
| 24 | Contact added | 2026-12-26 | 13:10:41 | Success |
| 91 | Application opened: Telegram | 2026-12-26 | 14:23:47 | Failed |
| 117 | Application shutdown requested | 2026-12-26 | 14:27:41 | Success |

---

## 6. User Interface and Application Functionality

### 6.1 Screens / windows

| Screen | How it opens | Purpose |
| --- | --- | --- |
| Main HUD | `python main.py` | Start assistant, show status, open features |
| Contact Management | CONTACTS button, DataBase label, Features menu, or voice | Contact CRUD |
| Personal Notes | NOTES button, Features menu, or voice | Note create/view/search/delete |
| Activity Log | ACTIVITY LOG button, Entry Log Time label, Features menu, or voice | View history |
| System Information | SYSTEM INFO button, Temperature label, Features menu, or voice | Show computer details |
| Help | HELP button, JAARVIS label, Features menu, or voice | Show command list |
| Message boxes | After add/update/delete/search errors | Show success or error text |
| Confirmation boxes | Before deleting a contact or note | Prevent accidental delete |

There is no login screen and no multi-page website.

### 6.2 Main HUD

**Visible elements:**

- Animated background
- “System initialising” GIF
- Voice waveform GIF
- Entry log time panel
- Temperature panel (fixed `27°C` after trigger)
- JAARVIS status (`ONLINE` after trigger)
- Database status (`ONLINE` / `OFFLINE`)
- Miscellaneous panel (status messages such as last command)
- **TRIGGER JAARVIS** and **SHUT ENGINE**
- Feature buttons and **Features** menu

**User inputs:** mouse clicks; after trigger, spoken commands.  
**System outputs:** GUI status, spoken replies, dialogs, browser windows, launched applications.

### 6.3 Navigation and interaction flow

```mermaid
flowchart TD
    START["Launch python main.py"] --> HUD["Main HUD"]
    HUD --> TRIG["TRIGGER JAARVIS"]
    HUD --> FEAT["Feature buttons / menu"]
    TRIG --> LISTEN["Voice loop"]
    LISTEN --> CMD{"Recognised command?"}
    CMD -->|yes| ACT["Perform action / open dialog"]
    CMD -->|no / none| LISTEN
    FEAT --> DLG["Contacts / Notes / Log / System / Help"]
    DLG --> HUD
    ACT --> LISTEN
    HUD --> SLEEP["go to sleep or SHUT ENGINE"]
```

The feature dialogs are modal (`exec_()`). The user closes a dialog to return to the HUD.

### 6.4 User inputs and system outputs by feature

| Feature | User input | System output |
| --- | --- | --- |
| Trigger | Click **TRIGGER JAARVIS** | Spoken startup, greeting, HUD ONLINE |
| Help | Say **help** or click HELP | Spoken summary + help window |
| Add contact | Voice command, then typed form | Success/error message; table refresh |
| Show contacts | **show all contacts** | Spoken count; table; console list |
| Search contact | Search box text | Matching rows or “No matching contact was found.” |
| Update contact | Select row, edit fields, Update Selected | Success/error message |
| Delete contact | Select row, confirm Yes | Row removed |
| Create note | Title + content | CSV row saved |
| Search notes | Keyword | Matching notes |
| Delete note | Select row, confirm Yes | Note removed from CSV |
| Search mode | Spoken queries | Browser search pages |
| Method mode | Spoken how-to topic | Spoken wikiHow summary |
| Unknown command | Any unmatched phrase | Spoken guidance to say help |

### 6.5 Validation and error handling

| Situation | Handling |
| --- | --- |
| Speech not recognised | Spoken retry; return `"none"`; loop continues |
| Unknown command | Spoken message; log Failed |
| Empty contact name/surname/mobile | Validation message; no insert |
| Mobile number not 10–15 digits | Validation message |
| Duplicate mobile number | Rejected |
| Empty note title or content | Rejected |
| Empty search text | Rejected |
| Update/delete with no selected row | GUI asks the user to select a row |
| Delete without confirmation | Cancelled |
| MySQL not running | Connection error message; application stays open |
| Zoom/Telegram missing | Spoken “not installed at the expected location”; log Failed |
| wikiHow failure | Spoken apology; method mode continues |
| Second click of TRIGGER while running | Status “JAARVIS is already running” |

### 6.6 Screenshots useful for the academic report

No screenshots are stored in the repository. The following should be captured from a live run. They are **suggestions only**; none were fabricated for this document.

1. Main HUD immediately after launch (before trigger).
2. Main HUD after **TRIGGER JAARVIS**, showing time, `ONLINE`, and database status.
3. Contact Management window with the contacts table filled.
4. Contact validation or duplicate-mobile error message.
5. Personal Notes window showing saved notes.
6. Activity Log window, recent view and complete view.
7. System Information window.
8. Help window with the command categories.
9. Console output showing `Listening...`, `Recognizing...`, and `User said: ...`.
10. MySQL `contacts` table in a MySQL client (only when the server is running).
11. `data/notes.csv` and `data/activity_log.csv` opened in a text editor or spreadsheet.

---

## 7. Implementation Details

### 7.1 Speech recognition pipeline

1. Create a `Recognizer`.
2. Open the default microphone.
3. Record until one second of silence.
4. Send audio to Google with language `en-in`.
5. Convert to lowercase and remove `,` and `.`.
6. Return the text, or `"none"` on any exception.

Important snippet — `modules/voice.py`, lines 34–55:

```python
def takeCommand():
    """Listen through the microphone and return a lowercase command string."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.pause_threshold = 1
        recognizer.energy_threshold = 800
        audio = recognizer.listen(source)
    try:
        print("Recognizing...")
        query = recognizer.recognize_google(audio, language="en-in")
        query = query.lower().replace(",", "").replace(".", "").strip()
        ...
        return query
    except Exception:
        speak("Sir, I am not able to recognise what you said. Say that again please...")
        ...
        return "none"
```

### 7.2 Time-based greeting

The hour is taken from `datetime.datetime.now().hour` and compared with 12 and 18.

`modules/voice.py`, lines 22–31.

### 7.3 Command matching algorithm

The program does **not** use a machine-learning intent classifier. It uses substring search:

```text
if phrase is contained in the spoken sentence:
    run the matching function
```

`elif` ensures only the first matching branch runs. Order matters:

- note commands are checked before `search mode`
- `search my notes` is checked before `search mode`
- help phrases include exact `help` and `help me`

`modules/commands.py`, lines 344–417.

Because matching is substring-based, saying `jarvis open telegram` still works: the sentence contains `open telegram`. The word `jarvis` is not required and is not stripped.

### 7.4 Contact validation algorithm

`validate_contact()` in `modules/contacts.py`, lines 8–42:

1. Strip spaces.
2. Reject empty name, surname, or mobile number.
3. Walk each character of the mobile number; keep digits only.
4. Reject if no digits remain.
5. Reject if digit count is less than 10 or greater than 15.
6. Reject name/surname longer than 100 characters or bio longer than 255.

This is a linear scan of the mobile-number string — suitable to explain as a Class 12 loop.

### 7.5 Parameterized SQL

Values are never concatenated into SQL strings. Placeholders are used:

`modules/contacts.py`, lines 152–156:

```python
query = (
    "INSERT INTO contacts(NAME, SURNAME, MOBILE_NUMBER, bio) "
    "VALUES(%s, %s, %s, %s)"
)
cursor.execute(query, (name, surname, mobile_number, bio))
connection.commit()
```

Search uses `LIKE` with `%` wildcards added in Python, then passed as parameters (`modules/contacts.py`, lines 241–249).

### 7.6 CSV note ID generation

`get_next_note_id()` reads all notes, finds the highest numeric ID, and returns that value plus 1. This is a standard “maximum in a list” loop (`modules/notes.py`, lines 75–86).

Delete does not edit one line in place. It reads all notes, builds a new list without the chosen ID, and rewrites the file (`modules/notes.py`, lines 149–171).

### 7.7 Activity log ID generation

`get_next_log_id()` reads the file and keeps the last numeric ID, then adds 1 (`modules/activity_log.py`, lines 29–44). New rows are appended in `'a'` mode.

### 7.8 Configuration file parsing

`load_db_config()` reads `db_config.txt` line by line, skips comments, splits on the first `=`, and stores known keys in a dictionary (`database/connection.py`, lines 39–74). This is a clear Class 12 file-handling example.

### 7.9 Nested modes

**Method mode** and **search mode** are inner `while True` loops. The user must say `exit method mode` or `exit search mode` to return to the main loop.

Search mode opens:

```python
webbrowser.open("https://google.com/search?q=" + question)
```

The query is not URL-encoded. Spaces in the spoken text are passed through as-is.

### 7.10 Decision: GUI first, voice fallback

For longer input, handlers try `open_gui_panel()` first. If the GUI bridge is not available, some operations collect fields by speech. Update and delete of contacts, and delete of notes, require the GUI so a specific row can be selected and confirmed.

### 7.11 Threading decision

Listening and speaking would freeze the HUD if they ran on the GUI thread. `MainThread` runs `executer()` in the background. `pythoncom.CoInitialize()` is required because SAPI5 uses COM.

---

## 8. Testing and Results

### 8.1 Existing automated tests

**None identified.**

- No `test_*.py` files were found.
- No `unittest` / `pytest` usage was found in project source.
- No formal test report file was found.

### 8.2 Evidence of actual runtime use

The following evidence exists, but it is **not** a formal test suite:

1. `data/activity_log.csv` records real actions on 25–26 December 2026, with both `Success` and `Failed` statuses.
2. A restored terminal session on 26 December 2026 shows spoken commands, recognition failures, contact listing, notes listing, and system information.

These observations are summarised below. They were **not re-executed** during the writing of this document.

### 8.3 Observed runtime examples (from recorded session / log)

| Input / action | Observed output | Source |
| --- | --- | --- |
| Application start | Log: `Application launched` Success | activity log |
| TRIGGER / voice engine | Log: `JAARVIS voice engine started` Success | activity log |
| Unclear speech | Console: `Say that again please...`; log Failed | terminal + log |
| `jarvis open telegram` | Log: `Application opened: Telegram` **Failed** | activity log line 91 |
| `jarvis show system information` | Console printed host `The-Machine`, OS `Windows`, version `10.0.26300`, release `10`, architecture `AMD64`, Python `3.11.7` | terminal |
| `jarvis show my notes` | Printed the two notes currently still in `notes.csv` | terminal + notes.csv |
| `jarvis show all contacts` | Printed three contacts (see Section 5.5) | terminal |
| `jarvis update a contact` | Followed later by unrecognised-command handling in the same session | terminal + log |
| `go to sleep` | Log: `Application shutdown requested` Success | activity log |

System information values above are from that earlier session. Current values **Require confirmation** if the report needs live figures.

Telegram launch failure is consistent with the code path that logs Failed when the executable is missing or cannot be started. The exact cause on that machine at that time is **Requires confirmation**.

### 8.4 Validation scenarios implemented in code

These checks exist in source even though no automated tests call them:

- Empty contact fields
- Mobile number digit count
- Duplicate mobile number
- Empty note title/content
- Empty search keyword
- Missing selected row before update/delete
- Delete confirmation
- Database connection failure
- Missing Zoom/Telegram executable

### 8.5 Error handling observations

The program generally catches exceptions and returns a message instead of crashing. Examples:

- `takeCommand()` catches all recognition exceptions.
- `get_connection()` catches `mysql.connector.Error`.
- Contact functions catch exceptions around `execute()`.
- CSV functions catch file errors and print them.

### 8.6 Suggested additional test cases

These tests are **suggested only**. They were **not executed** while preparing this document.

| ID | Scenario | Steps | Expected result |
| --- | --- | --- | --- |
| S1 | Launch | `python main.py` | HUD opens; log “Application launched” |
| S2 | Trigger once | Click TRIGGER JAARVIS | Greeting spoken; status ONLINE |
| S3 | Double trigger | Click TRIGGER again while running | “JAARVIS is already running”; no second loop |
| S4 | Help | Say `help` | Help window + spoken summary |
| S5 | Unknown command | Say `play music` | Unknown-command speech; log Failed |
| S6 | Phrase mismatch | Say `update a contact` | Currently expected to be treated as unknown, because matcher needs `update contact` |
| S7 | Correct update phrase | Say `update contact` | Contact window opens in update mode |
| S8 | Add valid contact | Name, surname, 10-digit mobile | Row inserted; log “Contact added” |
| S9 | Empty name | Add with blank first name | “First name cannot be empty.” |
| S10 | Short mobile | Mobile `12345` | “Mobile number must contain 10 to 15 digits.” |
| S11 | Duplicate mobile | Add same mobile twice | Second insert rejected |
| S12 | Search contact | Search existing surname | Matching rows shown |
| S13 | Delete cancel | Delete, click No | Record remains |
| S14 | MySQL stopped | Stop MySQL, open Contacts | Connection error; HUD can show OFFLINE |
| S15 | Create note | Title + content | New row in `notes.csv` |
| S16 | Empty note | Blank title | “Note title cannot be empty.” |
| S17 | Search notes | Keyword from content | Matching note shown |
| S18 | Delete note | Select, confirm Yes | Note removed from CSV |
| S19 | Persistence | Create note, close app, reopen | Note still present |
| S20 | Search mode | `search mode`, then a topic, then `exit search mode` | Browser opens; mode exits |
| S21 | Method mode | `method mode`, then a how-to, then exit | Summary spoken |
| S22 | Missing Telegram | Rename/move Telegram exe, say `open telegram` | Spoken not-found message; log Failed |
| S23 | System info | `show system information` | Window shows six fields |
| S24 | Activity log | `show activity log` | Recent records displayed |
| S25 | Shutdown | `go to sleep` | Shutdown speech; process ends |
| S26 | SHUT ENGINE | Click button | Window closes |

### 8.7 Measurable results

No benchmark numbers (accuracy percentage, response time, recognition rate) are stored in the project.  
The activity log can be counted manually for Success/Failed rows, but that count was **not** treated as a formal test metric in this document.

---

## 9. Installation and Execution

### 9.1 Prerequisites

**Hardware**

- Windows PC
- Microphone
- Speakers or headphones
- Internet connection (speech recognition, wikiHow, Google search)

**Software**

- Windows 10 or later (project developed/run on Windows)
- Python 3.11
- MySQL Server (XAMPP MySQL is present on the inspection machine)
- Default web browser
- Optional: Zoom and Telegram installed for the current Windows user

### 9.2 Dependencies

Install from the project root:

```powershell
pip install -r requirements.txt
```

Minimum packages actually imported by the application:

- PyQt5
- SpeechRecognition
- PyAudio
- pyttsx3
- pywikihow
- mysql-connector-python
- pywin32
- beautifulsoup4

If PyAudio fails to install, a matching wheel for Python 3.11 is required. `pipwin` is present in `requirements.txt` and can be used as an alternative installer on Windows.

### 9.3 Installation instructions

```powershell
cd <project-folder>
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Then:

1. Install and start MySQL.
2. Ensure `database/db_config.txt` exists. If missing, the program can create it from the example file or from defaults.
3. Edit host, user, password, and database name for the local MySQL account.
4. Run `database/setup.sql` in MySQL, or allow `ensure_contacts_table()` to create the table after a successful connection.

Do not share `db_config.txt` if it contains a real password. `.gitignore` currently ignores `venv/` and bytecode, **not** `db_config.txt`.

### 9.4 Configuration requirements

`database/db_config.txt` format:

```
host=localhost
user=root
password=
database=datatank
```

Comment lines starting with `#` are ignored.

### 9.5 Step-by-step execution

```powershell
.\venv\Scripts\Activate.ps1
python main.py
```

Compatibility:

```powershell
python Jarvis_brain_gui.py
```

Then:

1. Wait for the HUD.
2. Click **TRIGGER JAARVIS**.
3. Speak a command, or use the feature buttons.
4. Say **go to sleep** or click **SHUT ENGINE**.

### 9.6 How to use the application

**Voice (after trigger):** speak phrases from the help list, for example:

- `help`
- `open chrome`
- `search mode`
- `method mode`
- `add a contact`
- `show all contacts`
- `create a note`
- `show my notes`
- `show activity log`
- `show system information`
- `go to sleep`

**GUI:** use CONTACTS, NOTES, ACTIVITY LOG, SYSTEM INFO, HELP, or the Features menu. Contact and note forms are the reliable way to enter longer text.

### 9.7 Common errors and possible solutions

| Symptom | Likely cause | Possible solution |
| --- | --- | --- |
| `No module named PyQt5` (or similar) | Dependencies not installed / venv not active | Activate `venv` and `pip install -r requirements.txt` |
| Microphone error / immediate recognition failure | PyAudio missing or no mic | Install PyAudio; check Windows microphone permission |
| Always “Say that again please” | Noise, low volume, or no internet | Speak clearly; check internet; energy threshold is 800 |
| Qt platform plugin error | Qt plugins not found | The app sets `QT_PLUGIN_PATH`; run from the project with the same venv that has PyQt5 |
| Database OFFLINE / connection error 2003 | MySQL not started | Start MySQL (XAMPP or MySQL service) and retry |
| Access denied for MySQL user | Wrong user/password in `db_config.txt` | Correct the config file |
| Unknown database `datatank` | Database not created | Run `database/setup.sql` |
| Zoom / Telegram not opening | App not installed in the expected AppData path | Install the app for the current user |
| `update a contact` does nothing useful | Phrase does not match `update contact` | Say `update contact` or use the CONTACTS button |
| Window larger than screen | Original HUD is 1985×1016 | The app resizes to the available screen; on width &lt; 1900 it moves the trigger buttons |

---

## 10. CBSE Class 12 Computer Science Relevance

This section lists only what the code actually demonstrates, then separately lists extensions.

### 10.1 Concepts relevant to the Class 12 syllabus

| Syllabus area | Implemented in this project? | Evidence |
| --- | --- | --- |
| Python functions | Yes | Almost every feature is a user-defined function |
| Modules and packages | Yes | `gui`, `modules`, `database` packages |
| Function arguments and return values | Yes | e.g. `add_contact()` returns `(success, message)` |
| Lists | Yes | notes list, contacts list, log records |
| Dictionaries | Yes | contact dict, note dict, config dict, system-info dict |
| Tuples | Yes | help command pairs; SQL parameter tuples |
| Strings and string methods | Yes | `lower()`, `strip()`, `replace()`, `split()`, `isdigit()` |
| Conditional statements | Yes | greeting, validation, command matching |
| Loops (`for`, `while`) | Yes | command loop, CSV reading, digit scan |
| File handling (text) | Yes | `db_config.txt` read/write |
| CSV file handling | Yes | notes and activity log |
| Exception handling | Yes | `try` / `except` / `finally` in DB, CSV, speech, app launch |
| Date and time | Yes | greeting, logs, note dates |
| MySQL connectivity | Yes | `mysql.connector` |
| SQL queries | Yes | CREATE, INSERT, SELECT, UPDATE, DELETE, LIKE, COUNT, ORDER BY |
| GUI | Yes, using PyQt5 | Beyond the core console syllabus, but present |
| Stack / queue as named structures | No | Not implemented |
| Recursion | No | Not identified |
| Binary files | No | CSV and text files only |
| User-written sorting algorithm | No | SQL `ORDER BY` is used instead |

### 10.2 Python concepts demonstrated

- Importing user-defined modules
- `if __name__ == "__main__"`
- Default arguments (`start_mode="view"`, `limit=10`)
- Global variables used carefully (`database_online`, bridge handlers)
- List building with `append()`
- Dictionary key access
- Nested loops / nested `while` modes
- `with open(...)` for files

### 10.3 Database concepts

Implemented:

- Creating a database and table
- Primary key and auto-increment
- Connecting from Python
- Cursor, `execute()`, `fetchone()`, `fetchall()`, `commit()`
- Parameterized queries
- CRUD
- `WHERE`, `LIKE`, `ORDER BY`, `COUNT(*)`
- Closing cursor and connection in `finally`

Not implemented:

- Joins
- Foreign keys
- Multiple tables
- Aggregate functions other than `COUNT(*)`
- SQL `UNIQUE` constraint on mobile number

### 10.4 File handling, functions, modules, exception handling, data structures

**File handling:** create if missing, read, append, rewrite.  
**Functions:** feature logic is split into small functions with clear inputs and outputs.  
**Modules:** one responsibility per file.  
**Exception handling:** failures become messages or logged `Failed` rows.  
**Data structures:** lists of dictionaries are the main in-memory form of notes, contacts, and logs.

### 10.5 Suitable project objectives and learning outcomes

After completing / studying this project, a student should be able to:

1. Explain how a modular Python application is organised.
2. Write functions that validate input before storing data.
3. Read and write text and CSV files.
4. Connect Python to MySQL and perform CRUD with parameterized queries.
5. Use `try-except` to handle runtime errors.
6. Describe the difference between data stored in a database and data stored in a CSV file.
7. Trace a command from user input to output.
8. Explain why a GUI thread and a worker thread are separated.

### 10.6 Concepts that may be discussed only as extensions

These are **not** implemented and should not be claimed as completed work:

- Object-oriented contact class with methods (the project uses functions plus PyQt classes)
- Pandas data analysis of the activity log
- Matplotlib charts
- Natural language processing / machine learning intent detection
- Web application using Flask/Django
- Encryption of the config password

---

## 11. Future Enhancements

Practical improvements that fit the current design:

1. Accept common phrase variants such as `update a contact` and `delete a contact`.
2. Add **update note** so notes support full CRUD.
3. Read a real temperature or weather value instead of the fixed `27°C`.
4. Refresh the HUD clock every second with `QTimer`.
5. URL-encode search-mode queries.
6. Add a SQL `UNIQUE` constraint on `MOBILE_NUMBER`.
7. Move notes and activity log into MySQL tables if a fully database-centred design is required.
8. Add a `LICENSE` file and correct the compatibility-launcher filename in `README.md`.
9. Ignore `database/db_config.txt` in `.gitignore`.
10. Write a small set of Python tests for validation, CSV notes, and command matching (command matching can be tested without a microphone).
11. Add a wake word so the assistant does not listen continuously.
12. Show live database status on the HUD as soon as a connection succeeds, without waiting for another click.
13. Allow the user to choose Zoom/Telegram paths in a settings file.
14. Speak contact search results instead of only printing them.

---

## 12. Report Preparation Reference

### 12.1 Suggested project title

**JAARVIS 2.0: A Python Voice Assistant with GUI, MySQL Contact Management and CSV File Handling**

### 12.2 Concise abstract

JAARVIS 2.0 is a Windows desktop voice assistant written in Python. The user starts a PyQt5 HUD and speaks commands. The program converts speech to text, speaks replies, and performs tasks such as opening applications, searching Google, reading wikiHow summaries, managing contacts in MySQL, and managing notes in a CSV file. Important actions are stored in an activity log. The project demonstrates functions, modules, file handling, exception handling, and Python–MySQL connectivity.

### 12.3 Problem definition

Everyday computer tasks are spread across many applications and usually require typing. The project develops a single desktop assistant that can accept spoken commands, store personal data, and show results on a graphical interface.

### 12.4 Project objectives

- Build a voice-controlled desktop assistant.
- Provide a GUI for starting the assistant and managing data.
- Store contacts in MySQL with add, display, search, update, and delete.
- Store notes and activity records in CSV files.
- Handle invalid input and connection errors safely.

### 12.5 Hardware requirements

- Computer with Windows
- Microphone
- Speakers
- Internet connection
- Sufficient disk space for Python, MySQL, and the application files

Exact minimum RAM/CPU: **Not identified** in the project files. A typical modern school PC that can run Python 3.11 and MySQL is sufficient in practice, but that statement is an operational assumption, not a documented project requirement.

### 12.6 Software requirements

- Windows
- Python 3.11
- PyQt5, SpeechRecognition, PyAudio, pyttsx3, pywikihow, mysql-connector-python, pywin32
- MySQL Server
- Web browser

### 12.7 Major features

Voice I/O, greeting, HUD, Google/Zoom/Telegram launch, search mode, method mode, MySQL contacts, CSV notes, activity log, system information, help, shutdown.

### 12.8 Main modules

| Module | One-line role |
| --- | --- |
| `main.py` | Start the application |
| `gui/main_window.py` | HUD and navigation |
| `gui/dialogs.py` | Feature windows |
| `modules/voice.py` | Listen and speak |
| `modules/commands.py` | Understand and route commands |
| `modules/contacts.py` | Contact CRUD |
| `database/connection.py` | MySQL connection |
| `modules/notes.py` | Notes CSV |
| `modules/activity_log.py` | Activity CSV |
| `modules/help.py` | Command list |
| `modules/system_info.py` | Computer details |

### 12.9 Testing summary

- Automated tests: **none present**.
- Runtime evidence: activity log and a recorded console session show successful and failed actions.
- Suggested tests: Section 8.6 (not executed for this document).
- Live MySQL verification on 27 December 2026: **could not be completed** because the server was not running.

### 12.10 Known limitations

See Section 1.7. The most important for a viva:

- Phrase matching is exact-substring based.
- Internet is required for speech recognition.
- MySQL must be running for contacts.
- Temperature is not real sensor data.
- Notes cannot be edited, only created, searched, and deleted.
- Windows-only APIs are used.

### 12.11 Suggested screenshots for the report

See Section 6.6. Capture them from a live run. Do not invent images.

### 12.12 Important terminology and technical definitions

| Term | Meaning in this project |
| --- | --- |
| **JAARVIS** | Name of the voice assistant application |
| **HUD** | Heads-up display; the main animated status window |
| **Speech recognition / STT** | Converting spoken audio into text |
| **Text-to-speech / TTS** | Converting text into spoken audio |
| **SAPI5** | Windows speech API used by pyttsx3 |
| **Command matching** | Checking whether a known phrase appears in the recognised sentence |
| **CRUD** | Create, Read, Update, Delete |
| **Primary key** | `CONTACT_ID`, unique ID of one contact row |
| **Parameterized query** | SQL that uses `%s` placeholders instead of joining values into the query string |
| **CSV** | Comma-separated values file used for notes and logs |
| **Activity log** | History of important actions with date, time, and status |
| **Thread** | Separate path of execution; used so listening does not freeze the GUI |
| **Signal** | Qt mechanism used to pass a request from the voice thread to the GUI thread |
| **Validation** | Checking input before saving it |
| **Exception handling** | Using `try-except` so an error produces a message instead of an abrupt crash |
| **wikiHow method mode** | Nested loop that answers how-to questions |
| **Search mode** | Nested loop that opens Google searches |
| **Default browser** | The browser Windows uses when Python calls `webbrowser.open()` |

---

## Appendix A — Voice command list (as implemented)

Matching uses substrings. The phrases below are the ones checked in `process_command()` or documented in `modules/help.py`.

| Category | Phrases checked in code |
| --- | --- |
| Shutdown | `go to sleep` |
| Help | `what can you do`, `show available commands`, exact `help`, `help me` |
| System | `show system information`, `system information` |
| Activity | `show activity log`, `activity log` |
| Notes | `create a new note`, `create a note`, `new note`, `search my notes`, `search notes`, `delete a note`, `delete note`, `show my notes`, `show notes`, `view my notes` |
| Contacts | `add a contact`, `add a new contact`, `new contact`, `show all contacts`, `display contacts`, `view contacts`, `search contact`, `find contact`, `update contact`, `delete contact` |
| Apps | `open google chrome`, `open chrome`, `trigger zoom`, `open zoom`, `check my telegram`, `open telegram` |
| Database | `connect to my database`, `connect to database` |
| Modes | `method mode` (unless `exit` is also present), `search mode` (unless `exit` is also present) |
| Mode exit | `exit method mode`, `exit search mode` |

---

## Appendix B — Inspection checklist

| Item | Status |
| --- | --- |
| All `.py` source files read | Yes |
| GUI assets listed | Yes |
| `setup.sql` read | Yes |
| `db_config.txt` read | Yes |
| `notes.csv` read | Yes |
| `activity_log.csv` read | Yes |
| Automated tests found | No |
| Live MySQL query | Failed: server not running |
| LICENSE file | Not identified |
| `JAARVIS_GUI.ui` source form | Not identified |
| Screenshots in repo | Not identified |

---

*End of PROJECT_CONTEXT.md*
