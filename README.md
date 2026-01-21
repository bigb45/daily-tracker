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

## Setup & Running

1. **Install Dependencies**:
   Open a terminal in this folder and run:
   ```powershell
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```powershell
   python main.py
   ```

3. **Usage**:
   - The app runs in the System Tray (Icon in the bottom-right taskbar).
   - **Main Window**: Double-click the tray icon or selecting "Open Today's Log" to view and edit entries.
   - **Adding Entries**: Click "Add New Entry" from the tray or wait for the hourly prompt.
   - **Hourly Prompt**: Every hour (configurable in `config.py`), you'll be nudged to log your work.

## Building for Distribution (.exe)

To share this app with your team without them needing Python installed, you can build a standalone executable.

1.  Run the build script:
    Double-click `build_exe.bat` or run:
    ```powershell
    python -m PyInstaller --noconfirm --onefile --windowed --name "DailyWorkLogger" main.py
    ```

2.  **Locate the Exe**:
    Go to the `dist` folder. You will find `DailyWorkLogger.exe`.

3.  **Share**:
    Send this `.exe` file to your team. They can run it directly.

## How to Create a Release on GitHub

1.  **Commit & Push**: Ensure your code is pushed to your GitHub repository.
2.  **Build**: Run the build step above to generate the `.exe`.
3.  **Zip (Optional)**: Right-click `DailyWorkLogger.exe` in the `dist` folder and compress it to a `.zip` file (e.g., `DailyWorkLogger_v1.0.zip`).
4.  **Create Release**:
    - Go to your repository on GitHub.
    - Click **Releases** on the right sidebar (or go to `https://github.com/username/repo/releases`).
    - Click **Draft a new release**.
    - **Choose a tag**: Create a new tag (e.g., `v1.0.0`).
    - **Release title**: "Initial Release" or similar.
    - **Description**: Add a description of what's included.
    - **Attach binaries**: Drag and drop your `.exe` or `.zip` file into the box at the bottom.
    - Click **Publish release**.

## How to Run on Windows Startup

To have this app launch automatically when you log in:

1. Press `Win + R` on your keyboard.
2. Type `shell:startup` and press Enter. This opens your user's Startup folder.
3. Create a shortcut to `main.py` (or the generated `.exe`) -> Right-click -> Create Shortcut.
4. Move this shortcut into the Startup folder you opened in step 2.

## Configuration

Edit `config.py` to change:
- `INTERVAL_MINUTES`: Frequency of prompts (default: 60).
- `WORK_START_HOUR` / `WORK_END_HOUR`: Working hours for prompts (default: 9-17).
