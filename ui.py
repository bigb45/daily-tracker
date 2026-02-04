import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QListWidget, QTextEdit, QLabel, 
                               QPushButton, QSystemTrayIcon, QMenu, QDialog, 
                               QSplitter, QMessageBox)
from PySide6.QtCore import Qt, QTimer, Signal, Slot, QTime
from PySide6.QtGui import QIcon, QAction, QClipboard
import config
from storage import LogStorage

class EntryDialog(QDialog):
    """Dialog for adding a new entry (Start of day or Hourly)."""
    def __init__(self, prompt_text="What are you working on?", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Daily Work Logger")
        self.setFixedWidth(400)
        
        layout = QVBoxLayout()
        
        self.label = QLabel(prompt_text)
        self.label.setWordWrap(True)
        layout.addWidget(self.label)
        
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("Type your status here...")
        self.text_edit.setFixedHeight(100)
        layout.addWidget(self.text_edit)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        
        # Focus text area
        self.text_edit.setFocus()

    def get_text(self):
        return self.text_edit.toPlainText()

class MainWindow(QMainWindow):
    """Main application window with split layout."""
    def __init__(self, storage: LogStorage):
        super().__init__()
        self.storage = storage
        self.setWindowTitle(config.APP_NAME)
        self.resize(800, 600)
        
        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Splitter
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left Panel: List of entries
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_label = QLabel("Today's Log")
        left_label.setStyleSheet("font-weight: bold;")
        left_layout.addWidget(left_label)
        
        self.entry_list = QListWidget()
        self.entry_list.currentRowChanged.connect(self.on_entry_selected)
        left_layout.addWidget(self.entry_list)
        
        # Right Panel: Editor
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_label = QLabel("Edit Entry")
        right_label.setStyleSheet("font-weight: bold;")
        right_layout.addWidget(right_label)
        
        self.editor = QTextEdit()
        self.editor.textChanged.connect(self.on_text_changed)
        right_layout.addWidget(self.editor)
        
        # Status/Save info
        self.status_label = QLabel("Ready")
        right_layout.addWidget(self.status_label)
        
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(1, 2)
        
        # Data
        self.entries = []
        self.current_entry_index = -1
        self.ignore_changes = False

        self.refresh_entries()

    def refresh_entries(self):
        """Reloads entries from file and populates the list."""
        self.entries = self.storage.read_entries()
        self.entry_list.clear()
        
        for entry in self.entries:
            display_text = f"[{entry['timestamp']}] {entry['content'][:50].replace(chr(10), ' ')}"
            if len(entry['content']) > 50:
                display_text += "..."
            self.entry_list.addItem(display_text)
            
        # Clear editor if invalid index
        if self.current_entry_index >= len(self.entries):
             self.current_entry_index = -1
             self.editor.clear()
             
    def on_entry_selected(self, row):
        if row < 0 or row >= len(self.entries):
            return
            
        self.current_entry_index = row
        entry = self.entries[row]
        
        self.ignore_changes = True
        self.editor.setPlainText(entry['content'])
        self.ignore_changes = False
        self.status_label.setText(f"Editing entry from {entry['timestamp']}")

    def on_text_changed(self):
        if self.ignore_changes or self.current_entry_index < 0:
            return
            
        # Update in-memory
        new_text = self.editor.toPlainText()
        self.entries[self.current_entry_index]['content'] = new_text
        
        # Auto-save to disk
        # Ideally we might debounce this, but for local text file it's fine
        self.storage.rewrite_file(self.entries)
        
        # Update list item text (optional, might be distracting if typing)
        # self.entry_list.item(self.current_entry_index).setText(...) 
        self.status_label.setText("Saved changes...")

    def closeEvent(self, event):
        """Hide instead of close, if triggered by window X button."""
        event.ignore()
        self.hide()
        
class TrayManager:
    """Manages the System Tray Icon and Prompts."""
    def __init__(self, app, storage: LogStorage, main_window: MainWindow):
        self.app = app
        self.storage = storage
        self.main_window = main_window
        
        self.tray_icon = QSystemTrayIcon(QIcon("icon.png"), self.app) # Fallback if no icon
        # We should generate a simple icon if none exists, or use standard style
        icon_file = QIcon("icon.png")
        if not icon_file.isNull():
             import logging
             logging.info("Using icon.png from file.")
             self.tray_icon.setIcon(icon_file)
        else:
             import logging
             logging.info("icon.png not found or invalid. Generating fallback icon.")
             # Use a standard system icon or create a pixmap
             # creating a simple pixmap programmatically to avoid missing icon issues
             from PySide6.QtGui import QPixmap, QPainter, QColor
             pixmap = QPixmap(64, 64)
             pixmap.fill(Qt.transparent)
             painter = QPainter(pixmap)
             painter.setBrush(QColor("#0078D7"))
             painter.drawEllipse(4, 4, 56, 56)
             painter.setPen(Qt.white)
             painter.drawText(20, 40, "DL")
             painter.end()
             self.tray_icon.setIcon(QIcon(pixmap))

        self.tray_icon.setToolTip(config.APP_NAME)
        
        # Menu
        self.menu = QMenu()
        
        open_action = QAction("Open Today's Log", self.menu)
        open_action.triggered.connect(self.show_main_window)
        self.menu.addAction(open_action)
        
        add_action = QAction("Add New Entry", self.menu)
        add_action.triggered.connect(self.prompt_entry)
        self.menu.addAction(add_action)
        
        copy_action = QAction("Copy Formatted Daily Log", self.menu)
        copy_action.triggered.connect(self.copy_formatted_log)
        self.menu.addAction(copy_action)
        
        self.pause_action = QAction("Pause Prompts", self.menu)
        self.pause_action.setCheckable(True)
        self.pause_action.triggered.connect(self.toggle_pause)
        self.menu.addAction(self.pause_action)
        
        self.menu.addSeparator()
        
        quit_action = QAction("Quit", self.menu)
        quit_action.triggered.connect(self.quit_app)
        self.menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(self.menu)
        self.tray_icon.show()
        
        # Timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.on_timer_tick)
        self.timer.start(config.INTERVAL_MINUTES * 60 * 1000) # Minute to ms
        
        # Double click to open
        self.tray_icon.activated.connect(self.on_tray_activated)

    def show_main_window(self):
        self.main_window.refresh_entries()
        self.main_window.show()
        self.main_window.activateWindow()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick or reason == QSystemTrayIcon.Trigger:
            self.show_main_window()

    def prompt_entry(self):
        """Shows the dialog to add an entry."""
        dialog = EntryDialog("What are you working on?")
        if dialog.exec():
            text = dialog.get_text()
            if text:
                self.storage.append_entry(text)
                self.main_window.refresh_entries()

    def copy_formatted_log(self):
        """Formats all entries as a bulleted list and copies to clipboard."""
        entries = self.storage.read_entries()
        
        if not entries:
            self.tray_icon.showMessage(
                "Daily Log",
                "No entries found for today.",
                QSystemTrayIcon.Information,
                3000
            )
            return
        
        # Format as markdown bulleted list
        formatted_lines = []
        for entry in entries:
            # Clean up the content - replace newlines with spaces for single-line bullets
            content = entry['content'].replace('\n', ' ').strip()
            formatted_lines.append(f"* {content}")
        
        formatted_text = '\n'.join(formatted_lines)
        
        # Copy to clipboard
        clipboard = QApplication.clipboard()
        clipboard.setText(formatted_text)
        
        # Show confirmation
        self.tray_icon.showMessage(
            "Daily Log Copied",
            f"Copied {len(entries)} entries to clipboard.",
            QSystemTrayIcon.Information,
            3000
        )

    def on_timer_tick(self):
        """Called every interval."""
        if self.pause_action.isChecked():
            return

        # Check working hours
        now = datetime.datetime.now()
        if not (config.WORK_START_HOUR <= now.hour < config.WORK_END_HOUR):
            return

        # Show notification or dialog logic
        # User requested: "Not steal focus aggressively (normal window or notification behavior)"
        # Let's show a notification first.
        self.tray_icon.showMessage(
            "Hourly Check-in", 
            "What did you do in the past hour?", 
            QSystemTrayIcon.Information, 
            5000
        )
        # We can also connect the messageClicked signal if needed, 
        # but standard behavior on some windows versions is tricky.
        # Alternatively, just show the dialog but don't activate it?
        # Let's open the dialog.
        self.prompt_entry()

    def toggle_pause(self, checked):
        if checked:
            self.pause_action.setText("Resume Prompts")
        else:
            self.pause_action.setText("Pause Prompts")

    def quit_app(self):
        self.app.quit()

import datetime # Helper for timer logic
