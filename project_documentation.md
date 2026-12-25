# JARVIS Voice Assistant — Project Documentation

## 1. Overview

JARVIS is a desktop voice assistant written in Python for Windows. It listens through the system microphone, converts speech to text with Google Speech Recognition, speaks replies with the Windows SAPI5 text-to-speech engine, and carries out a fixed set of spoken commands. A PyQt5 graphical interface shows animated status panels and lets the user start or close the assistant.

The project is a single-process application with three Python modules:

| Module | Role |
| --- | --- |
| `Jarvis_brain_gui.py` | Application entry point. Builds the window, starts GIFs, and launches the voice loop on a background thread. |
| `jarvisgui.py` | PyQt5 UI layout generated from a Qt Designer form (`JARVIS_GUI.ui`). Defines widgets, geometry, fonts, and image paths. |
| `main.py` | Voice engine: speech I/O, greeting, command matching, app launching, wikiHow lookup, Google search, and MySQL contact insert. |

The assistant addresses the user as **BOSS** / **Sir** and runs until the user says **"go to sleep"** or clicks **SHUT ENGINE**.

**Repository:** [Voice-Assistant-System](https://github.com/the-developer-306/Voice-Assistant-System)  
**License:** MIT (as stated in `README.md`)

---

## 2. Directory Structure

```
Jarvis/
├── Jarvis_brain_gui.py          # GUI controller and application entry point
├── jarvisgui.py                 # Generated PyQt5 window layout (Ui_MainWindow)
├── main.py                      # Speech, TTS, commands, database, search modes
├── requirements.txt             # Pinned Python dependencies
├── README.md                    # Short project README
├── project_documentation.md     # This document
│
├── gui_images/                  # Visual assets used by the GUI
│   ├── background.gif           # Full-window animated background
│   ├── system initialising.gif  # Top-left "system initialising" animation
│   ├── tumblr_nrqm32yH3W1r6xm5co1_640.gif  # Voice / waveform animation
│   └── d8oq3pw-f464437c-92a3-49f3-ba8e-bbfd3d52f543.png  # HUD frame graphic for status boxes
│
├── .vscode/
│   └── settings.json            # Editor settings
│
├── venv/                        # Local Python 3.11 virtual environment (not part of the app logic)
└── __pycache__/                 # Compiled bytecode for the three Python modules
```

### File responsibilities

| Path | Description |
| --- | --- |
| `Jarvis_brain_gui.py` | Sets Qt plugin paths, creates `QApplication`, instantiates `Gui_start`, wires **TRIGGER JARVIS** and **SHUT ENGINE**, and starts `main.executer()` on `MainThread`. |
| `jarvisgui.py` | `Ui_MainWindow.setupUi()` places labels, GIF movies, HUD frames, text browsers, and buttons. Resolves images relative to the project folder via `_gui_image()`. |
| `main.py` | Implements `speak()`, `wishme()`, `takeCommand()`, `executer()`, and `database_connector()`. Patches `pywikihow.HowTo._parse_pictures` so wikiHow image parsing does not crash. |
| `gui_images/` | All GUI media. Paths are built from the directory of the running script so the app can start from any working directory. |
| `requirements.txt` | Frozen pip environment, including SpeechRecognition, PyAudio, pyttsx3, PyQt5, mysql-connector-python, pywikihow, and their transitive packages. |
| `venv/` | Isolated interpreter used for local runs. Recreate it with the steps in [Installation](#11-installation-and-usage). |

---

## 3. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Jarvis_brain_gui.py                         │
│  QApplication  →  Gui_start (QMainWindow)                       │
│       │                                                         │
│       ├── jarvisgui.Ui_MainWindow  (layout + assets)            │
│       ├── TRIGGER JARVIS  →  startTask()                        │
│       │         ├── update status labels                        │
│       │         └── MainThread.start()                          │
│       └── SHUT ENGINE     →  close window                       │
└────────────────────────────┬────────────────────────────────────┘
                             │ background QThread
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                         main.executer()                         │
│  speak startup  →  wishme()  →  listen loop                     │
│                                                                 │
│  takeCommand()  ──►  SpeechRecognition + PyAudio (mic)          │
│                 ──►  Google Web Speech API (en-in)              │
│                                                                 │
│  speak()        ──►  pyttsx3 + Windows SAPI5                    │
│                                                                 │
│  command match  ──►  webbrowser / os.startfile / MySQL /        │
│                      pywikihow / nested listen loops            │
└─────────────────────────────────────────────────────────────────┘
```

### Runtime flow

1. The user runs `Jarvis_brain_gui.py`.
2. Qt loads the HUD window and starts the background GIF, the initializing GIF, and the voice GIF.
3. Status text browsers stay empty until **TRIGGER JARVIS** is clicked.
4. **TRIGGER JARVIS** writes the current clock time, sets JARVIS to `ONLINE`, sets the database to `OFFLINE` (or `ONLINE` if `main.database_variable == 1`), shows a fixed temperature of `27°C`, and starts `MainThread`.
5. `MainThread.run()` calls `pythoncom.CoInitialize()` (required because pyttsx3/SAPI5 runs off the Qt main thread on Windows), then `main.executer()`.
6. JARVIS speaks a startup sequence, greets the user by time of day, and enters an infinite listen–recognize–act loop.
7. **SHUT ENGINE** closes the Qt window. Saying **"go to sleep"** calls `exit()` from the worker thread, which ends the process.

Voice work runs on a `QThread` so the GUI event loop stays responsive while JARVIS is listening and speaking.

---

## 4. Features and Functionalities

### 4.1 Graphical HUD

**What it does**

The window is a near-fullscreen HUD (`1985 × 1016`) with:

- Animated full-window background (`background.gif`)
- Top-left initializing animation (`system initialising.gif`)
- Left-side voice waveform animation (`tumblr_nrqm32yH3W1r6xm5co1_640.gif`)
- HUD frame graphics (`d8oq3pw-….png`) around status panels
- Text panels for entry-log time, temperature, JARVIS status, database status, and a miscellaneous box
- **TRIGGER JARVIS** (green) and **SHUT ENGINE** (red)

**How it is implemented**

`jarvisgui.py` is a `pyuic5` export. Each widget is placed with absolute `QRect` geometry. GIF labels use `QMovie` with `setScaledContents(True)`. Image paths are resolved as:

```python
os.path.join(os.path.dirname(os.path.abspath(__file__)), "gui_images", name)
```

`Jarvis_brain_gui.py` sets `QT_PLUGIN_PATH` to the PyQt5 plugin directory and calls `QApplication.addLibraryPath()` so Qt can find platform plugins on Windows.

`Gui_start.start_gifs()` reloads the three movies when the window is created and again when JARVIS is triggered.

**Wired controls**

| Control | Handler | Behavior |
| --- | --- | --- |
| `triggerjarvis` | `Gui_start.startTask` | Updates HUD text and starts the voice thread |
| `shutengine` | `Gui_start.close` | Closes the main window |

**Unwired decorative controls**

These buttons are drawn on the HUD and are not connected to any slot:

- `triggerjarvis_2` — DataBase
- `triggerjarvis_3` — JARVIS
- `triggerjarvis_4` — Entry Log Time
- `triggerjarvis_5` — Temperature

The miscellaneous text browser (`miscellaneous`) is created but never filled by application code.

---

### 4.2 Text-to-speech

**What it does**

JARVIS speaks every prompt, confirmation, greeting, and error message through the system speakers.

**How it is implemented** — `main.speak(audio)`

1. `pyttsx3.init('sapi5')` creates a Windows Speech API engine.
2. The first installed voice (`voices[0]`) is selected.
3. `engine.say(audio)` queues the utterance.
4. `engine.runAndWait()` blocks until playback finishes.
5. `engine.stop()` releases the engine.

A new engine is created on every call. That keeps SAPI usage simple on the worker thread after `pythoncom.CoInitialize()`.

---

### 4.3 Speech recognition

**What it does**

JARVIS captures one spoken phrase from the default microphone and returns a lowercase command string.

**How it is implemented** — `main.takeCommand()`

| Setting | Value | Purpose |
| --- | --- | --- |
| `pause_threshold` | `1` second | End of phrase after one second of silence |
| `energy_threshold` | `800` | Minimum audio energy treated as speech |
| Recognition backend | Google Web Speech API | `recognize_google(..., language='en-in')` |
| Normalization | lowercase, strip `,` and `.` | Makes substring command matching more reliable |

On success the recognized text is printed as `User said: ...` and returned.

On any recognition failure JARVIS speaks *"Sir, I am not able to recognise what you said. Say that again please..."* and returns `"none"`. The main loop skips `"none"` and listens again.

This path needs a working microphone, PyAudio, and an internet connection for Google’s API.

---

### 4.4 Startup sequence and time-based greeting

**What it does**

After **TRIGGER JARVIS**, the assistant announces a theatrical boot sequence, then greets the user according to the local hour.

**How it is implemented**

`executer()` speaks three startup lines, then calls `wishme()`:

| Local hour | Greeting |
| --- | --- |
| `00:00` – `11:59` | Good morning BOSS |
| `12:00` – `17:59` | Good Afternoon BOSS |
| `18:00` – `23:59` | Good evening BOSS |

`wishme()` always follows with *"greetings from JARVIS"*.

---

### 4.5 Command loop

**What it does**

After the greeting, JARVIS repeatedly listens and matches the transcript against command phrases using substring checks (`"phrase" in userinput`). Several commands can theoretically match the same utterance because each `if` is independent.

**How it is implemented** — `main.executer()`

```
while True:
    userinput = takeCommand()
    if userinput == "none": continue
    match phrases and run the corresponding action
```

The loop continues until **"go to sleep"** (process exit) or the GUI is closed.

---

### 4.6 Open Google / Chrome

**Trigger phrases:** `open google chrome`, `open chrome`

**Behavior:** Speaks *"Sir opening google chrome"* and opens `https://google.com` in the default web browser via `webbrowser.open()`.

**Implementation note:** The command opens Google’s homepage in the default browser. It does not launch `chrome.exe` by path.

---

### 4.7 Open Zoom

**Trigger phrases:** `trigger zoom`, `open zoom`

**Behavior:** Speaks *"Sir opening your zoom application"* and starts Zoom with `os.startfile()`.

**Path used in code:**

```
C:\Users\prath\AppData\Roaming\Zoom\bin\Zoom.exe
```

This path is machine-specific. Zoom must be installed at that location for the command to succeed.

---

### 4.8 Open Telegram

**Trigger phrases:** `check my telegram`, `open telegram`

**Behavior:** Speaks *"Sir checking your telegram"*. If the executable exists, `os.startfile()` launches it. Otherwise JARVIS says *"Sir Telegram is not installed at the expected location"*.

**Path used in code:**

```
C:\Users\prath\AppData\Roaming\Telegram Desktop\Telegram.exe
```

Telegram is the only launcher that checks `os.path.exists()` before starting the process.

---

### 4.9 Method mode (wikiHow how-to lookup)

**Trigger phrase:** `method mode` (ignored if the utterance also contains `exit`)

**Exit phrase:** `exit method mode`

**What it does**

Method mode is a nested conversation. JARVIS asks *"Please tell me what do you want to know"*, searches wikiHow for the spoken topic, prints the article to the console, and speaks the article summary. The user can ask several how-to questions without leaving the mode.

**How it is implemented**

1. `search_wikihow(how, max_results=1)` returns the top wikiHow hit.
2. If the result list is empty, JARVIS says it could not find an article and continues the inner loop.
3. `how_to[0].print()` writes the how-to to stdout.
4. `speak(how_to[0].summary)` reads the summary aloud.
5. Any exception is printed and answered with *"Sorry sir, I am not able to answer this at the current moment"*.

**Compatibility patch**

`pywikihow` 0.5.7 can fail when a wikiHow step image tag is missing. `main.py` replaces `HowTo._parse_pictures` with `_wikihow_parse_pictures`, which:

- walks `a.image` tags
- skips missing `<img>` nodes
- stops when the step list is exhausted
- prefers `data-src`, then `src`

This keeps method mode working against current wikiHow HTML.

---

### 4.10 Search mode (Google web search)

**Trigger phrase:** `search mode` (ignored if the utterance also contains `exit`)

**Exit phrase:** `exit search mode`

**What it does**

Search mode is a nested conversation. JARVIS asks *"Please tell me what do you want to search"* and opens a Google results page for each spoken query.

**How it is implemented**

```python
webbrowser.open("https://google.com/search?q=" + ques)
```

The query is concatenated as spoken. Spaces in the transcript are passed through to the URL. Failed recognition (`"none"`) is skipped. Saying **"exit search mode"** returns to the main command loop.

---

### 4.11 Personal MySQL database (contacts)

**Trigger phrases:** `connect to my database`, `connect to database`

**What it does**

JARVIS connects to a local MySQL database named `datatank` and offers to feed or fetch data. The implemented path inserts a new contact after collecting name, surname, mobile number, and bio by voice.

**How it is implemented** — `main.database_connector()`

Connection parameters (hardcoded):

| Parameter | Value |
| --- | --- |
| Host | `localhost` |
| User | `root` |
| Password | *(empty)* |
| Database | `datatank` |

Expected table (from the INSERT statement):

```sql
contacts (
    NAME,
    SURNAME,
    MOBILE_NUMBER,
    bio
)
```

Voice flow:

1. Connect and speak *"Connection successfull"*.
2. Ask whether the user wants to **feed** or **fetch** data.
3. If the reply contains `feed`, ask what to feed.
4. If the reply contains `add a new contact` or `new contact`, prompt for:
   - name
   - surname
   - mobile number
   - bio
5. Execute a parameterized insert and `commit()`.
6. Speak *"Sir your data has been entered..."*.

Fetch logic is present only as commented-out code. A spoken **fetch** request currently connects, asks the feed/fetch question, and then returns to the main loop without reading any rows.

`database_variable` is a module-level flag intended to tell the GUI that the database is online. The GUI checks `main.database_variable == 1` when JARVIS is triggered. `database_connector()` assigns `database_variable = 1` without a `global` declaration, so that assignment creates a local variable and the module-level flag stays `0`. The HUD therefore continues to show **OFFLINE** after a successful connection. `Gui_start.database()` can set the label to `ONLINE`, and the call to that method is commented out in `main.py`.

MySQL must be running locally with the `datatank` database and `contacts` table already created. The application does not create the schema.

---

### 4.12 Shutdown

**Voice trigger:** `go to sleep`

JARVIS speaks a shutdown monologue and calls `exit()`, which terminates the Python process (GUI included).

**GUI trigger:** **SHUT ENGINE**

Closes the `QMainWindow`. The worker thread is not joined explicitly; closing the application ends the Qt event loop.

---

## 5. Voice Command Reference

| Spoken command | Mode | Action |
| --- | --- | --- |
| `open google chrome` / `open chrome` | Main | Open `https://google.com` in the default browser |
| `trigger zoom` / `open zoom` | Main | Launch Zoom from the hardcoded AppData path |
| `check my telegram` / `open telegram` | Main | Launch Telegram if the hardcoded path exists |
| `connect to my database` / `connect to database` | Main | Connect to MySQL `datatank` and start the feed/fetch dialogue |
| `feed` | Database | Ask what to feed |
| `add a new contact` / `new contact` | Database | Collect contact fields by voice and INSERT into `contacts` |
| `method mode` | Main | Enter wikiHow how-to loop |
| *(any how-to question)* | Method mode | Search wikiHow, print the article, speak the summary |
| `exit method mode` | Method mode | Return to the main loop |
| `search mode` | Main | Enter Google search loop |
| *(any search query)* | Search mode | Open Google search results for the query |
| `exit search mode` | Search mode | Return to the main loop |
| `go to sleep` | Main | Speak shutdown lines and exit the process |

Unrecognized speech is treated as `"none"` and the assistant listens again.

---

## 6. Module-Level Implementation Detail

### 6.1 `main.py`

| Symbol | Type | Purpose |
| --- | --- | --- |
| `_wikihow_parse_pictures` | function | Safe replacement for wikiHow step-image parsing |
| `database_variable` | int (`0`) | Intended database-online flag for the GUI |
| `speak(audio)` | function | Blocking SAPI5 TTS |
| `wishme()` | function | Hour-based greeting |
| `database_connector()` | function | MySQL connect + contact insert dialogue |
| `takeCommand()` | function | Microphone capture and Google STT |
| `executer()` | function | Startup speech + infinite command loop |

Imports: `pyttsx3`, `datetime`, `speech_recognition`, `os`, `mysql.connector`, `pywikihow`, `webbrowser`.

`main.py` has no `if __name__ == "__main__"` block. The supported way to run the assistant is through the GUI.

### 6.2 `jarvisgui.py`

| Symbol | Purpose |
| --- | --- |
| `_BASE_DIR` | Directory of `jarvisgui.py` |
| `_gui_image(name)` | Absolute path under `gui_images/` |
| `Ui_MainWindow.setupUi` | Builds every widget |
| `Ui_MainWindow.retranslateUi` | Sets window title and button captions |

Running `jarvisgui.py` directly opens a preview of the layout with GIFs playing. That preview does not start the voice engine.

### 6.3 `Jarvis_brain_gui.py`

| Symbol | Purpose |
| --- | --- |
| `_QT_PLUGIN_DIR` | PyQt5 `Qt5/plugins` path |
| `gui_image(name)` | Same image resolver used by the controller |
| `MainThread` | `QThread` that initializes COM and calls `main.executer()` |
| `StartExe` | Module-level thread instance started by **TRIGGER JARVIS** |
| `Gui_start` | Main window controller |
| `Gui_start.start_gifs` | Loads and starts the three GIF movies |
| `Gui_start.startTask` | HUD update + thread start |
| `Gui_start.database` | Sets the database label to `ONLINE` (currently unused by `main.py`) |

On import, the module creates the Qt application, shows the window, and enters `Gui_App.exec_()`.

---

## 7. GUI Widget Map

| Object name | Widget type | Role |
| --- | --- | --- |
| `backgroud` | `QLabel` + `QMovie` | Full-window animated background |
| `initialising` | `QLabel` + `QMovie` | Initializing banner |
| `voice` | `QLabel` + `QMovie` | Voice waveform animation |
| `datetimebox` | `QLabel` + pixmap | Frame around the clock |
| `datetime` | `QTextBrowser` | Entry-log time (`HH:MM:SS`) written once on trigger |
| `tempbox` | `QLabel` + pixmap | Frame around temperature |
| `temp` | `QTextBrowser` | Shows hardcoded `27°C` |
| `jarvisbox` | `QLabel` + pixmap | Frame around JARVIS status |
| `jarvisstatus` | `QTextBrowser` | `ONLINE` after trigger |
| `databasestatusbox` | `QLabel` + pixmap | Frame around database status |
| `databasestatus` | `QTextBrowser` | `OFFLINE` or `ONLINE` |
| `miscellaneousbox` | `QLabel` + pixmap | Frame around the unused miscellaneous panel |
| `miscellaneous` | `QTextBrowser` | Empty; reserved for extra HUD text |
| `triggerbox` | `QLabel` + pixmap | Frame behind **TRIGGER JARVIS** |
| `triggerjarvis` | `QPushButton` | Starts the assistant |
| `shutbox` | `QLabel` + pixmap | Frame behind **SHUT ENGINE** |
| `shutengine` | `QPushButton` | Closes the window |
| `triggerjarvis_2` … `_5` | `QPushButton` | Decorative labels (DataBase, JARVIS, Entry Log Time, Temperature) |

Typography is **Rockwell Extra Bold**. Status text is green (`rgb(0, 255, 0)`). **TRIGGER JARVIS** is green; **SHUT ENGINE** is red.

The clock is a one-shot timestamp taken at trigger time. A live `QTimer` update is present only as commented-out code in `startTask()`.

---

## 8. Technology Stack

| Layer | Technology | Use in this project |
| --- | --- | --- |
| Language | Python 3.11 | Application runtime (`venv`) |
| GUI | PyQt5 5.15 | Window, widgets, GIF playback, worker thread |
| Speech-to-text | SpeechRecognition 3.18 + PyAudio 0.2.14 | Microphone capture and Google recognition |
| Text-to-speech | pyttsx3 2.99 + SAPI5 | Spoken replies on Windows |
| How-to search | pywikihow 0.5.7 + BeautifulSoup | wikiHow article lookup and summary |
| Database | mysql-connector-python | Local MySQL contact insert |
| Browser | `webbrowser` (stdlib) | Google homepage and search URLs |
| Process launch | `os.startfile` | Zoom and Telegram on Windows |
| COM | `pythoncom` (`pywin32`) | SAPI5 initialization on the Qt worker thread |

Direct application dependencies (beyond the frozen transitive set in `requirements.txt`):

- PyQt5
- SpeechRecognition
- PyAudio
- pyttsx3
- pywikihow
- mysql-connector-python
- pywin32
- beautifulsoup4 (used by pywikihow and the local wikiHow patch)

---

## 9. External Requirements

The assistant is written for **Windows**. Several APIs are Windows-specific: SAPI5, `os.startfile`, and `pythoncom`.

| Requirement | Why it is needed |
| --- | --- |
| Windows | TTS, process launch, and COM initialization |
| Microphone | `takeCommand()` |
| Speakers | `speak()` |
| Internet | Google Speech Recognition, wikiHow, Google search pages |
| Default web browser | Chrome/Google and search-mode commands |
| MySQL Server on `localhost` | Database command |
| Database `datatank` and table `contacts` | Contact insert |
| Zoom at the hardcoded path | Zoom command |
| Telegram at the hardcoded path | Telegram command |
| Rockwell Extra Bold font | HUD labels as designed in Qt Designer |

---

## 10. Data and Control Flow (end to end)

```
User clicks TRIGGER JARVIS
        │
        ▼
HUD: time, ONLINE, OFFLINE/ONLINE, 27°C
        │
        ▼
MainThread → pythoncom.CoInitialize → main.executer()
        │
        ▼
speak(startup) → wishme()
        │
        ▼
┌──────── listen ────────┐
│ takeCommand()          │
│   mic → Google STT     │
│   fail → "none"        │
└───────────┬────────────┘
            │
            ▼
     phrase matching
            │
   ┌────────┼────────────┬──────────────┬─────────────┐
   ▼        ▼            ▼              ▼             ▼
 browser  startfile    MySQL         method mode   search mode
   │        │            │              │             │
   └────────┴────────────┴──────────────┴─────────────┘
            │
            ▼
     speak confirmation / result
            │
            └──► listen again
```

---

## 11. Installation and Usage

### Prerequisites

- Windows 10 or later
- Python 3.11 (the checked-in `venv` is 3.11)
- A microphone and speakers
- Internet access

### Setup

```powershell
cd C:\Users\prath\Desktop\Coding\Jarvis
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

PyAudio is pinned at `0.2.14`. If `pip install PyAudio` fails, install a matching wheel for the local Python version, or use `pipwin` (already listed in `requirements.txt`).

### Optional MySQL setup

```sql
CREATE DATABASE datatank;
USE datatank;
CREATE TABLE contacts (
    NAME VARCHAR(100),
    SURNAME VARCHAR(100),
    MOBILE_NUMBER VARCHAR(20),
    bio VARCHAR(255)
);
```

The connector uses user `root` with an empty password on `localhost`. Adjust `database_connector()` if the local MySQL account differs.

### Run

```powershell
.\venv\Scripts\Activate.ps1
python Jarvis_brain_gui.py
```

1. Wait for the HUD to appear.
2. Click **TRIGGER JARVIS**.
3. Speak a command from the [command reference](#5-voice-command-reference).
4. Say **go to sleep** or click **SHUT ENGINE** to stop.

---

## 12. Current Implementation Limits

These items describe the code as it exists today, so the documentation matches runtime behavior:

- Zoom and Telegram paths are hardcoded to one Windows user profile (`C:\Users\prath\...`).
- Opening “Chrome” opens Google in the default browser.
- Temperature is a constant `27°C`; no sensor or weather API is called.
- The clock is written once when JARVIS is triggered.
- Database fetch, location-log lookup, and the GUI `database()` callback are unfinished or commented out.
- `database_variable` is not updated at module scope, so the HUD database indicator stays `OFFLINE` after a connection.
- Decorative HUD buttons and the miscellaneous panel have no handlers.
- Command matching is substring-based; overlapping phrases in one utterance can fire more than one action.
- There is no wake word. After trigger, JARVIS listens continuously.
- `main.py` is not meant to be launched on its own as the primary entry point; the GUI is.

---

## 13. Design Summary

JARVIS is a Windows desktop assistant with a cinematic PyQt5 HUD and a spoken command loop. The GUI owns presentation and threading. `main.py` owns listening, speaking, and every command. Features that are fully wired today are: voice I/O, time-based greeting, browser open, Zoom/Telegram launch, wikiHow method mode, Google search mode, MySQL contact insert, and voice/GUI shutdown. The HUD, asset loading, and background thread are in place so additional commands and live status updates can be added on the same architecture.
