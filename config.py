import os
import datetime
from pathlib import Path

# Application Constants
APP_NAME = "Daily Work Logger"
FOLDER_NAME = "Daily Standup Logs"
INTERVAL_MINUTES = 60  # Default 1 hour
WORK_START_HOUR = 9
WORK_END_HOUR = 17

def get_log_directory() -> Path:
    """Returns the path to the log directory on the Desktop."""
    # os.path.expanduser("~") gets the user home directory
    desktop = Path(os.path.expanduser("~")) / "Desktop"
    log_dir = desktop / FOLDER_NAME
    return log_dir

def get_today_filename() -> str:
    """Returns the filename for today: YYYY-MM-DD - DayOfWeek.txt"""
    today = datetime.date.today()
    day_name = today.strftime("%A")
    return f"{today.strftime('%Y-%m-%d')} - {day_name}.txt"
