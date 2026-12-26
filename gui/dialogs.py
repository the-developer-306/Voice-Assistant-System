# Dialog windows for contacts, notes, activity log, system information and help.
# These windows keep the original HUD unchanged and collect longer input
# that is awkward to enter only by speech.

from PyQt5 import QtWidgets, QtCore

from modules.activity_log import format_complete_log, format_recent_logs, read_all_logs, get_recent_logs
from modules.contacts import (
    add_contact,
    delete_contact,
    get_all_contacts,
    search_contacts,
    update_contact
)
from modules.help import get_help_text
from modules.notes import create_note, delete_note, read_all_notes, search_notes
from modules.system_info import format_system_information

DIALOG_STYLE = """
QDialog {
    background-color: rgb(8, 16, 24);
    color: rgb(0, 255, 0);
    font-family: "Rockwell Extra Bold";
}
QLabel, QLineEdit, QTextEdit, QTableWidget, QHeaderView::section {
    color: rgb(0, 255, 0);
    font-family: "Rockwell Extra Bold";
}
QLineEdit, QTextEdit, QTableWidget {
    background-color: rgb(0, 20, 20);
    border: 1px solid rgb(0, 180, 0);
}
QPushButton {
    background-color: rgb(0, 40, 20);
    color: rgb(0, 255, 0);
    border: 1px solid rgb(0, 180, 0);
    padding: 6px;
    font-family: "Rockwell Extra Bold";
}
"""


def show_message(parent, title, message):
    """Show a simple information box."""
    QtWidgets.QMessageBox.information(parent, title, message)


def ask_confirmation(parent, title, message):
    """Ask the user to confirm a delete action."""
    answer = QtWidgets.QMessageBox.question(
        parent,
        title,
        message,
        QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
    )
    if answer == QtWidgets.QMessageBox.Yes:
        return True
    return False


