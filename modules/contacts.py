# Contact management module
# Performs Add, Display, Search, Update and Delete operations on MySQL.

from database.connection import get_connection, close_connection, ensure_contacts_table
from modules.activity_log import log_activity


def validate_contact(name, surname, mobile_number, bio):
    """
    Check that contact details are usable.

    Returns (True, "Valid contact") or (False, error_message).
    """
    name = name.strip()
    surname = surname.strip()
    mobile_number = mobile_number.strip()
    bio = bio.strip()

    if name == "":
        return False, "First name cannot be empty."
    if surname == "":
        return False, "Surname cannot be empty."
    if mobile_number == "":
        return False, "Mobile number cannot be empty."

    # Keep only digits so that spoken numbers with spaces can still be checked.
    digits_only = ""
    for character in mobile_number:
        if character.isdigit():
            digits_only = digits_only + character

    if digits_only == "":
        return False, "Mobile number must contain digits."
    if len(digits_only) < 10 or len(digits_only) > 15:
        return False, "Mobile number must contain 10 to 15 digits."

    if len(name) > 100 or len(surname) > 100:
        return False, "Name and surname must be 100 characters or fewer."
    if len(bio) > 255:
        return False, "Bio must be 255 characters or fewer."

    return True, "Valid contact"


def clean_mobile_number(mobile_number):
    """Return a mobile number that contains digits only."""
    digits_only = ""
    for character in mobile_number:
        if character.isdigit():
            digits_only = digits_only + character
    return digits_only


def contact_row_to_dictionary(row):
    """Convert one SQL row into a dictionary."""
    contact = {
        "contact_id": row[0],
        "name": row[1],
        "surname": row[2],
        "mobile_number": row[3],
        "bio": row[4]
    }
    return contact


def format_contact(contact):
    """Return one contact as readable text."""
    bio_text = contact["bio"]
    if bio_text is None or str(bio_text).strip() == "":
        bio_text = "No bio saved"

    text = (
        "ID: " + str(contact["contact_id"]) +
        " | Name: " + str(contact["name"]) +
        " | Surname: " + str(contact["surname"]) +
        " | Mobile: " + str(contact["mobile_number"]) +
        " | Bio: " + str(bio_text)
    )
    return text


def format_contact_list(contacts):
    """Return a list of contacts as multi-line text."""
    if len(contacts) == 0:
        return "No contacts found."

    lines = []
    for contact in contacts:
        lines.append(format_contact(contact))
    return "\n".join(lines)


def mobile_number_exists(mobile_number, ignore_contact_id=None):
    """Return True if the mobile number is already stored."""
    connection = get_connection()
    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()
        if ignore_contact_id is None:
            query = "SELECT CONTACT_ID FROM contacts WHERE MOBILE_NUMBER = %s"
            cursor.execute(query, (mobile_number,))
        else:
            query = (
                "SELECT CONTACT_ID FROM contacts "
                "WHERE MOBILE_NUMBER = %s AND CONTACT_ID <> %s"
            )
            cursor.execute(query, (mobile_number, ignore_contact_id))

        row = cursor.fetchone()
        if row is None:
            return False
        return True
    except Exception as error:
        print("Unable to check duplicate mobile number:", error)
        return False
    finally:
        close_connection(connection, cursor)


def add_contact(name, surname, mobile_number, bio):
    """Insert a new contact after validation."""
    ready, message = ensure_contacts_table()
    if not ready:
        log_activity("Contact add attempted", "Failed")
        return False, message

    is_valid, validation_message = validate_contact(name, surname, mobile_number, bio)
    if not is_valid:
        log_activity("Contact add attempted", "Failed")
        return False, validation_message

    name = name.strip()
    surname = surname.strip()
    mobile_number = clean_mobile_number(mobile_number)
    bio = bio.strip()

    if mobile_number_exists(mobile_number):
        log_activity("Contact add attempted", "Failed")
        return False, "A contact with this mobile number already exists."

    connection = get_connection()
    if connection is None:
        log_activity("Contact add attempted", "Failed")
        return False, "Could not connect to the MySQL database."

    cursor = None
    try:
        cursor = connection.cursor()
        query = (
            "INSERT INTO contacts(NAME, SURNAME, MOBILE_NUMBER, bio) "
            "VALUES(%s, %s, %s, %s)"
        )
        cursor.execute(query, (name, surname, mobile_number, bio))
        connection.commit()
        log_activity("Contact added", "Success")
        return True, "Contact added successfully."
    except Exception as error:
        log_activity("Contact add attempted", "Failed")
        return False, "Unable to add contact: " + str(error)
    finally:
        close_connection(connection, cursor)


def get_all_contacts():
    """Return every contact using SELECT."""
    ready, message = ensure_contacts_table()
    if not ready:
        return False, message, []

    connection = get_connection()
    if connection is None:
        return False, "Could not connect to the MySQL database.", []

    cursor = None
    try:
        cursor = connection.cursor()
        query = (
            "SELECT CONTACT_ID, NAME, SURNAME, MOBILE_NUMBER, bio "
            "FROM contacts ORDER BY NAME, SURNAME"
        )
        cursor.execute(query)
        rows = cursor.fetchall()

        contacts = []
        for row in rows:
            contacts.append(contact_row_to_dictionary(row))

        if len(contacts) == 0:
            return True, "No contacts are stored in the database.", contacts
        return True, "Contacts loaded successfully.", contacts
    except Exception as error:
        return False, "Unable to read contacts: " + str(error), []
    finally:
        close_connection(connection, cursor)


