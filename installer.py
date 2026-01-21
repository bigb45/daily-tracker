import sys
import os
import shutil
import winshell
from pathlib import Path
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel, 
                               QPushButton, QMessageBox, QProgressBar)
from PySide6.QtCore import Qt, QTimer
from win32com.client import Dispatch

class InstallerWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Daily Work Logger Installer")
        self.setFixedSize(400, 250)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("Daily Work Logger")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #333;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Description
        desc = QLabel("This will install the application to your local AppData folder and set it to run on startup.")
        desc.setWordWrap(True)
        desc.setAlignment(Qt.AlignCenter)
        desc.setStyleSheet("color: #666;")
        layout.addWidget(desc)
        
        # Progress Bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        
        # Install Button
        self.install_btn = QPushButton("Install Now")
        self.install_btn.setCursor(Qt.PointingHandCursor)
        self.install_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078D7;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0063B1;
            }
        """)
        self.install_btn.clicked.connect(self.start_installation)
        layout.addWidget(self.install_btn)
        
        # Status Label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)

    def start_installation(self):
        self.install_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0) # Indeterminate mode
        self.status_label.setText("Installing...")
        
        # Run process slightly delayed to allow UI to update
        QTimer.singleShot(100, self.run_install_process)

    def run_install_process(self):
        try:
            target_folder, exe_path = self.copy_files()
            self.create_shortcuts(target_folder, exe_path)
            
            self.progress.setRange(0, 100)
            self.progress.setValue(100)
            self.status_label.setText("Installation Complete!")
            self.install_btn.setText("Close")
            self.install_btn.clicked.disconnect()
            self.install_btn.clicked.connect(self.close)
            self.install_btn.setEnabled(True)
            
            QMessageBox.information(self, "Success", "Daily Work Logger has been installed successfully!\nIt will start automatically next time you log in.")
            
        except Exception as e:
            self.progress.setVisible(False)
            self.status_label.setText("Error occurred.")
            self.install_btn.setEnabled(True)
            QMessageBox.critical(self, "Installation Error", f"An error occurred:\n{str(e)}")

    def get_bundled_resource_path(self, filename):
        """Get absolute path to resource, works for dev and for PyInstaller"""
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.dirname(os.path.abspath(__file__))
            # In dev, the exe might be in dist/ or just implied. 
            # We will handle the dev case in copy_files logic
            
        return os.path.join(base_path, filename)

    def copy_files(self):
        # 1. Define Paths
        app_data = os.getenv('LOCALAPPDATA')
        install_dir = os.path.join(app_data, "DailyWorkLogger")
        exe_name = "DailyWorkLogger.exe"
        
        # Source Exe
        # In PyInstaller bundle, we will add it to root
        source_exe = self.get_bundled_resource_path(exe_name)
        
        # Fallback for Development testing (if running installer.py manually)
        if not os.path.exists(source_exe):
            # Check dist folder
            dev_source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist", exe_name)
            if os.path.exists(dev_source):
                source_exe = dev_source
            else:
                raise FileNotFoundError(f"Could not find source executable: {exe_name}")

        # 2. Create Directory
        if not os.path.exists(install_dir):
            os.makedirs(install_dir)
            
        # 3. Copy File
        dest_exe = os.path.join(install_dir, exe_name)
        
        # If running, we might not be able to overwrite? 
        # Usually fine unless the specific app is open.
        shutil.copy2(source_exe, dest_exe)
        
        return install_dir, dest_exe

    def create_shortcuts(self, target_folder, exe_path):
        shell = Dispatch('WScript.Shell')
        
        # 1. Startup Shortcut
        startup_folder = shell.SpecialFolders("Startup")
        shortcut_path = os.path.join(startup_folder, "Daily Work Logger.lnk")
        
        shortcut = shell.CreateShortcut(shortcut_path)
        shortcut.TargetPath = exe_path
        shortcut.WorkingDirectory = target_folder
        shortcut.Description = "Daily Work Logger"
        shortcut.Save()
        
        # 2. Desktop Shortcut
        desktop_folder = shell.SpecialFolders("Desktop")
        desktop_path = os.path.join(desktop_folder, "Daily Work Logger.lnk")
        
        shortcut = shell.CreateShortcut(desktop_path)
        shortcut.TargetPath = exe_path
        shortcut.WorkingDirectory = target_folder
        shortcut.Description = "Daily Work Logger"
        shortcut.Save()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InstallerWindow()
    window.show()
    sys.exit(app.exec())