class ContactsDialog(QtWidgets.QDialog):
    """Window used to add, view, search, update and delete contacts."""

    def __init__(self, parent=None, start_mode="view"):
        super().__init__(parent)
        self.setWindowTitle("JAARVIS Contact Management")
        self.resize(820, 560)
        self.setStyleSheet(DIALOG_STYLE)
        self.selected_contact_id = None
        self.build_ui()
        self.load_all_contacts()

        if start_mode == "add":
            self.name_input.setFocus()
        elif start_mode == "search":
            self.search_input.setFocus()
        elif start_mode == "update":
            self.search_input.setFocus()
        elif start_mode == "delete":
            self.search_input.setFocus()

    def build_ui(self):
        layout = QtWidgets.QVBoxLayout()

        title = QtWidgets.QLabel("Contact Management")
        title.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(title)

        form_layout = QtWidgets.QGridLayout()
        self.name_input = QtWidgets.QLineEdit()
        self.surname_input = QtWidgets.QLineEdit()
        self.mobile_input = QtWidgets.QLineEdit()
        self.bio_input = QtWidgets.QLineEdit()
        self.search_input = QtWidgets.QLineEdit()

        form_layout.addWidget(QtWidgets.QLabel("First Name"), 0, 0)
        form_layout.addWidget(self.name_input, 0, 1)
        form_layout.addWidget(QtWidgets.QLabel("Surname"), 1, 0)
        form_layout.addWidget(self.surname_input, 1, 1)
        form_layout.addWidget(QtWidgets.QLabel("Mobile Number"), 2, 0)
        form_layout.addWidget(self.mobile_input, 2, 1)
        form_layout.addWidget(QtWidgets.QLabel("Bio"), 3, 0)
        form_layout.addWidget(self.bio_input, 3, 1)
        form_layout.addWidget(QtWidgets.QLabel("Search"), 4, 0)
        form_layout.addWidget(self.search_input, 4, 1)
        layout.addLayout(form_layout)

        button_layout = QtWidgets.QHBoxLayout()
        self.add_button = QtWidgets.QPushButton("Add Contact")
        self.show_button = QtWidgets.QPushButton("Show All")
        self.search_button = QtWidgets.QPushButton("Search")
        self.update_button = QtWidgets.QPushButton("Update Selected")
        self.delete_button = QtWidgets.QPushButton("Delete Selected")
        self.clear_button = QtWidgets.QPushButton("Clear Form")

        self.add_button.clicked.connect(self.add_contact_clicked)
        self.show_button.clicked.connect(self.load_all_contacts)
        self.search_button.clicked.connect(self.search_contacts_clicked)
        self.update_button.clicked.connect(self.update_contact_clicked)
        self.delete_button.clicked.connect(self.delete_contact_clicked)
        self.clear_button.clicked.connect(self.clear_form)

        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.show_button)
        button_layout.addWidget(self.search_button)
        button_layout.addWidget(self.update_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.clear_button)
        layout.addLayout(button_layout)

        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["ID", "First Name", "Surname", "Mobile Number", "Bio"]
        )
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.cellClicked.connect(self.contact_selected)
        layout.addWidget(self.table)

        self.status_label = QtWidgets.QLabel("Select a row to update or delete a contact.")
        layout.addWidget(self.status_label)

        close_button = QtWidgets.QPushButton("Close")
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)

        self.setLayout(layout)

    def fill_table(self, contacts):
        self.table.setRowCount(0)
        row_number = 0
        for contact in contacts:
            self.table.insertRow(row_number)
            self.table.setItem(row_number, 0, QtWidgets.QTableWidgetItem(str(contact["contact_id"])))
            self.table.setItem(row_number, 1, QtWidgets.QTableWidgetItem(str(contact["name"])))
            self.table.setItem(row_number, 2, QtWidgets.QTableWidgetItem(str(contact["surname"])))
            self.table.setItem(row_number, 3, QtWidgets.QTableWidgetItem(str(contact["mobile_number"])))
            bio_text = contact["bio"]
            if bio_text is None:
                bio_text = ""
            self.table.setItem(row_number, 4, QtWidgets.QTableWidgetItem(str(bio_text)))
            row_number = row_number + 1

    def load_all_contacts(self):
        success, message, contacts = get_all_contacts()
        self.status_label.setText(message)
        if success:
            self.fill_table(contacts)
        else:
            self.fill_table([])
            show_message(self, "Database", message)

    def search_contacts_clicked(self):
        search_text = self.search_input.text()
        success, message, contacts = search_contacts(search_text)
        self.status_label.setText(message)
        if success:
            self.fill_table(contacts)
            if len(contacts) == 0:
                show_message(self, "Search Contact", message)
        else:
            show_message(self, "Search Contact", message)

    def contact_selected(self, row, column):
        id_item = self.table.item(row, 0)
        if id_item is None:
            return
        self.selected_contact_id = int(id_item.text())
        self.name_input.setText(self.table.item(row, 1).text())
        self.surname_input.setText(self.table.item(row, 2).text())
        self.mobile_input.setText(self.table.item(row, 3).text())
        self.bio_input.setText(self.table.item(row, 4).text())
        self.status_label.setText("Selected contact ID " + str(self.selected_contact_id))

    def clear_form(self):
        self.selected_contact_id = None
        self.name_input.clear()
        self.surname_input.clear()
        self.mobile_input.clear()
        self.bio_input.clear()
        self.status_label.setText("Form cleared.")

    def add_contact_clicked(self):
        success, message = add_contact(
            self.name_input.text(),
            self.surname_input.text(),
            self.mobile_input.text(),
            self.bio_input.text()
        )
        show_message(self, "Add Contact", message)
        if success:
            self.clear_form()
            self.load_all_contacts()

    def update_contact_clicked(self):
        if self.selected_contact_id is None:
            show_message(self, "Update Contact", "Please select a contact from the table first.")
            return

        success, message = update_contact(
            self.selected_contact_id,
            self.name_input.text(),
            self.surname_input.text(),
            self.mobile_input.text(),
            self.bio_input.text()
        )
        show_message(self, "Update Contact", message)
        if success:
            self.load_all_contacts()

    def delete_contact_clicked(self):
        if self.selected_contact_id is None:
            show_message(self, "Delete Contact", "Please select a contact from the table first.")
            return

        confirmed = ask_confirmation(
            self,
            "Delete Contact",
            "Are you sure you want to delete contact ID " + str(self.selected_contact_id) + "?"
        )
        if not confirmed:
            self.status_label.setText("Delete cancelled.")
            return

        success, message = delete_contact(self.selected_contact_id)
        show_message(self, "Delete Contact", message)
        if success:
            self.clear_form()
            self.load_all_contacts()


