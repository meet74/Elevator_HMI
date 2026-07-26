import hashlib

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QComboBox, QFrame, QScrollArea, QWidget,
    QLineEdit, QCheckBox, QSpinBox, QGraphicsDropShadowEffect,
    QGridLayout, QApplication, QInputDialog, QMessageBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QColor
from ui.theme_manager import ThemeManager
from hardware.io_map import IOBit, IO_INFO, IO_GROUPS, SAFETY_BITS, IOType



class AdvancedLoginDialog(QDialog):
    """Login dialog for advanced settings"""
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self._ui()
    
    def _ui(self):
        self.setWindowTitle("Advanced Settings Login")
        self.setModal(True)
        screen = QApplication.primaryScreen().availableGeometry()
        w = min(450, screen.width() - 20)
        h = min(420, screen.height() - 20)
        self.resize(w, h)
        self.setMinimumSize(360, 360)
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
        """Verify login credentials against the settings database.

        Username comes from the 'admin_username' setting (default
        'admin'); the password check goes through db.verify_password
        (sha256 for the SQLite database; the dev NullDatabase reads
        ELEVATOR_DEV_ADMIN_PASSWORD from the environment).
        """
        username = self.username_input.text()
        password = self.password_input.text()

        expected_user = self.db.get_setting('admin_username') or 'admin'
        if username == expected_user and self.db.verify_password(password):
            self.accept()
        else:
            self.error_lbl.setText("Invalid username or password")
            self.password_input.clear()


# ============================================================================
# ADVANCED SETTINGS DIALOG
# ============================================================================

# Group accent colours
_GROUP_COLORS = {
    'Safety':    '#f85149',
    'Position':  '#79c0ff',
    'Direction': '#d2a8ff',
    'Power':     '#ffa657',
    'Control':   '#56d364',
    'Car Calls': '#e3b341',
}


