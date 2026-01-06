from PySide6.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QPushButton, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class AuthDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.authenticated = False
        self._ui()
    
    def _ui(self):
        self.setWindowTitle("Admin Login")
        self.setModal(True)
        self.setFixedSize(400, 250)
        self.setStyleSheet("background:#1b2433; color:white;")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        title = QLabel("Admin Authentication")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setFont(QFont("Arial", 16))
        self.password_input.setMinimumHeight(50)
        self.password_input.setStyleSheet("""
            QLineEdit {
                background:#2a2f3a;
                border:2px solid #3a3f4b;
                border-radius:8px;
                padding:10px;
                color:white;
            }
        """)
        layout.addWidget(self.password_input)
        
        login_btn = QPushButton("Login")
        login_btn.setFont(QFont("Arial", 16, QFont.Bold))
        login_btn.setMinimumHeight(50)
        login_btn.setStyleSheet(""""
            QPushButton {
                background:#3f8cff;
                color:white;
                border-radius:8px;
            }
            QPushButton:pressed {background:#2a5fb5;}
        """)
        login_btn.clicked.connect(self._verify)
        layout.addWidget(login_btn)
        
        self.error_lbl = QLabel("")
        self.error_lbl.setStyleSheet("color:#ff5252;")
        self.error_lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.error_lbl)
    
    def _verify(self):
        if self.db.verify_password(self.password_input.text()):
            self.authenticated = True
            self.accept()
        else:
            self.error_lbl.setText("Invalid password")
            self.password_input.clear()