class NotesDialog(QtWidgets.QDialog):
    """Window used to create, view, search and delete notes."""

    def __init__(self, parent=None, start_mode="view"):
        super().__init__(parent)
        self.setWindowTitle("JAARVIS Personal Notes")
        self.resize(760, 560)
        self.setStyleSheet(DIALOG_STYLE)
        self.selected_note_id = None
        self.build_ui()
        self.load_all_notes()

        if start_mode == "create":
            self.title_input.setFocus()
        elif start_mode == "search":
            self.search_input.setFocus()
        elif start_mode == "delete":
            self.table.setFocus()

    def build_ui(self):
        layout = QtWidgets.QVBoxLayout()
        title = QtWidgets.QLabel("Personal Notes Manager")
        title.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(title)

        form_layout = QtWidgets.QGridLayout()
        self.title_input = QtWidgets.QLineEdit()
        self.content_input = QtWidgets.QTextEdit()
        self.search_input = QtWidgets.QLineEdit()
        form_layout.addWidget(QtWidgets.QLabel("Title"), 0, 0)
        form_layout.addWidget(self.title_input, 0, 1)
        form_layout.addWidget(QtWidgets.QLabel("Content"), 1, 0)
        form_layout.addWidget(self.content_input, 1, 1)
        form_layout.addWidget(QtWidgets.QLabel("Search"), 2, 0)
        form_layout.addWidget(self.search_input, 2, 1)
        layout.addLayout(form_layout)

        button_layout = QtWidgets.QHBoxLayout()
        self.create_button = QtWidgets.QPushButton("Create Note")
        self.show_button = QtWidgets.QPushButton("Show All")
        self.search_button = QtWidgets.QPushButton("Search")
        self.delete_button = QtWidgets.QPushButton("Delete Selected")
        self.clear_button = QtWidgets.QPushButton("Clear Form")

        self.create_button.clicked.connect(self.create_note_clicked)
        self.show_button.clicked.connect(self.load_all_notes)
        self.search_button.clicked.connect(self.search_notes_clicked)
        self.delete_button.clicked.connect(self.delete_note_clicked)
        self.clear_button.clicked.connect(self.clear_form)

        button_layout.addWidget(self.create_button)
        button_layout.addWidget(self.show_button)
        button_layout.addWidget(self.search_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.clear_button)
        layout.addLayout(button_layout)

        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Title", "Content", "Date"])
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.cellClicked.connect(self.note_selected)
        layout.addWidget(self.table)

        self.status_label = QtWidgets.QLabel("Notes are saved in data/notes.csv")
        layout.addWidget(self.status_label)

        close_button = QtWidgets.QPushButton("Close")
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)
        self.setLayout(layout)

    def fill_table(self, notes):
        self.table.setRowCount(0)
        row_number = 0
        for note in notes:
            self.table.insertRow(row_number)
            self.table.setItem(row_number, 0, QtWidgets.QTableWidgetItem(str(note["note_id"])))
            self.table.setItem(row_number, 1, QtWidgets.QTableWidgetItem(str(note["title"])))
            self.table.setItem(row_number, 2, QtWidgets.QTableWidgetItem(str(note["content"])))
            self.table.setItem(row_number, 3, QtWidgets.QTableWidgetItem(str(note["created_date"])))
            row_number = row_number + 1

    def load_all_notes(self):
        notes = read_all_notes()
        self.fill_table(notes)
        if len(notes) == 0:
            self.status_label.setText("No notes are saved.")
        else:
            self.status_label.setText("Showing " + str(len(notes)) + " note(s).")

    def search_notes_clicked(self):
        success, message, notes = search_notes(self.search_input.text())
        self.status_label.setText(message)
        if success:
            self.fill_table(notes)
            if len(notes) == 0:
                show_message(self, "Search Notes", message)
        else:
            show_message(self, "Search Notes", message)

    def note_selected(self, row, column):
        id_item = self.table.item(row, 0)
        if id_item is None:
            return
        self.selected_note_id = id_item.text()
        self.title_input.setText(self.table.item(row, 1).text())
        self.content_input.setPlainText(self.table.item(row, 2).text())
        self.status_label.setText("Selected note ID " + str(self.selected_note_id))

    def clear_form(self):
        self.selected_note_id = None
        self.title_input.clear()
        self.content_input.clear()
        self.status_label.setText("Form cleared.")

    def create_note_clicked(self):
        success, message = create_note(
            self.title_input.text(),
            self.content_input.toPlainText()
        )
        show_message(self, "Create Note", message)
        if success:
            self.clear_form()
            self.load_all_notes()

    def delete_note_clicked(self):
        if self.selected_note_id is None:
            show_message(self, "Delete Note", "Please select a note from the table first.")
            return

        confirmed = ask_confirmation(
            self,
            "Delete Note",
            "Are you sure you want to delete note ID " + str(self.selected_note_id) + "?"
        )
        if not confirmed:
            self.status_label.setText("Delete cancelled.")
            return

        success, message = delete_note(self.selected_note_id)
        show_message(self, "Delete Note", message)
        if success:
            self.clear_form()
            self.load_all_notes()


