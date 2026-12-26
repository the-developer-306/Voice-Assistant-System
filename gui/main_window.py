# Main GUI window for JAARVIS.
# This file keeps the original HUD and connects the new feature buttons.

import datetime
import os
import sys

import PyQt5

_QT_PLUGIN_DIR = os.path.join(os.path.dirname(PyQt5.__file__), "Qt5", "plugins")
os.environ["QT_PLUGIN_PATH"] = _QT_PLUGIN_DIR

from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton

from gui.gui_design import Ui_MainWindow
from gui.dialogs import (
    ActivityLogDialog,
    ContactsDialog,
    HelpDialog,
    NotesDialog,
    SystemInfoDialog
)
from modules.activity_log import log_activity
from modules.app_bridge import set_gui_handler, set_status_handler
from modules.commands import executer, database_variable
from database.connection import is_database_online

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def gui_image(name):
    return os.path.join(BASE_DIR, "gui_images", name)


class MainThread(QThread):
    def __init__(self):
        super(MainThread, self).__init__()

    def run(self):
        import pythoncom
        pythoncom.CoInitialize()
        executer()


class Gui_start(QMainWindow):
    # Signals let the voice thread ask the GUI to open a window safely.
    panel_requested = pyqtSignal(str)
    status_requested = pyqtSignal(str)

    def __init__(self):
        super().__init__()

        self.gui = Ui_MainWindow()
        self.gui.setupUi(self)
        self.setWindowTitle("JAARVIS")
        self.voice_thread = None
        self.start_gifs()
        self.add_feature_controls()

        self.gui.triggerJAARVIS.clicked.connect(self.startTask)
        self.gui.shutengine.clicked.connect(self.close)
        self.gui.triggerJAARVIS_2.clicked.connect(self.open_contacts_window)
        self.gui.triggerJAARVIS_3.clicked.connect(self.open_help_window)
        self.gui.triggerJAARVIS_4.clicked.connect(self.open_activity_window)
        self.gui.triggerJAARVIS_5.clicked.connect(self.open_system_window)
        self.fit_window_to_screen()

        self.panel_requested.connect(self.open_requested_panel)
        self.status_requested.connect(self.show_status_message)

        set_gui_handler(self.request_panel_from_voice)
        set_status_handler(self.request_status_from_voice)

        log_activity("Application launched", "Success")

    def add_feature_controls(self):
        """Add working buttons for the new JAARVIS 2.0 features."""
        button_style = (
            "background-color: rgba(0, 20, 10, 160);"
            "color: rgb(0, 255, 0);"
            "font: 81 11pt \"Rockwell Extra Bold\";"
            "border: 1px solid rgb(0, 180, 0);"
        )

        self.contacts_button = QPushButton("CONTACTS", self.gui.centralwidget)
        self.notes_button = QPushButton("NOTES", self.gui.centralwidget)
        self.activity_button = QPushButton("ACTIVITY LOG", self.gui.centralwidget)
        self.system_button = QPushButton("SYSTEM INFO", self.gui.centralwidget)
        self.help_button = QPushButton("HELP", self.gui.centralwidget)

        self.contacts_button.setGeometry(40, 640, 150, 40)
        self.notes_button.setGeometry(200, 640, 150, 40)
        self.activity_button.setGeometry(360, 640, 170, 40)
        self.system_button.setGeometry(540, 640, 160, 40)
        self.help_button.setGeometry(710, 640, 120, 40)

        self.contacts_button.setStyleSheet(button_style)
        self.notes_button.setStyleSheet(button_style)
        self.activity_button.setStyleSheet(button_style)
        self.system_button.setStyleSheet(button_style)
        self.help_button.setStyleSheet(button_style)

        self.contacts_button.clicked.connect(self.open_contacts_window)
        self.notes_button.clicked.connect(self.open_notes_window)
        self.activity_button.clicked.connect(self.open_activity_window)
        self.system_button.clicked.connect(self.open_system_window)
        self.help_button.clicked.connect(self.open_help_window)

        self.contacts_button.raise_()
        self.notes_button.raise_()
        self.activity_button.raise_()
        self.system_button.raise_()
        self.help_button.raise_()

        menu_bar = self.menuBar()
        menu_bar.setStyleSheet("background-color: rgb(8, 16, 24); color: rgb(0, 255, 0);")
        features_menu = menu_bar.addMenu("Features")
        features_menu.addAction("Contacts", self.open_contacts_window)
        features_menu.addAction("Notes", self.open_notes_window)
        features_menu.addAction("Activity Log", self.open_activity_window)
        features_menu.addAction("System Information", self.open_system_window)
        features_menu.addAction("Help", self.open_help_window)

    def fit_window_to_screen(self):
        """Keep the original HUD, but fit the window onto the current screen."""
        screen = QApplication.primaryScreen().availableGeometry()
        width = self.width()
        height = self.height()
        if width > screen.width():
            width = screen.width()
        if height > screen.height():
            height = screen.height()
        self.resize(width, height)

        # On smaller screens the original right-side buttons can fall outside the window.
        if screen.width() < 1900:
            self.gui.triggerbox.setGeometry(40, 700, 370, 84)
            self.gui.triggerJAARVIS.setGeometry(78, 716, 292, 42)
            self.gui.shutbox.setGeometry(430, 700, 370, 84)
            self.gui.shutengine.setGeometry(468, 716, 292, 42)
            self.gui.triggerbox.raise_()
            self.gui.triggerJAARVIS.raise_()
            self.gui.shutbox.raise_()
            self.gui.shutengine.raise_()

    def start_gifs(self):
        self.gui.label1 = QtGui.QMovie(gui_image("system initialising.gif"))
        self.gui.initialising.setMovie(self.gui.label1)
        self.gui.label1.start()

        self.gui.label2 = QtGui.QMovie(gui_image("background.gif"))
        self.gui.backgroud.setMovie(self.gui.label2)
        self.gui.label2.start()

        self.gui.label3 = QtGui.QMovie(gui_image("tumblr_nrqm32yH3W1r6xm5co1_640.gif"))
        self.gui.voice.setMovie(self.gui.label3)
        self.gui.label3.start()

    def startTask(self):
        self.start_gifs()

        tnow = datetime.datetime.now().strftime("%H:%M:%S")
        self.gui.datetime.setText(tnow)

        self.gui.JAARVISstatus.setText("ONLINE")
        self.gui.temp.setText("27°C")

        if is_database_online() or database_variable == 1:
            self.gui.databasestatus.setText("ONLINE")
        else:
            self.gui.databasestatus.setText("OFFLINE")

        if self.voice_thread is not None and self.voice_thread.isRunning():
            self.show_status_message("JAARVIS is already running")
            return

        self.voice_thread = MainThread()
        self.voice_thread.start()
        self.show_status_message("JAARVIS triggered")

    def database(self):
        self.gui.databasestatus.setText("ONLINE")

    def show_status_message(self, message):
        self.gui.miscellaneous.setText(message)
        if is_database_online():
            self.gui.databasestatus.setText("ONLINE")

    def request_panel_from_voice(self, panel_name):
        self.panel_requested.emit(panel_name)

    def request_status_from_voice(self, message):
        self.status_requested.emit(message)

    def open_requested_panel(self, panel_name):
        if panel_name == "contacts":
            self.open_contacts_window()
        elif panel_name == "contacts_add":
            self.open_contacts_window("add")
        elif panel_name == "contacts_search":
            self.open_contacts_window("search")
        elif panel_name == "contacts_update":
            self.open_contacts_window("update")
        elif panel_name == "contacts_delete":
            self.open_contacts_window("delete")
        elif panel_name == "notes":
            self.open_notes_window()
        elif panel_name == "notes_create":
            self.open_notes_window("create")
        elif panel_name == "notes_search":
            self.open_notes_window("search")
        elif panel_name == "notes_delete":
            self.open_notes_window("delete")
        elif panel_name == "activity":
            self.open_activity_window()
        elif panel_name == "system":
            self.open_system_window()
        elif panel_name == "help":
            self.open_help_window()

    def open_contacts_window(self, start_mode="view"):
        dialog = ContactsDialog(self, start_mode)
        dialog.exec_()
        if is_database_online():
            self.gui.databasestatus.setText("ONLINE")
        else:
            self.gui.databasestatus.setText("OFFLINE")

    def open_notes_window(self, start_mode="view"):
        dialog = NotesDialog(self, start_mode)
        dialog.exec_()

    def open_activity_window(self):
        dialog = ActivityLogDialog(self)
        dialog.exec_()

    def open_system_window(self):
        dialog = SystemInfoDialog(self)
        dialog.exec_()
        log_activity("System information requested", "Success")

    def open_help_window(self):
        dialog = HelpDialog(self)
        dialog.exec_()
        log_activity("Help requested", "Success")


def run_application():
    """Create the Qt application and show the JAARVIS window."""
    gui_app = QApplication(sys.argv)
    gui_app.addLibraryPath(_QT_PLUGIN_DIR)
    gui_JAARVIS = Gui_start()
    gui_JAARVIS.show()
    sys.exit(gui_app.exec_())