def get_contact_count():
    """Return the number of stored contacts using the COUNT aggregate function."""
    ready, message = ensure_contacts_table()
    if not ready:
        return False, message, 0

    connection = get_connection()
    if connection is None:
        return False, "Could not connect to the MySQL database.", 0

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM contacts")
        row = cursor.fetchone()
        count = 0
        if row is not None:
            count = row[0]
        return True, "Contact count loaded.", count
    except Exception as error:
        return False, "Unable to count contacts: " + str(error), 0
    finally:
        close_connection(connection, cursor)


def search_contacts(search_text):
    """Search contacts by first name, surname or mobile number."""
    ready, message = ensure_contacts_table()
    if not ready:
        return False, message, []

    search_text = search_text.strip()
    if search_text == "":
        return False, "Please enter a name, surname or mobile number to search.", []

    connection = get_connection()
    if connection is None:
        return False, "Could not connect to the MySQL database.", []

    cursor = None
    try:
        cursor = connection.cursor()
        like_value = "%" + search_text + "%"
        query = (
            "SELECT CONTACT_ID, NAME, SURNAME, MOBILE_NUMBER, bio "
            "FROM contacts "
            "WHERE NAME LIKE %s OR SURNAME LIKE %s OR MOBILE_NUMBER LIKE %s "
            "ORDER BY NAME, SURNAME"
        )
        cursor.execute(query, (like_value, like_value, like_value))
        rows = cursor.fetchall()

        contacts = []
        for row in rows:
            contacts.append(contact_row_to_dictionary(row))

        if len(contacts) == 0:
            return True, "No matching contact was found.", contacts
        return True, "Matching contacts found.", contacts
    except Exception as error:
        return False, "Unable to search contacts: " + str(error), []
    finally:
        close_connection(connection, cursor)


def get_contact_by_id(contact_id):
    """Return one contact using its CONTACT_ID."""
    ready, message = ensure_contacts_table()
    if not ready:
        return False, message, None

    connection = get_connection()
    if connection is None:
        return False, "Could not connect to the MySQL database.", None

    cursor = None
    try:
        cursor = connection.cursor()
        query = (
            "SELECT CONTACT_ID, NAME, SURNAME, MOBILE_NUMBER, bio "
            "FROM contacts WHERE CONTACT_ID = %s"
        )
        cursor.execute(query, (contact_id,))
        row = cursor.fetchone()
        if row is None:
            return True, "No contact exists with that ID.", None
        return True, "Contact found.", contact_row_to_dictionary(row)
    except Exception as error:
        return False, "Unable to read the contact: " + str(error), None
    finally:
        close_connection(connection, cursor)


def update_contact(contact_id, name, surname, mobile_number, bio):
    """Update one existing contact identified by CONTACT_ID."""
    ready, message = ensure_contacts_table()
    if not ready:
        log_activity("Contact update attempted", "Failed")
        return False, message

    is_valid, validation_message = validate_contact(name, surname, mobile_number, bio)
    if not is_valid:
        log_activity("Contact update attempted", "Failed")
        return False, validation_message

    found, find_message, contact = get_contact_by_id(contact_id)
    if not found:
        log_activity("Contact update attempted", "Failed")
        return False, find_message
    if contact is None:
        log_activity("Contact update attempted", "Failed")
        return False, "No contact exists with that ID."

    name = name.strip()
    surname = surname.strip()
    mobile_number = clean_mobile_number(mobile_number)
    bio = bio.strip()

    if mobile_number_exists(mobile_number, contact_id):
        log_activity("Contact update attempted", "Failed")
        return False, "Another contact already uses this mobile number."

    connection = get_connection()
    if connection is None:
        log_activity("Contact update attempted", "Failed")
        return False, "Could not connect to the MySQL database."

    cursor = None
    try:
        cursor = connection.cursor()
        query = (
            "UPDATE contacts "
            "SET NAME = %s, SURNAME = %s, MOBILE_NUMBER = %s, bio = %s "
            "WHERE CONTACT_ID = %s"
        )
        cursor.execute(query, (name, surname, mobile_number, bio, contact_id))
        connection.commit()

        if cursor.rowcount == 0:
            log_activity("Contact update attempted", "Failed")
            return False, "The contact could not be updated."

        log_activity("Contact updated", "Success")
        return True, "Contact updated successfully."
    except Exception as error:
        log_activity("Contact update attempted", "Failed")
        return False, "Unable to update contact: " + str(error)
    finally:
        close_connection(connection, cursor)


def delete_contact(contact_id):
    """Delete one contact identified by CONTACT_ID."""
    ready, message = ensure_contacts_table()
    if not ready:
        log_activity("Contact delete attempted", "Failed")
        return False, message

    found, find_message, contact = get_contact_by_id(contact_id)
    if not found:
        log_activity("Contact delete attempted", "Failed")
        return False, find_message
    if contact is None:
        log_activity("Contact delete attempted", "Failed")
        return False, "No contact exists with that ID."

    connection = get_connection()
    if connection is None:
        log_activity("Contact delete attempted", "Failed")
        return False, "Could not connect to the MySQL database."

    cursor = None
    try:
        cursor = connection.cursor()
        query = "DELETE FROM contacts WHERE CONTACT_ID = %s"
        cursor.execute(query, (contact_id,))
        connection.commit()

        if cursor.rowcount == 0:
            log_activity("Contact delete attempted", "Failed")
            return False, "The contact could not be deleted."

        log_activity("Contact deleted", "Success")
        return True, "Contact deleted successfully."
    except Exception as error:
        log_activity("Contact delete attempted", "Failed")
        return False, "Unable to delete contact: " + str(error)
    finally:
        close_connection(connection, cursor)
