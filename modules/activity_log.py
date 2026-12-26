# Activity log module
# Records important JAARVIS actions in a CSV file using the csv module.

import csv
import datetime
import os

from modules.paths import ACTIVITY_LOG_FILE, ensure_data_folder

# Column headings stored in the first row of activity_log.csv
LOG_HEADER = ["log_id", "activity", "date", "time", "status"]


def create_log_file_if_missing():
    """Create activity_log.csv with a header row when the file is absent."""
    ensure_data_folder()
    if os.path.exists(ACTIVITY_LOG_FILE):
        return

    try:
        # 'w' mode creates a new file. newline='' is required for the csv module.
        with open(ACTIVITY_LOG_FILE, "w", newline="") as log_file:
            writer = csv.writer(log_file)
            writer.writerow(LOG_HEADER)
    except Exception as error:
        print("Unable to create activity log file:", error)


def get_next_log_id():
    """Return the next log ID by reading the last stored record."""
    create_log_file_if_missing()
    last_id = 0

    try:
        with open(ACTIVITY_LOG_FILE, "r", newline="") as log_file:
            reader = csv.reader(log_file)
            next(reader, None)  # Skip the header row
            for row in reader:
                if len(row) > 0 and row[0].isdigit():
                    last_id = int(row[0])
    except Exception as error:
        print("Unable to read activity log IDs:", error)

    return last_id + 1


def log_activity(activity, status):
    """
    Append one activity record to the CSV file.

    activity : short description of the action
    status   : Success or Failed
    """
    create_log_file_if_missing()

    now = datetime.datetime.now()
    log_date = now.strftime("%Y-%m-%d")
    log_time = now.strftime("%H:%M:%S")
    log_id = get_next_log_id()

    try:
        # 'a' mode appends a new row without deleting earlier records.
        with open(ACTIVITY_LOG_FILE, "a", newline="") as log_file:
            writer = csv.writer(log_file)
            writer.writerow([log_id, activity, log_date, log_time, status])
        return True
    except Exception as error:
        print("Unable to write activity log:", error)
        return False


def read_all_logs():
    """Return every activity record as a list of dictionaries."""
    create_log_file_if_missing()
    records = []

    try:
        with open(ACTIVITY_LOG_FILE, "r", newline="") as log_file:
            reader = csv.reader(log_file)
            next(reader, None)
            for row in reader:
                if len(row) >= 5:
                    record = {
                        "log_id": row[0],
                        "activity": row[1],
                        "date": row[2],
                        "time": row[3],
                        "status": row[4]
                    }
                    records.append(record)
    except FileNotFoundError:
        print("Activity log file was not found.")
    except Exception as error:
        print("Unable to read activity log:", error)

    return records


def get_recent_logs(limit=10):
    """Return the most recent activity records."""
    records = read_all_logs()
    if len(records) <= limit:
        return records

    recent_records = []
    start_index = len(records) - limit
    index = start_index
    while index < len(records):
        recent_records.append(records[index])
        index = index + 1
    return recent_records


def format_log_records(records):
    """Convert log records into readable text for the GUI or console."""
    if len(records) == 0:
        return "No activity records found."

    lines = []
    lines.append("ID | Date | Time | Status | Activity")
    lines.append("-" * 60)

    for record in records:
        line = (
            record["log_id"] + " | " +
            record["date"] + " | " +
            record["time"] + " | " +
            record["status"] + " | " +
            record["activity"]
        )
        lines.append(line)

    return "\n".join(lines)


def format_recent_logs(limit=10):
    """Return formatted text for the latest activity records."""
    return format_log_records(get_recent_logs(limit))


def format_complete_log():
    """Return formatted text for the complete activity log."""
    return format_log_records(read_all_logs())
