import os
import re
import datetime
from pathlib import Path
from typing import List, Dict, Optional
import config

class LogStorage:
    def __init__(self):
        self.log_dir = config.get_log_directory()
        self._ensure_directory()

    def _ensure_directory(self):
        """Ensures the 'Daily Standup Logs' directory exists."""
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def get_today_file_path(self) -> Path:
        """Returns the full path to today's log file."""
        return self.log_dir / config.get_today_filename()

    def is_new_day(self) -> bool:
        """Checks if today's file is missing or empty."""
        file_path = self.get_today_file_path()
        return not file_path.exists() or file_path.stat().st_size == 0

    def append_entry(self, text: str):
        """Appends a new entry with the current timestamp."""
        timestamp = datetime.datetime.now().strftime("%H:%M")
        # Ensure we don't double newlines if text is clean
        text = text.strip()
        entry_str = f"[{timestamp}] {text}\n"
        
        file_path = self.get_today_file_path()
        try:
            with open(file_path, "a", encoding="utf-8") as f:
                # Add a newline before if file is not empty and doesn't end with one
                if file_path.stat().st_size > 0:
                     # We can't easily check the last char without reading, 
                     # but standard practice for logs: just append.
                     # To be cleaner, let's read the last char or just ensure separation?
                     # Simpler: just write.
                     pass
                f.write(entry_str)
        except Exception as e:
            print(f"Error appending entry: {e}")

    def read_entries(self) -> List[Dict[str, str]]:
        """
        Parses the log file into a list of dictionaries.
        Format: [{'timestamp': '09:00', 'content': 'Job started...', 'full_text': '[09:00] Job...'}]
        """
        file_path = self.get_today_file_path()
        if not file_path.exists():
            return []

        entries = []
        current_entry = None
        
        # Regex to match start of line: [HH:MM]
        # We assume 24h format as requested
        time_pattern = re.compile(r"^\[(\d{2}:\d{2})\]\s?(.*)")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()

            for line in lines:
                match = time_pattern.match(line)
                if match:
                    # Save previous entry if exists
                    if current_entry:
                        current_entry['content'] = current_entry['content'].strip()
                        entries.append(current_entry)
                    
                    # Start new entry
                    current_entry = {
                        'timestamp': match.group(1),
                        'content': match.group(2)
                    }
                else:
                    # Continuation of previous entry
                    if current_entry:
                        current_entry['content'] += "\n" + line
                    else:
                        # Content before any timestamp? Treat as header or attach to a dummy?
                        # For now, ignore or add to a "Header" entry if strictly needed.
                        pass
            
            # Append last entry
            if current_entry:
                current_entry['content'] = current_entry['content'].strip()
                entries.append(current_entry)

        except Exception as e:
            print(f"Error reading entries: {e}")
            return []
        
        return entries

    def rewrite_file(self, entries: List[Dict[str, str]]):
        """Rewrites the entire file based on the list of entries."""
        file_path = self.get_today_file_path()
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                for entry in entries:
                    timestamp = entry.get('timestamp', "00:00")
                    content = entry.get('content', "")
                    f.write(f"[{timestamp}] {content}\n")
        except Exception as e:
            print(f"Error rewriting file: {e}")
