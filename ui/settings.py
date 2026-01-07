from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QComboBox, QFrame, QScrollArea, QWidget,
    QLineEdit, QCheckBox, QSpinBox, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor



class AdvancedLoginDialog(QDialog):
    """Login dialog for advanced settings"""
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self._ui()
    
    def _ui(self):
        self.setWindowTitle("Advanced Settings Login")
        self.setModal(True)
        self.setFixedSize(450, 350)
        self.setStyleSheet("background: #161b22; color: #e6edf3;")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # Icon
        icon = QLabel("🔐")
        icon.setFont(QFont("Arial", 48))
        icon.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon)
        
        # Title
        title = QLabel("Administrator Access")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel("Enter credentials to access advanced settings")
        subtitle.setFont(QFont("Arial", 11))
        subtitle.setStyleSheet("color: #7d8590;")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(10)
        
        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setFont(QFont("Arial", 13))
        self.username_input.setMinimumHeight(50)
        self.username_input.setStyleSheet("""
            QLineEdit {
                background: #0d1117;
                border: 2px solid #30363d;
                border-radius: 8px;
                padding: 10px;
                color: #e6edf3;
            }
            QLineEdit:focus {
                border: 2px solid #d4a574;
            }
        """)
        layout.addWidget(self.username_input)
        
        # Password
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Password")
        self.password_input.setFont(QFont("Arial", 13))
        self.password_input.setMinimumHeight(50)
        self.password_input.setStyleSheet("""
            QLineEdit {
                background: #0d1117;
                border: 2px solid #30363d;
                border-radius: 8px;
                padding: 10px;
                color: #e6edf3;
            }
            QLineEdit:focus {
                border: 2px solid #d4a574;
            }
        """)
        layout.addWidget(self.password_input)
        
        # Error label
        self.error_lbl = QLabel("")
        self.error_lbl.setStyleSheet("color: #f85149;")
        self.error_lbl.setAlignment(Qt.AlignCenter)
        self.error_lbl.setFont(QFont("Arial", 10))
        layout.addWidget(self.error_lbl)
        
        layout.addSpacing(10)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(50)
        cancel_btn.setFont(QFont("Arial", 12))
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 2px solid #30363d;
                border-radius: 8px;
                color: #e6edf3;
                padding: 0 20px;
            }
            QPushButton:hover {
                border: 2px solid #d4a574;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        login_btn = QPushButton("Login")
        login_btn.setFixedHeight(50)
        login_btn.setFont(QFont("Arial", 12, QFont.Bold))
        login_btn.setStyleSheet("""
            QPushButton {
                background: #d4a574;
                color: #000000;
                border: none;
                border-radius: 8px;
                padding: 0 30px;
            }
            QPushButton:hover {
                background: #c9a169;
            }
        """)
        login_btn.clicked.connect(self._verify_login)
        
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(login_btn)
        layout.addLayout(btn_layout)
    
    def _verify_login(self):
        """Verify login credentials"""
        username = self.username_input.text()
        password = self.password_input.text()
        
        # Check credentials (default: admin/admin123)
        if username == "admin" and self.db.verify_password(password):
            self.accept()
        else:
            self.error_lbl.setText("Invalid username or password")
            self.password_input.clear()


# ============================================================================
# ADVANCED SETTINGS DIALOG
# ============================================================================
class AdvancedSettingsDialog(QDialog):
    """Advanced settings for administrators"""
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self._ui()
    
    def _ui(self):
        self.setWindowTitle("Advanced Settings")
        self.setModal(True)
        self.setFixedSize(700, 800)
        self.setStyleSheet("background: #0d1117; color: #e6edf3;")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(70)
        header.setStyleSheet("background: #161b22; border-bottom: 1px solid #30363d;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(30, 0, 30, 0)
        
        title = QLabel("⚡ Advanced Settings")
        title.setFont(QFont("Arial", 22, QFont.Bold))
        header_layout.addWidget(title)
        
        layout.addWidget(header)
        
        # Content
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(20)
        
        # Warning
        warning = QLabel("⚠️ Caution: These settings affect elevator operation")
        warning.setFont(QFont("Arial", 11))
        warning.setStyleSheet("""
            background: rgba(248, 81, 73, 0.1);
            color: #f85149;
            padding: 15px;
            border-radius: 8px;
            border: 1px solid rgba(248, 81, 73, 0.3);
        """)
        content_layout.addWidget(warning)
        
        # System settings
        content_layout.addWidget(QLabel("System Configuration"))
        
        # Network settings
        network_btn = self._create_adv_button("🌐 Network Configuration", "Configure WiFi and network settings")
        content_layout.addWidget(network_btn)
        
        # Controller settings
        controller_btn = self._create_adv_button("🎛️ Controller Settings", "Hardware communication parameters")
        content_layout.addWidget(controller_btn)
        
        # Maintenance mode
        maintenance_btn = self._create_adv_button("🔧 Maintenance Mode", "Enable service and diagnostic mode")
        content_layout.addWidget(maintenance_btn)
        
        # System logs
        logs_btn = self._create_adv_button("📋 System Logs", "View operation and error logs")
        content_layout.addWidget(logs_btn)
        
        # Factory reset
        reset_btn = self._create_adv_button("🔄 Factory Reset", "Reset all settings to default", danger=True)
        content_layout.addWidget(reset_btn)
        
        content_layout.addStretch()
        
        layout.addWidget(content)
        
        # Footer
        footer = QFrame()
        footer.setFixedHeight(80)
        footer.setStyleSheet("background: #161b22; border-top: 1px solid #30363d;")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(30, 15, 30, 15)
        
        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(50)
        close_btn.setFont(QFont("Arial", 13, QFont.Bold))
        close_btn.setStyleSheet("""
            QPushButton {
                background: #d4a574;
                color: #000000;
                border: none;
                border-radius: 8px;
                padding: 0 40px;
            }
        """)
        close_btn.clicked.connect(self.accept)
        
        footer_layout.addStretch()
        footer_layout.addWidget(close_btn)
        
        layout.addWidget(footer)
    
    def _create_adv_button(self, title, description, danger=False):
        """Create advanced setting button"""
        btn = QPushButton()
        btn.setFixedHeight(70)
        btn.setCursor(Qt.PointingHandCursor)
        
        if danger:
            style = """
                QPushButton {
                    background: rgba(248, 81, 73, 0.1);
                    border: 2px solid rgba(248, 81, 73, 0.3);
                    border-radius: 10px;
                    text-align: left;
                    padding: 15px;
                }
                QPushButton:hover {
                    background: rgba(248, 81, 73, 0.2);
                    border: 2px solid #f85149;
                }
            """
        else:
            style = """
                QPushButton {
                    background: #161b22;
                    border: 2px solid #30363d;
                    border-radius: 10px;
                    text-align: left;
                    padding: 15px;
                }
                QPushButton:hover {
                    border: 2px solid #d4a574;
                }
            """
        
        btn.setStyleSheet(style)
        
        # Create layout for button content
        layout = QVBoxLayout(btn)
        layout.setSpacing(5)
        
        title_lbl = QLabel(title)
        title_lbl.setFont(QFont("Arial", 13, QFont.Bold))
        
        desc_lbl = QLabel(description)
        desc_lbl.setFont(QFont("Arial", 10))
        desc_lbl.setStyleSheet("color: #7d8590;")
        
        layout.addWidget(title_lbl)
        layout.addWidget(desc_lbl)
        
        return btn
    

class SettingsScreen(QDialog):
    """Comprehensive elevator settings screen"""
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.theme = self._get_theme_colors()
        self._ui()
    
    def _get_theme_colors(self):
        """Get current theme colors"""
        theme_name = self.db.get_setting('theme')
        if theme_name == 'dark':
            return {
                'BG': '#0d1117',
                'CARD': '#161b22',
                'BORDER': '#30363d',
                'TEXT': '#e6edf3',
                'TEXT_DIM': '#7d8590',
                'ACCENT': '#d4a574',
                'BUTTON_BG': '#21262d'
            }
        else:
            return {
                'BG': '#f6f8fa',
                'CARD': '#ffffff',
                'BORDER': '#d0d7de',
                'TEXT': '#24292f',
                'TEXT_DIM': '#57606a',
                'ACCENT': '#0969da',
                'BUTTON_BG': '#f6f8fa'
            }
    
    def _ui(self):
        self.setWindowTitle("Settings")
        self.setModal(True)
        self.setFixedSize(700, 900)
        self.setStyleSheet(f"background:{self.theme['BG']}; color:{self.theme['TEXT']};")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = self._create_header()
        layout.addWidget(header)
        
        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                width: 8px;
                background: transparent;
            }
            QScrollBar::handle:vertical {
                background: rgba(100, 100, 100, 0.5);
                border-radius: 4px;
            }
        """)
        
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 20, 30, 30)
        content_layout.setSpacing(20)
        
        # General Settings Section
        general_section = self._create_general_settings()
        content_layout.addWidget(general_section)
        
        # Elevator Settings Section
        elevator_section = self._create_elevator_settings()
        content_layout.addWidget(elevator_section)
        
        # Display Settings Section
        display_section = self._create_display_settings()
        content_layout.addWidget(display_section)
        
        # Advanced Settings Button
        advanced_btn = self._create_advanced_button()
        content_layout.addWidget(advanced_btn)
        
        content_layout.addStretch()
        
        scroll.setWidget(content)
        layout.addWidget(scroll)
        
        # Footer buttons
        footer = self._create_footer()
        layout.addWidget(footer)
    
    def _create_header(self):
        """Settings header"""
        header = QFrame()
        header.setFixedHeight(70)
        header.setStyleSheet(f"""
            QFrame {{
                background: {self.theme['CARD']};
                border-bottom: 1px solid {self.theme['BORDER']};
            }}
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(30, 0, 30, 0)
        
        title = QLabel("⚙ Settings")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet("border: none;")
        
        layout.addWidget(title)
        layout.addStretch()
        
        return header
    
    def _create_general_settings(self):
        """General settings section"""
        section = self._create_section("General Settings")
        layout = section.layout()
        
        # Language
        lang_row = self._create_setting_row(
            "Language",
            "Select interface language"
        )
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["English", "Français"])
        self.lang_combo.setCurrentText(
            "English" if self.db.get_setting('language') == 'en' else "Français"
        )
        self.lang_combo.setFixedHeight(45)
        self.lang_combo.setFont(QFont("Arial", 12))
        self.lang_combo.setStyleSheet(self._combo_style())
        lang_row.layout().addWidget(self.lang_combo)
        layout.addWidget(lang_row)
        
        # Theme
        theme_row = self._create_setting_row(
            "Theme",
            "Choose color scheme"
        )
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark Mode", "Light Mode"])
        self.theme_combo.setCurrentText(
            "Dark Mode" if self.db.get_setting('theme') == 'dark' else "Light Mode"
        )
        self.theme_combo.setFixedHeight(45)
        self.theme_combo.setFont(QFont("Arial", 12))
        self.theme_combo.setStyleSheet(self._combo_style())
        theme_row.layout().addWidget(self.theme_combo)
        layout.addWidget(theme_row)
        
        return section
    
    def _create_elevator_settings(self):
        """Elevator operation settings"""
        section = self._create_section("Elevator Settings")
        layout = section.layout()
        
        # Door open time
        door_row = self._create_setting_row(
            "Door Open Time",
            "Duration doors stay open (seconds)"
        )
        self.door_time_spin = QSpinBox()
        self.door_time_spin.setRange(3, 30)
        self.door_time_spin.setValue(5)
        self.door_time_spin.setFixedHeight(45)
        self.door_time_spin.setFixedWidth(100)
        self.door_time_spin.setFont(QFont("Arial", 12))
        self.door_time_spin.setStyleSheet(self._spin_style())
        door_row.layout().addWidget(self.door_time_spin)
        layout.addWidget(door_row)
        
        # Sound notifications
        sound_row = self._create_setting_row(
            "Sound Notifications",
            "Enable audio feedback"
        )
        self.sound_check = QCheckBox()
        self.sound_check.setChecked(True)
        self.sound_check.setFixedHeight(45)
        self.sound_check.setStyleSheet(self._checkbox_style())
        sound_row.layout().addWidget(self.sound_check)
        layout.addWidget(sound_row)
        
        # Voice announcements
        voice_row = self._create_setting_row(
            "Voice Announcements",
            "Announce floor numbers"
        )
        self.voice_check = QCheckBox()
        self.voice_check.setChecked(False)
        self.voice_check.setFixedHeight(45)
        self.voice_check.setStyleSheet(self._checkbox_style())
        voice_row.layout().addWidget(self.voice_check)
        layout.addWidget(voice_row)
        
        return section
    
    def _create_display_settings(self):
        """Display settings section"""
        section = self._create_section("Display Settings")
        layout = section.layout()
        
        # Brightness
        bright_row = self._create_setting_row(
            "Screen Brightness",
            "Adjust display brightness level"
        )
        self.brightness_spin = QSpinBox()
        self.brightness_spin.setRange(10, 100)
        self.brightness_spin.setValue(80)
        self.brightness_spin.setSuffix("%")
        self.brightness_spin.setFixedHeight(45)
        self.brightness_spin.setFixedWidth(100)
        self.brightness_spin.setFont(QFont("Arial", 12))
        self.brightness_spin.setStyleSheet(self._spin_style())
        bright_row.layout().addWidget(self.brightness_spin)
        layout.addWidget(bright_row)
        
        # Screen timeout
        timeout_row = self._create_setting_row(
            "Screen Timeout",
            "Dim screen after inactivity (minutes)"
        )
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 30)
        self.timeout_spin.setValue(5)
        self.timeout_spin.setFixedHeight(45)
        self.timeout_spin.setFixedWidth(100)
        self.timeout_spin.setFont(QFont("Arial", 12))
        self.timeout_spin.setStyleSheet(self._spin_style())
        timeout_row.layout().addWidget(self.timeout_spin)
        layout.addWidget(timeout_row)
        
        # Show floor arrows
        arrow_row = self._create_setting_row(
            "Direction Arrows",
            "Show up/down indicators"
        )
        self.arrow_check = QCheckBox()
        self.arrow_check.setChecked(True)
        self.arrow_check.setFixedHeight(45)
        self.arrow_check.setStyleSheet(self._checkbox_style())
        arrow_row.layout().addWidget(self.arrow_check)
        layout.addWidget(arrow_row)
        
        return section
    
    def _create_advanced_button(self):
        """Advanced settings access button"""
        btn = QPushButton("🔒 Advanced Settings")
        btn.setFixedHeight(60)
        btn.setFont(QFont("Arial", 14, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {self.theme['ACCENT']};
                color: #000000;
                border: none;
                border-radius: 10px;
                padding: 10px;
            }}
            QPushButton:hover {{
                background: {self.theme['ACCENT']};
                opacity: 0.9;
            }}
            QPushButton:pressed {{
                background: {self.theme['ACCENT']};
            }}
        """)
        btn.clicked.connect(self._open_advanced_settings)
        
        return btn
    
    def _create_section(self, title):
        """Create settings section card"""
        section = QFrame()
        section.setStyleSheet(f"""
            QFrame {{
                background: {self.theme['CARD']};
                border: 1px solid {self.theme['BORDER']};
                border-radius: 12px;
            }}
        """)
        
        layout = QVBoxLayout(section)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Section title
        title_lbl = QLabel(title)
        title_lbl.setFont(QFont("Arial", 16, QFont.Bold))
        title_lbl.setStyleSheet("border: none;")
        layout.addWidget(title_lbl)
        
        return section
    
    def _create_setting_row(self, title, description):
        """Create individual setting row"""
        row = QWidget()
        row.setStyleSheet("background: transparent; border: none;")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Left side - labels
        left = QWidget()
        left.setStyleSheet("background: transparent; border: none;")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(2)
        
        title_lbl = QLabel(title)
        title_lbl.setFont(QFont("Arial", 13, QFont.Bold))
        title_lbl.setStyleSheet("border: none;")
        
        desc_lbl = QLabel(description)
        desc_lbl.setFont(QFont("Arial", 10))
        desc_lbl.setStyleSheet(f"color: {self.theme['TEXT_DIM']}; border: none;")
        
        left_layout.addWidget(title_lbl)
        left_layout.addWidget(desc_lbl)
        
        layout.addWidget(left)
        layout.addStretch()
        
        return row
    
    def _create_footer(self):
        """Footer with action buttons"""
        footer = QFrame()
        footer.setFixedHeight(80)
        footer.setStyleSheet(f"""
            QFrame {{
                background: {self.theme['CARD']};
                border-top: 1px solid {self.theme['BORDER']};
            }}
        """)
        
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(30, 15, 30, 15)
        layout.setSpacing(15)
        
        # Cancel button
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(50)
        cancel_btn.setFont(QFont("Arial", 13))
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {self.theme['TEXT']};
                border: 2px solid {self.theme['BORDER']};
                border-radius: 8px;
                padding: 0 30px;
            }}
            QPushButton:hover {{
                border: 2px solid {self.theme['ACCENT']};
                color: {self.theme['ACCENT']};
            }}
        """)
        cancel_btn.clicked.connect(self.reject)
        
        # Save button
        save_btn = QPushButton("Save Changes")
        save_btn.setFixedHeight(50)
        save_btn.setFont(QFont("Arial", 13, QFont.Bold))
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background: {self.theme['ACCENT']};
                color: #000000;
                border: none;
                border-radius: 8px;
                padding: 0 30px;
            }}
            QPushButton:hover {{
                opacity: 0.9;
            }}
        """)
        save_btn.clicked.connect(self._save_settings)
        
        layout.addStretch()
        layout.addWidget(cancel_btn)
        layout.addWidget(save_btn)
        
        return footer
    
    def _combo_style(self):
        return f"""
            QComboBox {{
                background: {self.theme['BUTTON_BG']};
                color: {self.theme['TEXT']};
                border: 2px solid {self.theme['BORDER']};
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }}
            QComboBox:hover {{
                border: 2px solid {self.theme['ACCENT']};
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox QAbstractItemView {{
                background: {self.theme['CARD']};
                color: {self.theme['TEXT']};
                selection-background-color: {self.theme['ACCENT']};
                border: 1px solid {self.theme['BORDER']};
            }}
        """
    
    def _spin_style(self):
        return f"""
            QSpinBox {{
                background: {self.theme['BUTTON_BG']};
                color: {self.theme['TEXT']};
                border: 2px solid {self.theme['BORDER']};
                border-radius: 8px;
                padding: 10px;
            }}
            QSpinBox:hover {{
                border: 2px solid {self.theme['ACCENT']};
            }}
        """
    
    def _checkbox_style(self):
        return f"""
            QCheckBox::indicator {{
                width: 40px;
                height: 40px;
                border: 2px solid {self.theme['BORDER']};
                border-radius: 8px;
                background: {self.theme['BUTTON_BG']};
            }}
            QCheckBox::indicator:checked {{
                background: {self.theme['ACCENT']};
                border: 2px solid {self.theme['ACCENT']};
            }}
        """
    
    def _open_advanced_settings(self):
        """Open advanced settings with login"""
        login_dialog = AdvancedLoginDialog(self.db, self)
        if login_dialog.exec():
            advanced_dialog = AdvancedSettingsDialog(self.db, self)
            advanced_dialog.exec()
    
    def _save_settings(self):
        """Save all settings"""
        # Save theme
        theme = 'dark' if self.theme_combo.currentText() == 'Dark Mode' else 'light'
        self.db.set_setting('theme', theme)
        
        # Save language
        lang = 'en' if self.lang_combo.currentText() == 'English' else 'fr'
        self.db.set_setting('language', lang)
        
        # Save other settings (would be implemented in full version)
        # self.db.set_setting('door_time', self.door_time_spin.value())
        # etc...
        
        self.accept()