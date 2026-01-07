from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, 
    QHBoxLayout, QFrame, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QColor
from ui.theme_manager import ThemeManager
from functools import partial


class MainScreen(QWidget):
    def __init__(self, sm, db, settings_callback, wifi_callback):
        super().__init__()
        self.sm = sm
        # self.db = db  # COMMENTED OUT
        self.settings_callback = settings_callback
        self.wifi_callback = wifi_callback
        
        # Hardcoded theme for now (no database)
        self.theme = ThemeManager.get_theme('dark')  # Always use dark theme
        
        self._ui()
        self._timer()
    
    def _ui(self):
        # Realistic elevator car background
        self.setStyleSheet(f"""
            QWidget {{
                background: {self.theme['BG']};
            }}
        """)
        
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        
        # Main content - centered
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(60, 40, 60, 40)
        content_layout.setSpacing(30)
        content_layout.setAlignment(Qt.AlignCenter)
        
        # Top - Settings and WiFi
        header = self._create_header()
        content_layout.addWidget(header)
        
        content_layout.addSpacing(20)
        
        # Digital Display
        display = self._create_digital_display()
        content_layout.addWidget(display, alignment=Qt.AlignCenter)
        
        content_layout.addSpacing(30)
        
        # Floor Buttons (Vertical, centered)
        buttons_container = self._create_floor_buttons()
        content_layout.addWidget(buttons_container, alignment=Qt.AlignCenter)
        
        content_layout.addSpacing(40)
        
        # Door + Emergency Controls (Horizontal row)
        controls = self._create_control_row()
        content_layout.addWidget(controls, alignment=Qt.AlignCenter)
        
        content_layout.addStretch()
        
        root.addWidget(content)
    
    def _create_header(self):
        """Small header with icons"""
        header = QWidget()
        header.setStyleSheet("background: transparent;")
        header.setMaximumWidth(400)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        logo = QLabel("ELEVATOR")
        logo.setFont(QFont("Arial", 10, QFont.Bold))
        logo.setStyleSheet(f"color:{self.theme['TEXT_SECONDARY']}; background:transparent;")
        
        self.wifi_btn = self._small_icon_btn("📶")
        self.settings_btn = self._small_icon_btn("⚙️")
        
        self.wifi_btn.clicked.connect(self.wifi_callback)
        self.settings_btn.clicked.connect(self.settings_callback)
        
        layout.addWidget(logo)
        layout.addStretch()
        layout.addWidget(self.wifi_btn)
        layout.addWidget(self.settings_btn)
        
        return header
    
    def _create_digital_display(self):
        """Digital floor display with direction arrows"""
        display_frame = QFrame()
        display_frame.setFixedSize(380, 160)
        display_frame.setStyleSheet(f"""
            QFrame {{
                background: {self.theme['DISPLAY_BG']};
                border: 3px solid {self.theme['METAL']};
                border-radius: 12px;
            }}
        """)
        
        layout = QVBoxLayout(display_frame)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)
        
        # Status indicator
        status_row = QHBoxLayout()
        self.status_dot = QLabel("●")
        self.status_dot.setFont(QFont("Arial", 14))
        self.status_dot.setStyleSheet("color:#10b981; background:transparent; border:none;")
        
        self.header_status = QLabel("READY")
        self.header_status.setFont(QFont("Arial", 10, QFont.Bold))
        self.header_status.setStyleSheet(f"color:{self.theme['TEXT_SECONDARY']}; background:transparent; border:none;")
        
        status_row.addWidget(self.status_dot)
        status_row.addWidget(self.header_status)
        status_row.addStretch()
        layout.addLayout(status_row)
        
        # Floor display - PERFECTLY CENTERED
        floor_container = QWidget()
        floor_container.setStyleSheet("background:transparent; border:none;")
        floor_layout = QHBoxLayout(floor_container)
        floor_layout.setContentsMargins(0, 0, 0, 0)
        floor_layout.setSpacing(0)
        
        # Create a single centered widget containing arrow + floor
        center_widget = QWidget()
        center_widget.setStyleSheet("background:transparent; border:none;")
        center_layout = QHBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(15)
        
        # Direction arrow (left of number)
        self.direction_arrow = QLabel("")
        self.direction_arrow.setAlignment(Qt.AlignCenter)
        self.direction_arrow.setFont(QFont("Arial", 42, QFont.Bold))
        self.direction_arrow.setStyleSheet(f"""
            color:{self.theme['BUTTON_ACTIVE']}; 
            background:transparent; 
            border:none;
        """)
        
        # Large floor number
        self.floor_lbl = QLabel("1")
        self.floor_lbl.setAlignment(Qt.AlignCenter)
        self.floor_lbl.setFont(QFont("Arial", 64, QFont.Bold))
        self.floor_lbl.setStyleSheet(f"""
            color:{self.theme['BUTTON_ACTIVE']}; 
            background:transparent; 
            border:none;
        """)
        
        center_layout.addWidget(self.direction_arrow)
        center_layout.addWidget(self.floor_lbl)
        
        # Center the combined widget
        floor_layout.addStretch()
        floor_layout.addWidget(center_widget)
        floor_layout.addStretch()
        
        layout.addWidget(floor_container)
        
        # Status text
        self.state_lbl = QLabel("Ready")
        self.state_lbl.setAlignment(Qt.AlignCenter)
        self.state_lbl.setFont(QFont("Arial", 12))
        self.state_lbl.setStyleSheet(f"color:{self.theme['TEXT_SECONDARY']}; background:transparent; border:none;")
        layout.addWidget(self.state_lbl)
        
        # Glow effect
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(35)
        glow.setXOffset(0)
        glow.setYOffset(0)
        glow.setColor(QColor(212, 165, 116, 50))
        display_frame.setGraphicsEffect(glow)
        
        return display_frame
    
    def _create_floor_buttons(self):
        """Vertical centered floor buttons"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignCenter)
        
        self.floor_buttons = {}
        floors = [4, 3, 2, 1]  # Top to bottom
        
        for floor in floors:
            btn = self._create_floor_button(str(floor))
            # FIX: Use partial for proper binding
            btn.clicked.connect(partial(self.sm.request_floor, floor))
            self.floor_buttons[floor] = btn
            layout.addWidget(btn, alignment=Qt.AlignCenter)
        
        return container

    
    def _create_floor_button(self, text):
        """Circular floor button"""
        btn = QPushButton(text)
        btn.setFixedSize(85, 85)
        btn.setFont(QFont("Arial", 32, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)
        btn.setProperty("floor", text)  # Store floor number
        
        self._update_floor_button_style(btn, False)
        
        return btn
    
    def _update_floor_button_style(self, btn, active=False):
        """Update floor button style (active or normal)"""
        if active:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {self.theme['BUTTON_ACTIVE']};
                    color: #000000;
                    border: 3px solid {self.theme['BUTTON_ACTIVE']};
                    border-radius: 42px;
                }}
            """)
            
            # Active glow
            glow = QGraphicsDropShadowEffect()
            glow.setBlurRadius(30)
            glow.setXOffset(0)
            glow.setYOffset(0)
            glow.setColor(QColor(212, 165, 116, 200))
            btn.setGraphicsEffect(glow)
        else:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {self.theme['BUTTON_BG']};
                    color: {self.theme['BUTTON_TEXT']};
                    border: 2px solid {self.theme['BUTTON_BORDER']};
                    border-radius: 42px;
                }}
                
                QPushButton:hover {{
                    border: 3px solid {self.theme['BUTTON_ACTIVE']};
                    color: {self.theme['BUTTON_ACTIVE']};
                }}
                
                QPushButton:pressed {{
                    background: {self.theme['BUTTON_ACTIVE']};
                    color: #000000;
                    border: 3px solid {self.theme['BUTTON_ACTIVE']};
                }}
                
                QPushButton:disabled {{
                    background: rgba(30, 35, 45, 0.5);
                    color: {self.theme['BUTTON_TEXT_DIM']};
                    border: 2px solid rgba(60, 65, 75, 0.5);
                }}
            """)
            
            # Normal shadow
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(18)
            shadow.setXOffset(0)
            shadow.setYOffset(4)
            shadow.setColor(QColor(0, 0, 0, 100))
            btn.setGraphicsEffect(shadow)
    
    def _set_floor_active(self, btn, active=True):
        """Light up selected floor (REMOVED - using _update_floor_button_style instead)"""
        self._update_floor_button_style(btn, active)
    
    def _create_control_row(self):
        """Horizontal row: Open | Close | Emergency"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(container)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Open door button (icon only)
        self.open_btn = self._create_icon_button("《 《")
        self.open_btn.clicked.connect(self.sm.request_door_open)
        
        # Close door button (icon only)
        self.close_btn = self._create_icon_button("》 》")
        self.close_btn.clicked.connect(self.sm.request_door_close)
        
        # Emergency button (icon only)
        self.emg_btn = self._create_emergency_button()
        self.emg_btn.clicked.connect(self.sm.request_emergency)
        
        layout.addWidget(self.open_btn)
        layout.addWidget(self.close_btn)
        layout.addWidget(self.emg_btn)
        
        return container
    
    def _create_icon_button(self, icon):
        """Circular icon button (same size as floor buttons)"""
        btn = QPushButton(icon)
        btn.setFixedSize(85, 85)
        btn.setFont(QFont("Arial", 24, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {self.theme['BUTTON_BG']};
                color: {self.theme['BUTTON_TEXT']};
                border: 2px solid {self.theme['BUTTON_BORDER']};
                border-radius: 42px;
            }}
            
            QPushButton:hover {{
                border: 3px solid {self.theme['BUTTON_ACTIVE']};
                color: {self.theme['BUTTON_ACTIVE']};
            }}
            
            QPushButton:pressed {{
                background: {self.theme['BUTTON_ACTIVE']};
                color: #000000;
                border: 3px solid {self.theme['BUTTON_ACTIVE']};
            }}
            
            QPushButton:disabled {{
                background: rgba(30, 35, 45, 0.5);
                color: {self.theme['BUTTON_TEXT_DIM']};
                border: 2px solid rgba(60, 65, 75, 0.5);
            }}
        """)
        
        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(18)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 100))
        btn.setGraphicsEffect(shadow)
        
        return btn
    
    def _create_emergency_button(self):
        """Emergency button (same size, red)"""
        btn = QPushButton("⚠")
        btn.setFixedSize(85, 85)
        btn.setFont(QFont("Arial", 32, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {self.theme['EMG_BG']};
                color: white;
                border: 3px solid #8e1b1b;
                border-radius: 42px;
            }}
            
            QPushButton:pressed {{
                background: #8e1b1b;
            }}
        """)
        
        # Red glow
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(35)
        glow.setXOffset(0)
        glow.setYOffset(0)
        glow.setColor(QColor(198, 40, 40, 160))
        btn.setGraphicsEffect(glow)
        
        return btn
    
    def _small_icon_btn(self, icon):
        """Small icon button for header"""
        btn = QPushButton(icon)
        btn.setFixedSize(30, 30)
        btn.setFont(QFont("Arial", 12))
        btn.setCursor(Qt.PointingHandCursor)
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {self.theme['TEXT_SECONDARY']};
                border: 1px solid {self.theme['BUTTON_BORDER']};
                border-radius: 15px;
            }}
            
            QPushButton:hover {{
                color: {self.theme['BUTTON_ACTIVE']};
                border: 1px solid {self.theme['BUTTON_ACTIVE']};
            }}
        """)
        
        return btn
    
    def _timer(self):
        """Update UI periodically"""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh)
        self.timer.start(200)
    
    def _refresh(self):
        """Refresh UI state"""
        state = self.sm.state.value
        
        # Update floor display - ALWAYS show current floor from state machine
        if self.sm.floor is not None:
            self.floor_lbl.setText(str(self.sm.floor))
        
        # Update direction arrow based on movement
        if state == "MOVING_UP":
            self.direction_arrow.setText("▲")
            self.direction_arrow.setStyleSheet(f"""
                color:{self.theme['BUTTON_ACTIVE']}; 
                background:transparent; 
                border:none;
            """)
        elif state == "MOVING_DOWN":
            self.direction_arrow.setText("▼")
            self.direction_arrow.setStyleSheet(f"""
                color:{self.theme['BUTTON_ACTIVE']}; 
                background:transparent; 
                border:none;
            """)
        else:
            # Hide arrow when idle
            self.direction_arrow.setText("")
        
        # Update status
        status_map = {
            "DISCONNECTED": "Offline",
            "IDLE": "Ready",
            "MOVING_UP": "Going Up",
            "MOVING_DOWN": "Going Down",
            "DOOR_OPEN": "Door Open",
            "DOOR_OPENING": "Opening",
            "DOOR_CLOSING": "Closing",
            "EMERGENCY": "EMERGENCY!",
            "LEVELING": "Leveling"
        }
        
        self.state_lbl.setText(status_map.get(state, state))
        self.header_status.setText(status_map.get(state, state).upper())
        
        # Status indicator color
        if state == "EMERGENCY":
            self.status_dot.setStyleSheet("color:#ef4444; background:transparent; border:none;")
        elif state == "DISCONNECTED":
            self.status_dot.setStyleSheet("color:#6b7280; background:transparent; border:none;")
        elif state in ["MOVING_UP", "MOVING_DOWN"]:
            self.status_dot.setStyleSheet("color:#f59e0b; background:transparent; border:none;")
        else:
            self.status_dot.setStyleSheet("color:#10b981; background:transparent; border:none;")
        
        # Button states - Enable/disable based on elevator state
        can_press = state in ["IDLE", "DOOR_OPEN"]
        
        # Update all floor buttons
        for floor, btn in self.floor_buttons.items():
            btn.setEnabled(can_press)
            
            # Highlight button if it's the target floor
            is_target = (hasattr(self.sm, 'target_floor') and 
                        self.sm.target_floor is not None and 
                        floor == self.sm.target_floor)
            
            # Update button appearance
            self._update_floor_button_style(btn, is_target)
        
        # Door controls
        self.open_btn.setEnabled(state == "IDLE")
        self.close_btn.setEnabled(state == "DOOR_OPEN")
    
    def refresh_theme(self):
        """Reload theme - DISABLED (no database)"""
        print("\n⚙️  Theme refresh requested")
        print("ℹ️  Theme switching disabled in simplified mode\n")
        # self.theme = ThemeManager.get_theme(self.db.get_setting('theme'))
        # for i in reversed(range(self.layout().count())): 
        #     widget = self.layout().itemAt(i).widget()
        #     if widget:
        #         widget.setParent(None)
        # self._ui()