class AdvancedSettingsDialog(QDialog):
    """Advanced settings with live IO status monitoring panel"""

    def __init__(self, db, io_manager=None, parent=None, sm=None):
        super().__init__(parent)
        self.db = db
        self.io_manager = io_manager
        self.sm = sm  # state machine - needed for the emergency reset
        self._dots: dict = {}        # IOBit -> dot QLabel
        self._ready_lbl = None
        self._raw_lbl = None
        self._io_timer = None
        self._ui()
        if self.io_manager:
            self._io_timer = QTimer(self)
            self._io_timer.timeout.connect(self._refresh_io)
            self._io_timer.start(300)

    # ------------------------------------------------------------------
    # Close
    # ------------------------------------------------------------------
    def closeEvent(self, event):
        if self._io_timer:
            self._io_timer.stop()
        super().closeEvent(event)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------
    def _ui(self):
        self.setWindowTitle("Advanced Settings")
        self.setModal(True)

        screen = QApplication.primaryScreen().availableGeometry()
        w = min(860, screen.width() - 40)
        h = min(int(screen.height() * 0.90), screen.height() - 40)
        self.resize(w, h)
        self.setMinimumSize(640, 480)

        self.setStyleSheet("background: #0d1117; color: #e6edf3;")

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._make_header())

        # Scrollable body
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical {
                width: 6px; background: transparent; margin: 0;
            }
            QScrollBar::handle:vertical {
                background: rgba(100,100,100,0.45);
                border-radius: 3px; min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        body = QWidget()
        body.setStyleSheet("background: transparent;")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(24, 20, 24, 20)
        bl.setSpacing(18)

        if self.io_manager:
            bl.addWidget(self._make_io_card())

        bl.addWidget(self._make_warning())
        bl.addWidget(self._make_config_card())
        bl.addStretch()

        scroll.setWidget(body)
        root.addWidget(scroll)
        root.addWidget(self._make_footer())

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------
    def _make_header(self):
        header = QFrame()
        header.setFixedHeight(66)
        header.setStyleSheet("background: #161b22; border-bottom: 1px solid #30363d;")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(28, 0, 28, 0)

        title = QLabel("⚡  ADVANCED SETTINGS")
        title.setFont(QFont("SF Pro Display", 17, QFont.Bold))
        title.setStyleSheet("color: #d4a574; border: none; letter-spacing: 2px;")
        hl.addWidget(title)
        hl.addStretch()

        badge = QLabel("ADMINISTRATOR")
        badge.setFont(QFont("SF Pro Text", 9, QFont.Bold))
        badge.setStyleSheet("""
            color: #d4a574;
            background: rgba(212,165,116,0.12);
            border: 1px solid rgba(212,165,116,0.35);
            border-radius: 4px;
            padding: 4px 12px;
            letter-spacing: 2px;
        """)
        hl.addWidget(badge)
        return header

    # ------------------------------------------------------------------
    # IO Monitor card
    # ------------------------------------------------------------------
    def _make_io_card(self):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: rgba(22, 27, 34, 0.98);
                border: 1px solid rgba(212, 165, 116, 0.25);
                border-radius: 14px;
            }
        """)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 16, 20, 16)
        cl.setSpacing(14)

        # ---- card header row ----
        hrow = QHBoxLayout()
        ctitle = QLabel("LIVE IO MONITOR")
        ctitle.setFont(QFont("SF Pro Display", 12, QFont.Bold))
        ctitle.setStyleSheet("color: #e6edf3; border: none; letter-spacing: 3px;")
        hrow.addWidget(ctitle)
        hrow.addStretch()

        live = QLabel("● LIVE")
        live.setFont(QFont("SF Pro Text", 10, QFont.Bold))
        live.setStyleSheet("color: #3fb950; border: none; letter-spacing: 1px;")
        hrow.addWidget(live)
        cl.addLayout(hrow)

        # ---- READY badge ----
        self._ready_lbl = QLabel("NOT READY")
        self._ready_lbl.setFont(QFont("SF Pro Display", 14, QFont.Bold))
        self._ready_lbl.setAlignment(Qt.AlignCenter)
        self._ready_lbl.setFixedHeight(40)
        self._ready_lbl.setStyleSheet(self._ready_style(False))
        cl.addWidget(self._ready_lbl)

        # ---- separator ----
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: rgba(48,54,61,0.9); border: none;")
        cl.addWidget(sep)

        # ---- group cards in a 3-column grid ----
        grid = QGridLayout()
        grid.setSpacing(10)

        display_groups = ['Safety', 'Position', 'Direction', 'Power', 'Control', 'Car Calls']
        for idx, group_name in enumerate(display_groups):
            if group_name not in IO_GROUPS:
                continue
            accent = _GROUP_COLORS.get(group_name, '#888')
            group_card = self._make_group_card(group_name, IO_GROUPS[group_name], accent)
            row, col = divmod(idx, 3)
            grid.addWidget(group_card, row, col)

        cl.addLayout(grid)

        # ---- raw register row ----
        raw_row = QHBoxLayout()
        raw_title = QLabel("32-BIT REGISTER")
        raw_title.setFont(QFont("SF Pro Text", 9))
        raw_title.setStyleSheet("color: rgba(125,133,144,0.8); border: none; letter-spacing: 2px;")
        raw_row.addWidget(raw_title)
        raw_row.addStretch()

        self._raw_lbl = QLabel("0x00000000")
        self._raw_lbl.setFont(QFont("SF Mono", 11, QFont.Bold))
        self._raw_lbl.setStyleSheet("color: #d4a574; border: none; letter-spacing: 1px;")
        raw_row.addWidget(self._raw_lbl)
        cl.addLayout(raw_row)

        return card

    def _make_group_card(self, name: str, bits: list, accent: str) -> QFrame:
        f = QFrame()
        f.setStyleSheet(f"""
            QFrame {{
                background: rgba(13,17,23,0.85);
                border: 1px solid rgba(48,54,61,0.9);
                border-left: 3px solid {accent};
                border-radius: 8px;
            }}
        """)
        fl = QVBoxLayout(f)
        fl.setContentsMargins(10, 8, 10, 8)
        fl.setSpacing(4)

        title = QLabel(name.upper())
        title.setFont(QFont("SF Pro Text", 9, QFont.Bold))
        title.setStyleSheet(f"color: {accent}; border: none; letter-spacing: 2px; background: transparent;")
        fl.addWidget(title)

        for bit in bits:
            info = IO_INFO.get(bit)
            if not info:
                continue
            bit_name = info[0]

            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(5)

            dot = QLabel("●")
            dot.setFont(QFont("Arial", 9))
            dot.setFixedWidth(14)
            dot.setStyleSheet("color: rgba(255,80,80,0.8); border: none; background: transparent;")

            lbl = QLabel(bit_name)
            lbl.setFont(QFont("SF Mono", 10))
            lbl.setStyleSheet("color: rgba(170,180,190,0.85); border: none; background: transparent;")

            row.addWidget(dot)
            row.addWidget(lbl)
            row.addStretch()
            fl.addLayout(row)

            self._dots[bit] = dot

        return f

    # ------------------------------------------------------------------
    # IO refresh
    # ------------------------------------------------------------------
    @staticmethod
    def _ready_style(ok: bool) -> str:
        if ok:
            return """
                color: rgba(80,255,120,0.95);
                background: rgba(50,255,80,0.10);
                border: 1px solid rgba(80,255,120,0.35);
                border-radius: 6px; letter-spacing: 4px;
            """
        return """
            color: rgba(255,80,80,0.95);
            background: rgba(255,50,50,0.10);
            border: 1px solid rgba(255,80,80,0.35);
            border-radius: 6px; letter-spacing: 4px;
        """

    def _refresh_io(self):
        if not self.io_manager:
            return
        try:
            io_data = self.io_manager.getData()
        except Exception:
            return

        # Ready status
        all_ok = all(io_data & (1 << int(b)) for b in SAFETY_BITS)
        self._ready_lbl.setText("●  READY" if all_ok else "●  NOT READY")
        self._ready_lbl.setStyleSheet(self._ready_style(all_ok))

        # Raw hex
        self._raw_lbl.setText(f"0x{io_data:08X}")

        # Dots
        for bit, dot in self._dots.items():
            is_on = bool(io_data & (1 << int(bit)))
            dot.setStyleSheet(
                "color: rgba(80,255,120,0.95); border: none; background: transparent;"
                if is_on else
                "color: rgba(255,80,80,0.8); border: none; background: transparent;"
            )

    # ------------------------------------------------------------------
    # Warning
    # ------------------------------------------------------------------
    def _make_warning(self):
        w = QLabel("⚠  Caution: These settings affect elevator operation.")
        w.setFont(QFont("SF Pro Text", 11))
        w.setStyleSheet("""
            background: rgba(248,81,73,0.08);
            color: #f85149;
            padding: 14px 18px;
            border-radius: 8px;
            border: 1px solid rgba(248,81,73,0.28);
        """)
        return w

    # ------------------------------------------------------------------
    # Config card
    # ------------------------------------------------------------------
    def _make_config_card(self):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: rgba(22,27,34,0.95);
                border: 1px solid #30363d;
                border-radius: 14px;
            }
        """)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 18, 20, 18)
        cl.setSpacing(10)

        section_lbl = QLabel("SYSTEM CONFIGURATION")
        section_lbl.setFont(QFont("SF Pro Text", 10, QFont.Bold))
        section_lbl.setStyleSheet("color: #7d8590; border: none; letter-spacing: 2px;")
        cl.addWidget(section_lbl)

        configs = [
            ("🌐", "Network Configuration",  "Configure WiFi and network settings",     False),
            ("🎛", "Controller Settings",     "Hardware communication parameters",        False),
            ("🔧", "Maintenance Mode",        "Enable service and diagnostic mode",       False),
            ("📋", "System Logs",             "View operation and error logs",            False),
            ("🔄", "Factory Reset",           "Reset all settings to default values",     True),
        ]
        for icon, title, desc, danger in configs:
            cl.addWidget(self._make_action_btn(icon, title, desc, danger))

        # Emergency reset lives here, BEHIND the admin login - a sticky
        # EMERGENCY can otherwise only be cleared by a power cycle, with
        # the buzzer/emergency light left latched on the bus.
        reset_btn = self._make_action_btn(
            "🚨", "Reset Emergency Alarm",
            "Clear the emergency state and silence buzzer / emergency light",
            danger=True)
        reset_btn.clicked.connect(self._reset_emergency)
        cl.addWidget(reset_btn)

        pw_btn = self._make_action_btn(
            "🔑", "Change Admin Password",
            "Set a new administrator password for these settings")
        pw_btn.clicked.connect(self._change_admin_password)
        cl.addWidget(pw_btn)

        return card

    def _change_admin_password(self):
        """Store the sha256 of a new admin password in the settings DB."""
        new_pw, ok = QInputDialog.getText(
            self, "Change Admin Password", "New password:",
            QLineEdit.Password)
        if not ok or not new_pw:
            return
        confirm, ok = QInputDialog.getText(
            self, "Change Admin Password", "Confirm password:",
            QLineEdit.Password)
        if not ok:
            return
        if confirm != new_pw:
            QMessageBox.warning(self, "Change Admin Password",
                                "Passwords do not match")
            return
        self.db.set_setting(
            'admin_password', hashlib.sha256(new_pw.encode()).hexdigest())
        QMessageBox.information(self, "Change Admin Password",
                                "Admin password updated")

    def _reset_emergency(self):
        """Clear the sticky EMERGENCY state and drop the BZ/EL bits.

        After the reset the next update_from_io tick re-derives the true
        state from live IO - no extra re-sync needed here.
        """
        if not self.sm:
            return
        if self.sm.reset_emergency() and self.io_manager:
            self.io_manager.request_buzzer(False)
            self.io_manager.request_emergency_light(False)
            # Belt and braces (fix-spec W2): the pending-calls set should
            # already be empty by now, but the frame on the bus must prove
            # it too.
            self.io_manager.clear_all_car_calls()

    def _make_action_btn(self, icon, title, desc, danger=False):
        btn = QPushButton()
        btn.setFixedHeight(68)
        btn.setCursor(Qt.PointingHandCursor)

        if danger:
            btn.setStyleSheet("""
                QPushButton {
                    background: rgba(248,81,73,0.08);
                    border: 1px solid rgba(248,81,73,0.25);
                    border-radius: 10px;
                    text-align: left; padding: 12px;
                }
                QPushButton:hover {
                    background: rgba(248,81,73,0.16);
                    border: 1px solid #f85149;
                }
            """)
        else:
            btn.setStyleSheet("""
                QPushButton {
                    background: rgba(13,17,23,0.7);
                    border: 1px solid #30363d;
                    border-radius: 10px;
                    text-align: left; padding: 12px;
                }
                QPushButton:hover {
                    background: rgba(30,37,46,0.9);
                    border: 1px solid #d4a574;
                }
            """)

        bl = QVBoxLayout(btn)
        bl.setSpacing(3)
        bl.setContentsMargins(6, 0, 6, 0)

        title_lbl = QLabel(f"{icon}  {title}")
        title_lbl.setFont(QFont("SF Pro Text", 12, QFont.Bold))
        title_lbl.setStyleSheet(
            "color: #f85149; border: none; background: transparent;" if danger
            else "color: #e6edf3; border: none; background: transparent;"
        )

        desc_lbl = QLabel(desc)
        desc_lbl.setFont(QFont("SF Pro Text", 10))
        desc_lbl.setStyleSheet("color: #7d8590; border: none; background: transparent;")

        bl.addWidget(title_lbl)
        bl.addWidget(desc_lbl)
        return btn

    # ------------------------------------------------------------------
    # Footer
    # ------------------------------------------------------------------
    def _make_footer(self):
        footer = QFrame()
        footer.setFixedHeight(72)
        footer.setStyleSheet("background: #161b22; border-top: 1px solid #30363d;")
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(28, 12, 28, 12)

        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(48)
        close_btn.setFont(QFont("SF Pro Text", 13, QFont.Bold))
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background: #d4a574; color: #000000;
                border: none; border-radius: 8px; padding: 0 44px;
            }
            QPushButton:hover { background: #c9a169; }
        """)
        close_btn.clicked.connect(self.accept)

        fl.addStretch()
        fl.addWidget(close_btn)
        return footer
    

class SettingsScreen(QDialog):
    """Comprehensive elevator settings screen"""
    
    def __init__(self, db, parent=None, io_manager=None, sm=None):
        super().__init__(parent)
        self.db = db
        self.io_manager = io_manager
        self.sm = sm  # threaded through to AdvancedSettingsDialog
        self.theme = self._get_theme_colors()
        self._ui()
    
    def _get_theme_colors(self):
        """Get current theme colors"""
        theme_name = self.db.get_setting('theme') or 'luxury'
        theme_dict = ThemeManager.get_theme(theme_name)
        return {
            'BG': theme_dict.get('BG_DARK', theme_dict.get('BG', '#0d1117')),
            'CARD': theme_dict.get('GLASS_BG', '#161b22'),
            'BORDER': theme_dict.get('GLASS_BORDER', '#30363d'),
            'TEXT': theme_dict.get('TEXT_PRIMARY', '#e6edf3'),
            'TEXT_DIM': theme_dict.get('TEXT_SECONDARY', '#7d8590'),
            'ACCENT': theme_dict.get('ACCENT', '#d4a574'),
            'BUTTON_BG': theme_dict.get('GLASS_DISABLED', '#21262d')
        }
    
    def _ui(self):
        self.setWindowTitle("Settings")
        self.setModal(True)
        screen = QApplication.primaryScreen().availableGeometry()
        w = min(700, screen.width() - 20)
        h = min(900, screen.height() - 20)
        self.resize(w, h)
        self.setMinimumSize(400, 500)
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
        self.theme_combo.addItems(["Luxury", "Bentley", "Roy Purple"])
        current_theme = self.db.get_setting('theme') or 'luxury'
        theme_map = {'luxury': "Luxury", 'bentley': "Bentley", 'roy': "Roy Purple"}
        self.theme_combo.setCurrentText(theme_map.get(current_theme, "Luxury"))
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
        door_val = self.db.get_setting('door_open_time')
        try:
            val = int(door_val) if door_val is not None else 5
        except ValueError:
            val = 5
        self.door_time_spin.setValue(val)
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
        sound_val = self.db.get_setting('sound_enabled')
        self.sound_check.setChecked(str(sound_val).lower() == 'true' if sound_val is not None else True)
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
        voice_val = self.db.get_setting('voice_enabled')
        self.voice_check.setChecked(str(voice_val).lower() == 'true' if voice_val is not None else False)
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
        bright_val = self.db.get_setting('brightness')
        try:
            val = int(bright_val) if bright_val is not None else 80
        except ValueError:
            val = 80
        self.brightness_spin.setValue(val)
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
        timeout_val = self.db.get_setting('screen_timeout')
        try:
            val = int(timeout_val) if timeout_val is not None else 5
        except ValueError:
            val = 5
        self.timeout_spin.setValue(val)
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
        arrow_val = self.db.get_setting('show_arrows')
        self.arrow_check.setChecked(str(arrow_val).lower() == 'true' if arrow_val is not None else True)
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
            advanced_dialog = AdvancedSettingsDialog(
                self.db, self.io_manager, self, sm=self.sm)
            advanced_dialog.exec()
    
    def _save_settings(self):
        """Save all settings"""
        # Save theme
        theme_map = {"Luxury": "luxury", "Bentley": "bentley", "Roy Purple": "roy"}
        theme = theme_map.get(self.theme_combo.currentText(), 'luxury')
        self.db.set_setting('theme', theme)
        
        # Save language
        lang = 'en' if self.lang_combo.currentText() == 'English' else 'fr'
        self.db.set_setting('language', lang)
        
        # Save other settings
        self.db.set_setting('door_open_time', str(self.door_time_spin.value()))
        self.db.set_setting('sound_enabled', str(self.sound_check.isChecked()))
        self.db.set_setting('voice_enabled', str(self.voice_check.isChecked()))
        self.db.set_setting('brightness', str(self.brightness_spin.value()))
        self.db.set_setting('screen_timeout', str(self.timeout_spin.value()))
        self.db.set_setting('show_arrows', str(self.arrow_check.isChecked()))
        
        self.accept()