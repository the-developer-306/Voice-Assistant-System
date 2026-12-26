# Personal notes manager
# Notes are stored in data/notes.csv so they remain available after restart.

import csv
import datetime
import os

from modules.paths import NOTES_FILE, ensure_data_folder
from modules.activity_log import log_activity

NOTES_HEADER = ["note_id", "title", "content", "created_date"]


def create_notes_file_if_missing():
    """Create notes.csv with a header row when the file is absent."""
    ensure_data_folder()
    if os.path.exists(NOTES_FILE):
        return

    try:
        with open(NOTES_FILE, "w", newline="") as notes_file:
            writer = csv.writer(notes_file)
            writer.writerow(NOTES_HEADER)
    except Exception as error:
        print("Unable to create notes file:", error)


def read_all_notes():
    """Read every note from the CSV file and return a list of dictionaries."""
    create_notes_file_if_missing()
    notes = []

    try:
        with open(NOTES_FILE, "r", newline="") as notes_file:
            reader = csv.reader(notes_file)
            next(reader, None)
            for row in reader:
                if len(row) >= 4:
                    note = {
                        "note_id": row[0],
                        "title": row[1],
                        "content": row[2],
                        "created_date": row[3]
                    }
                    notes.append(note)
    except FileNotFoundError:
        print("Notes file was not found.")
    except Exception as error:
        print("Unable to read notes:", error)

    return notes


def write_all_notes(notes):
    """Rewrite the complete notes file. Used after a delete operation."""
    create_notes_file_if_missing()

    try:
        with open(NOTES_FILE, "w", newline="") as notes_file:
            writer = csv.writer(notes_file)
            writer.writerow(NOTES_HEADER)
            for note in notes:
                writer.writerow([
                    note["note_id"],
                    note["title"],
                    note["content"],
                    note["created_date"]
                ])
        return True
    except Exception as error:
        print("Unable to save notes:", error)
        return False


def get_next_note_id():
    """Return the next note ID by checking the highest existing ID."""
    notes = read_all_notes()
    highest_id = 0

    for note in notes:
        if str(note["note_id"]).isdigit():
            current_id = int(note["note_id"])
            if current_id > highest_id:
                highest_id = current_id

    return highest_id + 1


def validate_note(title, content):
    """Check that a note has a title and some content."""
    if title.strip() == "":
        return False, "Note title cannot be empty."
    if content.strip() == "":
        return False, "Note content cannot be empty."
    return True, "Valid note"


def create_note(title, content):
    """Add a new note to the CSV file."""
    is_valid, message = validate_note(title, content)
    if not is_valid:
        log_activity("Note creation attempted", "Failed")
        return False, message

    create_notes_file_if_missing()
    note_id = get_next_note_id()
    created_date = datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        with open(NOTES_FILE, "a", newline="") as notes_file:
            writer = csv.writer(notes_file)
            writer.writerow([note_id, title.strip(), content.strip(), created_date])
        log_activity("Note created", "Success")
        return True, "Note created successfully."
    except Exception as error:
        log_activity("Note creation attempted", "Failed")
        return False, "Unable to create note: " + str(error)


def search_notes(keyword):
    """Search notes by title or by a keyword in the content."""
    keyword = keyword.strip().lower()
    if keyword == "":
        return False, "Please enter a title or keyword to search.", []

    notes = read_all_notes()
    matching_notes = []

    for note in notes:
        title_text = note["title"].lower()
        content_text = note["content"].lower()
        if keyword in title_text or keyword in content_text:
            matching_notes.append(note)

    if len(matching_notes) == 0:
        return True, "No matching notes were found.", matching_notes
    return True, "Matching notes found.", matching_notes


def get_note_by_id(note_id):
    """Return one note using its note ID."""
    notes = read_all_notes()
    for note in notes:
        if str(note["note_id"]) == str(note_id):
            return note
    return None


def delete_note(note_id):
    """Delete a note after confirming that the ID exists."""
    notes = read_all_notes()
    remaining_notes = []
    found = False

    for note in notes:
        if str(note["note_id"]) == str(note_id):
            found = True
        else:
            remaining_notes.append(note)

    if not found:
        log_activity("Note delete attempted", "Failed")
        return False, "No note exists with that ID."

    saved = write_all_notes(remaining_notes)
    if saved:
        log_activity("Note deleted", "Success")
        return True, "Note deleted successfully."

    log_activity("Note delete attempted", "Failed")
    return False, "Unable to delete the note."


def format_note(note):
    """Return one note as readable text."""
    text = (
        "ID: " + str(note["note_id"]) +
        " | Title: " + str(note["title"]) +
        " | Date: " + str(note["created_date"]) +
        "\n" + str(note["content"])
    )
    return text


def format_note_list(notes):
    """Return all notes as multi-line text."""
    if len(notes) == 0:
        return "No notes are saved."

    blocks = []
    for note in notes:
        blocks.append(format_note(note))
        blocks.append("-" * 40)
    return "\n".join(blocks)
