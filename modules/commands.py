# Command processing module
# Matches spoken phrases and calls the correct user-defined function.

import os
import webbrowser

from pywikihow import search_wikihow, HowTo

from database.connection import get_connection, close_connection, is_database_online
from modules.activity_log import log_activity, format_recent_logs
from modules.app_bridge import open_gui_panel, update_status
from modules.contacts import (
    add_contact,
    format_contact_list,
    get_all_contacts,
    get_contact_count
)
from modules.help import get_short_help_speech
from modules.notes import format_note_list, read_all_notes
from modules.system_info import format_system_information, get_short_system_summary
from modules.voice import speak, takeCommand, wishme

# Kept so older GUI code can still read a database flag if needed.
database_variable = 0


def _wikihow_parse_pictures(self, soup):
    """Safe replacement for wikiHow step-image parsing."""
    count = 0
    for html in soup.find_all("a", {"class": "image"}):
        img = html.find("img")
        if img is None or count >= len(self._steps):
            continue
        self._steps[count]._picture = img.get("data-src") or img.get("src")
        count += 1


HowTo._parse_pictures = _wikihow_parse_pictures


def mark_database_status():
    """Update the module-level database flag used by the HUD."""
    global database_variable
    if is_database_online():
        database_variable = 1
    else:
        database_variable = 0


def get_user_home_path(*parts):
    """Build a path inside the current Windows user profile."""
    home_folder = os.path.expanduser("~")
    full_path = home_folder
    for part in parts:
        full_path = os.path.join(full_path, part)
    return full_path


def open_google_chrome():
    """Open Google in the default web browser."""
    speak("Sir opening google chrome")
    webbrowser.open("https://google.com")
    log_activity("Application opened: Google Chrome", "Success")
    update_status("Opened Google Chrome")


def open_zoom():
    """Launch Zoom from the current user's AppData folder."""
    speak("Sir opening your zoom application")
    zoom_path = get_user_home_path("AppData", "Roaming", "Zoom", "bin", "Zoom.exe")
    try:
        if os.path.exists(zoom_path):
            os.startfile(zoom_path)
            log_activity("Application opened: Zoom", "Success")
            update_status("Opened Zoom")
        else:
            speak("Sir Zoom is not installed at the expected location")
            log_activity("Application opened: Zoom", "Failed")
            update_status("Zoom was not found")
    except Exception as error:
        print(error)
        speak("Sir I could not open Zoom")
        log_activity("Application opened: Zoom", "Failed")


def open_telegram():
    """Launch Telegram if the executable exists."""
    speak("Sir checking your telegram")
    telegram_path = get_user_home_path(
        "AppData", "Roaming", "Telegram Desktop", "Telegram.exe"
    )
    try:
        if os.path.exists(telegram_path):
            os.startfile(telegram_path)
            log_activity("Application opened: Telegram", "Success")
            update_status("Opened Telegram")
        else:
            speak("Sir Telegram is not installed at the expected location")
            log_activity("Application opened: Telegram", "Failed")
            update_status("Telegram was not found")
    except Exception as error:
        print(error)
        speak("Sir I could not open Telegram")
        log_activity("Application opened: Telegram", "Failed")


def connect_to_database():
    """Connect to MySQL and report the result."""
    speak("Sir connecting to your database")
    connection = get_connection()
    mark_database_status()

    if connection is None:
        speak("Sir I could not connect to the database. Please check MySQL and the configuration file.")
        log_activity("Database connection attempted", "Failed")
        update_status("Database OFFLINE")
        return

    close_connection(connection)
    speak("Connection successfull")
    speak("Sir your personal database is now online. You can add, view, search, update or delete contacts.")
    log_activity("Database connection established", "Success")
    update_status("Database ONLINE")

    # Keep the older feed dialogue available after a successful connection.
    speak("Please tell me whether you have to fetch or feed data in your database?")
    feed_fetch_choice = takeCommand()
    if feed_fetch_choice == "none":
        return

    if "feed" in feed_fetch_choice or "add" in feed_fetch_choice:
        speak("Sir what exactly you have to feed")
        user_choice = takeCommand()
        if user_choice == "none":
            return
        if "add a new contact" in user_choice or "new contact" in user_choice or "add a contact" in user_choice:
            handle_add_contact()
    elif "fetch" in feed_fetch_choice or "show" in feed_fetch_choice:
        handle_show_contacts()


