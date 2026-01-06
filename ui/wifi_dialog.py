from PySide6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QPushButton, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class WiFiDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._ui()
    
    def _ui(self):
        self.setWindowTitle("WiFi Networks")
        self.setModal(True)
        self.setFixedSize(500, 600)
        self.setStyleSheet("background:#1b2433; color:white;")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        title = QLabel("Available Networks")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        self.network_list = QListWidget()
        self.network_list.setFont(QFont("Arial", 14))
        self.network_list.setStyleSheet("""
            QListWidget {
                background:#2a2f3a;
                border:2px solid #3a3f4b;
                border-radius:8px;
            }
            QListWidget::item {
                padding:12px;
            }
            QListWidget::item:selected {
                background:#3f8cff;
            }
        """)
        
        # Demo networks
        self.network_list.addItems([
            "🔒 Office WiFi",
            "🔒 Building Network",
            "📶 Guest Network",
            "🔒 Engineering Lab"
        ])
        
        layout.addWidget(self.network_list)
        
        close_btn = QPushButton("Close")
        close_btn.setFont(QFont("Arial", 16))
        close_btn.setMinimumHeight(60)
        close_btn.setStyleSheet("QPushButton {background:#2a2f3a; color:white; border-radius:8px;}")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)