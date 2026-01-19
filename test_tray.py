import sys
from PySide6.QtWidgets import QApplication, QSystemTrayIcon
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QBrush
from PySide6.QtCore import Qt

app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)

pixmap = QPixmap(64, 64)
pixmap.fill(Qt.transparent)
painter = QPainter(pixmap)
painter.setBrush(QColor("#0078D7"))
painter.drawEllipse(4, 4, 56, 56)
painter.setPen(Qt.white)
painter.drawText(20, 40, "DL")
painter.end()

tray_icon = QSystemTrayIcon(QIcon(pixmap), app)
tray_icon.setToolTip("Test Tray")
tray_icon.show()

print("Tray icon verified. Running loop.")
sys.exit(app.exec())
