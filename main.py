import sys
import logging
from PySide6.QtWidgets import QApplication
import config
from storage import LogStorage
from ui import MainWindow, TrayManager
import autostart

# Setup logging
logging.basicConfig(filename='app.log', level=logging.DEBUG, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    logging.info("Application starting...")
    try:
        # Ensure startup shortcut exists
        autostart.ensure_startup_shortcut()

        app = QApplication(sys.argv)
        app.setQuitOnLastWindowClosed(False) # Keep running for tray

        logging.info("Initializing Storage...")
        storage = LogStorage()
        
        # Check if this is the first run of the day
        is_new_day = storage.is_new_day()
        logging.info(f"Is new day: {is_new_day}")

        logging.info("Initializing MainWindow...")
        main_window = MainWindow(storage)
        
        logging.info("Initializing TrayManager...")
        tray = TrayManager(app, storage, main_window)

        # Prompt behavior
        if is_new_day:
            logging.info("Prompting for initial entry...")
            tray.prompt_entry() # Re-using the prompt method which shows the dialog
            logging.info("Initial entry prompt finished.")
        else:
            # Just run silently in tray
            logging.info("Starting silently in tray.")
            pass

        logging.info("Entering event loop...")
        exit_code = app.exec()
        logging.info(f"Event loop exited with code: {exit_code}")
        sys.exit(exit_code)
    except Exception as e:
        logging.critical(f"Unhandled exception: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