class ActivityLogDialog(QtWidgets.QDialog):
    """Window used to view recent or complete activity records."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JAARVIS Activity Log")
        self.resize(820, 520)
        self.setStyleSheet(DIALOG_STYLE)
        self.build_ui()
        self.show_recent_logs()

    def build_ui(self):
        layout = QtWidgets.QVBoxLayout()
        title = QtWidgets.QLabel("Activity Log")
        title.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(title)

        button_layout = QtWidgets.QHBoxLayout()
        recent_button = QtWidgets.QPushButton("Show Recent Activity")
        complete_button = QtWidgets.QPushButton("Show Complete Log")
        recent_button.clicked.connect(self.show_recent_logs)
        complete_button.clicked.connect(self.show_complete_logs)
        button_layout.addWidget(recent_button)
        button_layout.addWidget(complete_button)
        layout.addLayout(button_layout)

        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Activity", "Date", "Time", "Status"])
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.table)

        self.details = QtWidgets.QTextEdit()
        self.details.setReadOnly(True)
        layout.addWidget(self.details)

        close_button = QtWidgets.QPushButton("Close")
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)
        self.setLayout(layout)

    def fill_table(self, records):
        self.table.setRowCount(0)
        row_number = 0
        for record in records:
            self.table.insertRow(row_number)
            self.table.setItem(row_number, 0, QtWidgets.QTableWidgetItem(str(record["log_id"])))
            self.table.setItem(row_number, 1, QtWidgets.QTableWidgetItem(str(record["activity"])))
            self.table.setItem(row_number, 2, QtWidgets.QTableWidgetItem(str(record["date"])))
            self.table.setItem(row_number, 3, QtWidgets.QTableWidgetItem(str(record["time"])))
            self.table.setItem(row_number, 4, QtWidgets.QTableWidgetItem(str(record["status"])))
            row_number = row_number + 1

    def show_recent_logs(self):
        records = get_recent_logs(10)
        self.fill_table(records)
        self.details.setPlainText(format_recent_logs(10))

    def show_complete_logs(self):
        records = read_all_logs()
        self.fill_table(records)
        self.details.setPlainText(format_complete_log())


class SystemInfoDialog(QtWidgets.QDialog):
    """Window used to display basic computer information."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JAARVIS System Information")
        self.resize(620, 320)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QtWidgets.QVBoxLayout()
        title = QtWidgets.QLabel("System Information")
        title.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(title)

        self.info_box = QtWidgets.QTextEdit()
        self.info_box.setReadOnly(True)
        self.info_box.setPlainText(format_system_information())
        layout.addWidget(self.info_box)

        close_button = QtWidgets.QPushButton("Close")
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)
        self.setLayout(layout)


class HelpDialog(QtWidgets.QDialog):
    """Window used to display the supported command list."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JAARVIS Help")
        self.resize(760, 560)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QtWidgets.QVBoxLayout()
        title = QtWidgets.QLabel("Available Commands")
        title.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(title)

        self.help_box = QtWidgets.QTextEdit()
        self.help_box.setReadOnly(True)
        self.help_box.setPlainText(get_help_text())
        layout.addWidget(self.help_box)

        close_button = QtWidgets.QPushButton("Close")
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)
        self.setLayout(layout)
