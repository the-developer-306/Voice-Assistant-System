# Database connection module
# Reads MySQL settings from a text file and opens a connection.
# Credentials are not written directly in this source file.

import os
import mysql.connector

from modules.paths import DB_CONFIG_FILE, DB_CONFIG_EXAMPLE_FILE

# This flag is used by the GUI to show whether the database is online.
database_online = False


def create_config_file_if_missing():
    """Create db_config.txt from the example file when it is missing."""
    if os.path.exists(DB_CONFIG_FILE):
        return

    default_lines = [
        "host=localhost\n",
        "user=root\n",
        "password=\n",
        "database=datatank\n"
    ]

    try:
        if os.path.exists(DB_CONFIG_EXAMPLE_FILE):
            with open(DB_CONFIG_EXAMPLE_FILE, "r") as example_file:
                example_text = example_file.read()
            with open(DB_CONFIG_FILE, "w") as config_file:
                config_file.write(example_text)
        else:
            with open(DB_CONFIG_FILE, "w") as config_file:
                config_file.writelines(default_lines)
    except Exception as error:
        print("Unable to create database configuration file:", error)


def load_db_config():
    """
    Read host, user, password and database name from db_config.txt.

    Each useful line has the form key=value.
    Comment lines that start with # are ignored.
    """
    create_config_file_if_missing()

    config = {
        "host": "localhost",
        "user": "root",
        "password": "",
        "database": "datatank"
    }

    try:
        with open(DB_CONFIG_FILE, "r") as config_file:
            lines = config_file.readlines()

        for line in lines:
            line = line.strip()
            if line == "" or line.startswith("#"):
                continue
            if "=" not in line:
                continue

            parts = line.split("=", 1)
            key = parts[0].strip().lower()
            value = parts[1].strip()
            if key in config:
                config[key] = value
    except Exception as error:
        print("Unable to read database configuration:", error)

    return config


def get_connection():
    """
    Open a MySQL connection.

    Returns a connection object on success, or None on failure.
    """
    global database_online

    config = load_db_config()

    try:
        # use_pure=True selects the pure-Python connector.
        # The C extension can crash when MySQL is opened from the PyQt5 window.
        connection = mysql.connector.connect(
            host=config["host"],
            user=config["user"],
            password=config["password"],
            database=config["database"],
            use_pure=True
        )
        if connection.is_connected():
            database_online = True
            return connection
    except mysql.connector.Error as error:
        database_online = False
        print("Database connection failed:", error)
        return None
    except Exception as error:
        database_online = False
        print("Unexpected database error:", error)
        return None

    database_online = False
    return None


def close_connection(connection, cursor=None):
    """Close the cursor and the connection if they are open."""
    try:
        if cursor is not None:
            cursor.close()
    except Exception as error:
        print("Unable to close cursor:", error)

    try:
        if connection is not None and connection.is_connected():
            connection.close()
    except Exception as error:
        print("Unable to close database connection:", error)


def is_database_online():
    """Return True when the last connection attempt succeeded."""
    return database_online


def ensure_contacts_table():
    """
    Make sure the contacts table exists and has a CONTACT_ID primary key.

    The original table stored NAME, SURNAME, MOBILE_NUMBER and bio.
    CONTACT_ID is required so that update and delete can target one row.
    """
    connection = get_connection()
    if connection is None:
        return False, "Could not connect to the MySQL database."

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS contacts ("
            "CONTACT_ID INT AUTO_INCREMENT PRIMARY KEY, "
            "NAME VARCHAR(100) NOT NULL, "
            "SURNAME VARCHAR(100) NOT NULL, "
            "MOBILE_NUMBER VARCHAR(20) NOT NULL, "
            "bio VARCHAR(255))"
        )

        cursor.execute("SHOW COLUMNS FROM contacts")
        columns = cursor.fetchall()
        column_names = []
        for column in columns:
            column_names.append(column[0].upper())

        if "CONTACT_ID" not in column_names:
            cursor.execute(
                "ALTER TABLE contacts "
                "ADD COLUMN CONTACT_ID INT AUTO_INCREMENT PRIMARY KEY FIRST"
            )

        connection.commit()
        return True, "Contacts table is ready."
    except mysql.connector.Error as error:
        return False, "Unable to prepare the contacts table: " + str(error)
    except Exception as error:
        return False, "Unexpected error while preparing the contacts table: " + str(error)
    finally:
        close_connection(connection, cursor)