def collect_contact_by_voice():
    """Collect contact fields by speech when the GUI form is not available."""
    speak("Sir please tell the name of the person")
    name = takeCommand()
    speak("Sir please tell the surname of that person")
    surname = takeCommand()
    speak("Sir please tell the mobile number of that person")
    mobile_number = takeCommand()
    speak("Sir please tell the bio of that person")
    bio = takeCommand()

    if name == "none" or surname == "none" or mobile_number == "none":
        speak("Sir I could not collect the contact details.")
        return

    if bio == "none":
        bio = ""

    success, message = add_contact(name, surname, mobile_number, bio)
    speak(message)


def handle_add_contact():
    """Add a contact. Prefer the GUI form for longer input."""
    opened = open_gui_panel("contacts_add")
    if opened:
        speak("Sir please enter the contact details in the contact window.")
        update_status("Contact form opened")
    else:
        collect_contact_by_voice()


def handle_show_contacts():
    """Display all contacts in the GUI and speak a short summary."""
    success, message, contacts = get_all_contacts()
    open_gui_panel("contacts")
    if not success:
        speak(message)
        update_status(message)
        return

    count_success, count_message, count = get_contact_count()
    if count_success:
        speak("Sir there are " + str(count) + " contacts in your database.")
    else:
        speak(message)

    print(format_contact_list(contacts))
    update_status("Displayed contacts")


def handle_search_contact():
    """Open contact search in the GUI."""
    opened = open_gui_panel("contacts_search")
    if opened:
        speak("Sir please type the name, surname or mobile number in the contact window.")
    else:
        speak("Please say the name, surname or mobile number to search")
        search_text = takeCommand()
        if search_text == "none":
            speak("Sir I could not hear the search text.")
            return
        from modules.contacts import search_contacts
        success, message, contacts = search_contacts(search_text)
        speak(message)
        print(format_contact_list(contacts))


def handle_update_contact():
    """Open the contact window so the correct record can be updated."""
    opened = open_gui_panel("contacts_update")
    if opened:
        speak("Sir please search for the contact and update it in the contact window.")
    else:
        speak("Please use the contact window to update a contact.")


def handle_delete_contact():
    """Open the contact window so deletion can be confirmed."""
    opened = open_gui_panel("contacts_delete")
    if opened:
        speak("Sir please search for the contact and confirm deletion in the contact window.")
    else:
        speak("Please use the contact window to delete a contact.")


def handle_create_note():
    """Open the notes window so the user can type a longer note."""
    opened = open_gui_panel("notes_create")
    if opened:
        speak("Sir please enter the note title and content in the notes window.")
        update_status("Notes window opened")
    else:
        speak("Please say the note title")
        title = takeCommand()
        speak("Please say the note content")
        content = takeCommand()
        from modules.notes import create_note
        success, message = create_note(title, content)
        speak(message)


def handle_show_notes():
    """Display saved notes."""
    notes = read_all_notes()
    open_gui_panel("notes")
    if len(notes) == 0:
        speak("Sir you do not have any saved notes.")
    else:
        speak("Sir you have " + str(len(notes)) + " saved notes.")
    print(format_note_list(notes))
    update_status("Displayed notes")


def handle_search_notes():
    """Open note search in the GUI."""
    opened = open_gui_panel("notes_search")
    if opened:
        speak("Sir please type the note title or keyword in the notes window.")
    else:
        speak("Please say the title or keyword to search")
        keyword = takeCommand()
        from modules.notes import search_notes, format_note_list as format_notes
        success, message, notes = search_notes(keyword)
        speak(message)
        print(format_notes(notes))


def handle_delete_note():
    """Open the notes window so deletion can be confirmed."""
    opened = open_gui_panel("notes_delete")
    if opened:
        speak("Sir please select the note and confirm deletion in the notes window.")
    else:
        speak("Please use the notes window to delete a note.")


def handle_activity_log():
    """Show the activity log in the GUI."""
    open_gui_panel("activity")
    speak("Sir the activity log is displayed on the screen.")
    print(format_recent_logs())
    log_activity("Activity log requested", "Success")
    update_status("Displayed activity log")


