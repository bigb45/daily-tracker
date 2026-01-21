# Daily Work Logger

A simple, local-only Desktop application for logging daily work and stand-up notes. Built with Python and PySide6.

## Architecture

The application is structured for simplicity and extensibility:

- **`main.py`**: The entry point. Initializes the application, checks for new day status, and manages the lifecycle.
- **`ui.py`**: Handles all User Interface components (`MainWindow`, `TrayIcon`, `EntryDialog`).
- **`storage.py`**: Manages file I/O operations. It treats the text file as a database of "entries", parsing them via Regex and managing reads/writes to the `Daily Standup Logs` folder on your Desktop.
- **`config.py`**: Central location for constants (paths, intervals, work hours).

## Requirements

- Windows 10/11
- Python 3.10+ (Developed for Python 3.14 compatibility)
- `PySide6`
- `pyinstaller` (for building the executable)
- `winshell` & `pypiwin32` (for installer creation)

## Setup & Running (For Developers)

1. **Install Dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```powershell
   python main.py
   ```

## Branding & Distribution

We provide a **1-Click GUI Installer** for easy distribution to the team.

### Building the Installer

1.  **Run the Build Script**:
    Double-click `build_exe.bat`.
    
    This script performs two steps:
    1. Compiles the main application (`DailyWorkLogger.exe`).
    2. Bundles it into a single-file installer (`DailyWorkLogger_Installer.exe`).

2.  **Locate the Installer**:
    Go to the `dist` folder.
    You will find **`DailyWorkLogger_Installer.exe`**.

3.  **Share**:
    Send `DailyWorkLogger_Installer.exe` to your team.
    
    **What the Installer Does**:
    - Installs the app to `%LOCALAPPDATA%\DailyWorkLogger`.
    - Creates a **Desktop Shortcut**.
    - Creates a **Startup Shortcut** (auto-start on login).

## Creating a Release on GitHub

1.  **Commit & Push**: Ensure your code is pushed.
2.  **Build**: Run `build_exe.bat`.
3.  **Create Release**:
    - Go to your repository on GitHub.
    - Click **Releases** -> **Draft a new release**.
    - **Tag**: `v1.0`.
    - **Title**: "v1.0 - Initial Release".
    - **Files**: Upload `dist\DailyWorkLogger_Installer.exe`.
    - Click **Publish release**.

## Configuration

Edit `config.py` to change:
- `INTERVAL_MINUTES`: Frequency of prompts (default: 60).
- `WORK_START_HOUR` / `WORK_END_HOUR`: Working hours for prompts (default: 9-17).
