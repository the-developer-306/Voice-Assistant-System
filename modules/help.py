# Help module
# Keeps one central list of supported commands so the GUI and voice help
# always show the same information.

COMMAND_CATEGORIES = [
    {
        "category": "General commands",
        "commands": [
            ("Help / What can you do? / Show available commands", "Show this command list"),
            ("Go to sleep", "Shut down JAARVIS")
        ]
    },
    {
        "category": "Application launching",
        "commands": [
            ("Open Google Chrome / Open Chrome", "Open Google in the default browser"),
            ("Open Zoom / Trigger Zoom", "Launch the Zoom application"),
            ("Open Telegram / Check my Telegram", "Launch Telegram if it is installed")
        ]
    },
    {
        "category": "Web search and information",
        "commands": [
            ("Search mode", "Start Google search mode"),
            ("Exit search mode", "Leave Google search mode"),
            ("Method mode", "Start wikiHow how-to mode"),
            ("Exit method mode", "Leave wikiHow how-to mode"),
            ("Connect to database / Connect to my database", "Connect to the MySQL contacts database")
        ]
    },
    {
        "category": "Contact management",
        "commands": [
            ("Add a contact", "Open the contact form and save a new contact"),
            ("Show all contacts", "Display every stored contact"),
            ("Search contact", "Search by first name, surname or mobile number"),
            ("Update contact", "Change the details of an existing contact"),
            ("Delete contact", "Remove a contact after confirmation")
        ]
    },
    {
        "category": "Personal notes",
        "commands": [
            ("Create a note / Create a new note", "Open the notes form and save a note"),
            ("Show my notes", "Display all saved notes"),
            ("Search my notes", "Search notes by title or keyword"),
            ("Delete a note", "Delete a saved note after confirmation")
        ]
    },
    {
        "category": "Activity log",
        "commands": [
            ("Show activity log", "Display recent and complete activity records")
        ]
    },
    {
        "category": "System information",
        "commands": [
            ("Show system information", "Display host name, operating system and Python version")
        ]
    }
]


def get_help_text():
    """Return the complete help text organised by category."""
    lines = []
    lines.append("JAARVIS Supported Commands")
    lines.append("=" * 40)

    for group in COMMAND_CATEGORIES:
        lines.append("")
        lines.append(group["category"])
        lines.append("-" * 40)
        for command_pair in group["commands"]:
            spoken_command = command_pair[0]
            meaning = command_pair[1]
            lines.append(spoken_command + "  ->  " + meaning)

    return "\n".join(lines)


def get_short_help_speech():
    """Return a short spoken introduction. The full list is shown in the GUI."""
    speech = (
        "Sir, I can greet you, open applications, search the web, "
        "manage contacts and notes, show the activity log, and display system information. "
        "The complete command list is now shown on the screen."
    )
    return speech
