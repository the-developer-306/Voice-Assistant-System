# JAARVIS 2.0

JAARVIS is a Windows desktop voice assistant written in Python. It listens through the microphone, speaks replies, and carries out spoken commands. A PyQt5 HUD lets the user start the assistant and open the new management windows.

This version keeps the original voice, GUI, wikiHow, Google search, Zoom and Telegram features, and adds complete contact management, personal notes, a CSV activity log, system information, and a help command.

## Features

- Voice recognition and text-to-speech
- Time-based greeting
- Open Google, Zoom and Telegram
- wikiHow method mode
- Google search mode
- MySQL contact management: add, display, search, update and delete
- Personal notes stored in a CSV file
- Automatic activity logging
- System information
- Help command and on-screen command list

## Directory structure

```
JAARVIS/
├── main.py
├── JAARVIS_brain_gui.py
├── gui/
│   ├── __init__.py
│   ├── main_window.py
│   ├── gui_design.py
│   ├── dialogs.py
│   └── gui_images/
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
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── setup.sql
│   ├── db_config.example.txt
│   └── db_config.txt
├── data/
│   ├── notes.csv
│   └── activity_log.csv
├── documentation/
├── requirements.txt
└── README.md
```

`JAARVIS_brain_gui.py` is kept as a compatibility launcher. The recommended entry point is `main.py`.

## Dependencies

The application uses:

- Python 3.11
- PyQt5
- SpeechRecognition
- PyAudio
- pyttsx3
- pywikihow
- mysql-connector-python
- pywin32
- beautifulsoup4

Install everything from the existing requirements file:

```powershell
pip install -r requirements.txt
```

## Installation

1. Install Python 3.11 on Windows.
2. Open a terminal in the project folder.
3. Create and activate a virtual environment if needed:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

4. Install and start MySQL Server.
5. Copy `database/db_config.example.txt` to `database/db_config.txt` if the config file is missing.
6. Edit `database/db_config.txt` with your local MySQL host, user, password and database name.

Example:

```
host=localhost
user=root
password=
database=datatank
```

Do not share `db_config.txt` if it contains a real password.

## MySQL setup

Run `database/setup.sql` in MySQL, or execute:

```sql
CREATE DATABASE IF NOT EXISTS datatank;
USE datatank;

CREATE TABLE IF NOT EXISTS contacts (
    CONTACT_ID INT AUTO_INCREMENT PRIMARY KEY,
    NAME VARCHAR(100) NOT NULL,
    SURNAME VARCHAR(100) NOT NULL,
    MOBILE_NUMBER VARCHAR(20) NOT NULL,
    bio VARCHAR(255)
);
```

The original contacts table stored `NAME`, `SURNAME`, `MOBILE_NUMBER` and `bio`. `CONTACT_ID` was added so that update and delete can change exactly one record.

If MySQL is not running, JAARVIS still opens. Contact operations then show a clear connection error.

## How to run

From the project root:

```powershell
.\venv\Scripts\Activate.ps1
python main.py
```

1. Wait for the HUD to appear.
2. Click **TRIGGER JAARVIS** to start listening.
3. Use the HUD buttons or speak a command.
4. Say **go to sleep** or click **SHUT ENGINE** to stop.

## Voice commands

### General

- Help
- What can you do?
- Show available commands
- Go to sleep

### Application launching

- Open Google Chrome / Open Chrome
- Open Zoom / Trigger Zoom
- Open Telegram / Check my Telegram

### Web search and information

- Search mode / Exit search mode
- Method mode / Exit method mode
- Connect to database / Connect to my database

### Contact management

- Add a contact
- Show all contacts
- Search contact
- Update contact
- Delete contact

### Personal notes

- Create a note / Create a new note
- Show my notes
- Search my notes
- Delete a note

### Activity log and system information

- Show activity log
- Show system information

Commands that need longer typing, such as adding a contact or creating a note, open a GUI window.

## GUI buttons

- **CONTACTS** opens contact management
- **NOTES** opens the notes manager
- **ACTIVITY LOG** shows recent and complete logs
- **SYSTEM INFO** shows computer details
- **HELP** shows the command list
- **DataBase** also opens contacts
- **JAARVIS** opens help
- **Entry Log Time** opens the activity log
- **Temperature** opens system information

## Notes and activity files

- Notes are stored in `data/notes.csv`
- Activity records are stored in `data/activity_log.csv`

Both files are created automatically if they are missing. Notes remain available after the application is closed and restarted.
