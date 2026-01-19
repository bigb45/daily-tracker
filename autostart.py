import os
import sys
from pathlib import Path
import logging

def ensure_startup_shortcut():
    """
    Creates a shortcut in the Windows Startup folder if it doesn't exist.
    """
    try:
        from win32com.client import Dispatch
    except ImportError:
        logging.warning("pywin32 not installed. Cannot create startup shortcut.")
        return

    app_name = "Daily Work Logger"
    
    # Standard User Startup Folder
    startup_folder = os.path.join(os.getenv('APPDATA'), 'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Startup')
    shortcut_path = os.path.join(startup_folder, f"{app_name}.lnk")
    
    # We want to point to the main.py location
    # sys.argv[0] usually works, but lets be explicit if we are importing this
    # We assume this is called from main.py's directory context usually, or we can find main.py
    
    current_dir = Path(__file__).parent.resolve()
    script_path = current_dir / "main.py"
    
    if not script_path.exists():
        logging.error(f"Could not find main.py at {script_path}")
        return

    # Use pythonw.exe to run without console window
    python_exe = sys.executable
    target_exe = python_exe.replace("python.exe", "pythonw.exe")
    if not os.path.exists(target_exe):
        target_exe = python_exe # Fallback

    # content check - if we already have the shortcut, we might want to update it 
    # just to be sure paths haven't changed (e.g. user moved the folder)
    # For now, simplistic check:
    if os.path.exists(shortcut_path):
        return

    try:
        logging.info(f"Creating startup shortcut at {shortcut_path}")
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(shortcut_path)
        shortcut.Targetpath = target_exe
        shortcut.Arguments = f'"{script_path}"'
        shortcut.WorkingDirectory = str(current_dir)
        shortcut.Description = "Daily Work Logger Auto-start"
        shortcut.save()
        logging.info("Startup shortcut created successfully.")
    except Exception as e:
        logging.error(f"Failed to create startup shortcut: {e}")
