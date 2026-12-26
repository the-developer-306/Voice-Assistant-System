# Simple bridge between the voice thread and the GUI.
# The GUI registers a function that can open windows on the main thread.

gui_handler = None
status_handler = None


def set_gui_handler(handler):
    """Store the GUI function used to open feature windows."""
    global gui_handler
    gui_handler = handler


def set_status_handler(handler):
    """Store the GUI function used to update HUD status text."""
    global status_handler
    status_handler = handler


def open_gui_panel(panel_name):
    """Ask the GUI to open a named panel. Returns True if the request was sent."""
    if gui_handler is None:
        return False
    gui_handler(panel_name)
    return True


def update_status(message):
    """Ask the GUI to show a short status message."""
    if status_handler is None:
        print(message)
        return
    status_handler(message)
