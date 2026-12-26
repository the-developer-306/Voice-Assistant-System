# JAARVIS 2.0 — Viva Guide

This note explains the new modules in simple CBSE Class XII language.

## 1. `database/connection.py`

**Purpose:** Open and close the MySQL connection.

**Important functions**

- `load_db_config()` reads `host`, `user`, `password` and `database` from a text file using `open()`, `readlines()` and string splitting.
- `get_connection()` calls `mysql.connector.connect()` and returns `None` if MySQL is not available.
- `close_connection()` closes the cursor and the connection.
- `ensure_contacts_table()` creates the contacts table if needed and adds `CONTACT_ID` when an older table does not have it.

**Concepts:** file handling, dictionaries, exception handling, Python-MySQL connectivity.

## 2. `modules/contacts.py`

**Purpose:** Perform CRUD operations on the `contacts` table.

**Important functions**

- `validate_contact()` checks name, surname and mobile number with `if` conditions and a `for` loop.
- `add_contact()` uses `INSERT` with `%s` placeholders.
- `get_all_contacts()` uses `SELECT` and `fetchall()`.
- `search_contacts()` uses `SELECT ... WHERE ... LIKE %s`.
- `update_contact()` uses `UPDATE ... WHERE CONTACT_ID = %s`.
- `delete_contact()` uses `DELETE ... WHERE CONTACT_ID = %s`.
- `get_contact_count()` uses the aggregate function `COUNT(*)`.

**Concepts:** functions, lists, dictionaries, SQL, parameterised queries, exception handling.

## 3. `modules/notes.py`

**Purpose:** Store personal notes in `data/notes.csv`.

**Important functions**

- `create_notes_file_if_missing()` creates the CSV file with a header.
- `read_all_notes()` uses `csv.reader()`.
- `create_note()` uses `csv.writer()` in append mode.
- `search_notes()` checks whether a keyword is present in the title or content.
- `delete_note()` rebuilds the file without the selected note.

**Concepts:** CSV file handling, lists, loops, string methods such as `lower()` and `strip()`.

## 4. `modules/activity_log.py`

**Purpose:** Record important actions in `data/activity_log.csv`.

**Important functions**

- `log_activity()` appends one row with ID, activity, date, time and status.
- `get_recent_logs()` returns the latest records.
- `format_complete_log()` returns the full log as text.

**Concepts:** `csv.writer()`, append mode, date and time, exception handling.

## 5. `modules/system_info.py`

**Purpose:** Collect basic computer information.

**Important functions**

- `get_system_information()` uses `platform` and `socket`.
- `format_system_information()` returns the details as organised text.

**Concepts:** built-in modules, dictionaries, return values.

## 6. `modules/help.py`

**Purpose:** Keep one list of supported commands.

**Important functions**

- `get_help_text()` builds the full help screen.
- `get_short_help_speech()` returns a short spoken introduction.

**Concepts:** lists, dictionaries, loops, string joining.

## 7. `modules/commands.py`

**Purpose:** Match a spoken sentence and call the correct function.

The command loop uses `if` / `elif` / `else`. Longer phrases such as `search my notes` are checked before shorter phrases such as `search mode`.

## 8. GUI files

- `gui/main_window.py` keeps the original HUD and opens the new windows.
- `gui/dialogs.py` contains the contact, notes, activity, system and help windows.

Voice commands that need typing open these windows instead of forcing the whole operation through speech recognition.
