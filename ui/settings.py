from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class SettingsScreen(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self._ui()
    
    def _ui(self):
        self.setWindowTitle("Settings")
        self.setModal(True)
        self.setFixedSize(600, 400)
        self.setStyleSheet("background:#1b2433; color:white;")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(30)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("Settings")
        title.setFont(QFont("Arial", 28, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Theme
        theme_row = QHBoxLayout()
        theme_lbl = QLabel("Theme:")
        theme_lbl.setFont(QFont("Arial", 18))
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        self.theme_combo.setCurrentText("Dark" if self.db.get_setting('theme') == 'dark' else "Light")
        self.theme_combo.setFont(QFont("Arial", 16))
        self.theme_combo.setMinimumHeight(50)
        
        theme_row.addWidget(theme_lbl)
        theme_row.addWidget(self.theme_combo)
        layout.addLayout(theme_row)
        
        # Language
        lang_row = QHBoxLayout()
        lang_lbl = QLabel("Language:")
        lang_lbl.setFont(QFont("Arial", 18))
        
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["English", "Français"])
        self.lang_combo.setCurrentText("English" if self.db.get_setting('language') == 'en' else "Français")
        self.lang_combo.setFont(QFont("Arial", 16))
        self.lang_combo.setMinimumHeight(50)
        
        lang_row.addWidget(lang_lbl)
        lang_row.addWidget(self.lang_combo)
        layout.addLayout(lang_row)
        
        layout.addStretch()
        
        # Buttons
        btn_row = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.setFont(QFont("Arial", 16, QFont.Bold))
        save_btn.setMinimumHeight(60)
        save_btn.setStyleSheet("QPushButton {background:#3f8cff; color:white; border-radius:8px;}")
        save_btn.clicked.connect(self._save)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFont(QFont("Arial", 16))
        cancel_btn.setMinimumHeight(60)
        cancel_btn.setStyleSheet("QPushButton {background:#2a2f3a; color:white; border-radius:8px;}")
        cancel_btn.clicked.connect(self.reject)
        
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)
    
    def _save(self):
        theme = 'dark' if self.theme_combo.currentText() == 'Dark' else 'light'
        lang = 'en' if self.lang_combo.currentText() == 'English' else 'fr'
        
        self.db.set_setting('theme', theme)
        self.db.set_setting('language', lang)
        self.accept()