def handle_system_information():
    """Show system information in the GUI and speak a short summary."""
    open_gui_panel("system")
    speak(get_short_system_summary())
    print(format_system_information())
    update_status("Displayed system information")


def handle_help():
    """Speak a short introduction and show the full command list."""
    speak(get_short_help_speech())
    open_gui_panel("help")
    update_status("Displayed help")


def run_method_mode():
    """Nested wikiHow how-to loop."""
    speak("Sir method mode is activated.")
    while True:
        speak("Please tell me what do you want to know")
        how = takeCommand()
        if how.lower() == "none":
            continue
        try:
            if "exit method mode" in how.lower():
                speak("As you wish sir..... closing method mode..... method mode is closed")
                break
            else:
                max_results = 1
                how_to = search_wikihow(how, max_results)
                if len(how_to) == 0:
                    speak("Sorry sir, I could not find a wikiHow article for that")
                    continue
                how_to[0].print()
                speak(how_to[0].summary)
        except Exception as error:
            print(error)
            speak("Sorry sir, I am not able to answer this at the current moment")


def run_search_mode():
    """Nested Google search loop."""
    speak("Sir search mode is activated")
    while True:
        speak("Please tell me what do you want to search")
        question = takeCommand()
        if question.lower() == "none":
            continue
        if "exit search mode" in question.lower():
            speak("As you wish sir..... closing search mode..... search mode is closed")
            break
        else:
            webbrowser.open("https://google.com/search?q=" + question)
            log_activity("Google search initiated", "Success")


def process_command(userinput):
    """
    Match one spoken command and execute the related function.

    More specific phrases are checked before shorter phrases so that
    commands such as 'search my notes' do not start search mode.
    """
    command = userinput.lower()

    if "go to sleep" in command:
        speak(
            "Shutting down the artificial intelligence databases... shutting down the processing units...  shutting down engines... have a nice day BOSS !!!"
        )
        log_activity("Application shutdown requested", "Success")
        exit()

    elif "what can you do" in command or "show available commands" in command or command == "help" or "help me" in command:
        handle_help()

    elif "show system information" in command or "system information" in command:
        handle_system_information()

    elif "show activity log" in command or "activity log" in command:
        handle_activity_log()

    elif "create a new note" in command or "create a note" in command or "new note" in command:
        handle_create_note()

    elif "search my notes" in command or "search notes" in command:
        handle_search_notes()

    elif "delete a note" in command or "delete note" in command:
        handle_delete_note()

    elif "show my notes" in command or "show notes" in command or "view my notes" in command:
        handle_show_notes()

    elif "add a contact" in command or "add a new contact" in command or "new contact" in command:
        handle_add_contact()

    elif "show all contacts" in command or "display contacts" in command or "view contacts" in command:
        handle_show_contacts()

    elif "search contact" in command or "find contact" in command:
        handle_search_contact()

    elif "update contact" in command:
        handle_update_contact()

    elif "delete contact" in command:
        handle_delete_contact()

    elif "open google chrome" in command or "open chrome" in command:
        open_google_chrome()

    elif "trigger zoom" in command or "open zoom" in command:
        open_zoom()

    elif "check my telegram" in command or "open telegram" in command:
        open_telegram()

    elif "connect to my database" in command or "connect to database" in command:
        connect_to_database()

    elif "method mode" in command and "exit" not in command:
        run_method_mode()

    elif "search mode" in command and "exit" not in command:
        run_search_mode()

    else:
        speak("Sir I heard you, but that command is not in my list. Please say help to see the available commands.")
        log_activity("Unrecognised command received", "Failed")
        update_status("Unknown command")


def executer():
    """Start-up speech followed by the continuous listen-and-act loop."""
    speak("Initialising the engines, initiating the processing units, connecting to the artificial intelligence databases, setting up the environment variables, creating storage units")
    speak("All initialisations done... virtual memory created")
    speak("Welcome Sir. I am JAARVIS, online and ready to assist you.")
    wishme()
    log_activity("JAARVIS voice engine started", "Success")
    update_status("JAARVIS is listening")

    while True:
        userinput = takeCommand()
        if userinput.lower() == "none":
            continue
        update_status("Command: " + userinput)
        process_command(userinput)
