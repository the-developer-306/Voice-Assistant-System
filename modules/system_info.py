# System information module
# Uses only built-in Python modules: platform, socket and sys.

import platform
import socket
import sys


def get_system_information():
    """
    Collect basic details of the current computer.

    Returns a dictionary so the GUI and voice commands can reuse the same data.
    """
    information = {}

    try:
        information["hostname"] = socket.gethostname()
    except Exception:
        information["hostname"] = "Not available"

    try:
        information["os_name"] = platform.system()
        information["os_version"] = platform.version()
        information["os_release"] = platform.release()
        information["architecture"] = platform.machine()
        information["python_version"] = platform.python_version()
    except Exception:
        information["os_name"] = "Not available"
        information["os_version"] = "Not available"
        information["os_release"] = "Not available"
        information["architecture"] = "Not available"
        information["python_version"] = sys.version.split()[0]

    return information


def format_system_information():
    """Return the system information as organised multi-line text."""
    information = get_system_information()

    lines = []
    lines.append("Computer / Host Name : " + str(information["hostname"]))
    lines.append("Operating System     : " + str(information["os_name"]))
    lines.append("OS Version           : " + str(information["os_version"]))
    lines.append("OS Release           : " + str(information["os_release"]))
    lines.append("Machine Architecture : " + str(information["architecture"]))
    lines.append("Python Version       : " + str(information["python_version"]))

    return "\n".join(lines)


def get_short_system_summary():
    """Return a short sentence that JAARVIS can speak aloud."""
    information = get_system_information()
    summary = (
        "This computer is named " + str(information["hostname"]) +
        ". It is running " + str(information["os_name"]) +
        " release " + str(information["os_release"]) +
        ". The Python version is " + str(information["python_version"]) + "."
    )
    return summary
