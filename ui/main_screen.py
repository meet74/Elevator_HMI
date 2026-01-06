from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, 
    QHBoxLayout, QGridLayout, QFrame, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect
from PySide6.QtGui import QFont, QPalette, QColor
from ui.theme_manager import ThemeManager


class MainScreen(QWidget):
    def __init__(self, sm, db, settings_callback, wifi_callback):
        super().__init__()
        self.sm = sm
        self.db = db
        self.settings_callback = settings_callback
        self.wifi_callback = wifi_callback
        self.theme = ThemeManager.get_theme(db.get_setting('theme'))
        self._ui()
        self._timer()
    
    def _ui(self):
        # Main background with gradient
        self.setStyleSheet(f"""
            QWidget {{
                background: {self.theme['BG']};
            }}
        """)
        
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        
        # ==================== HEADER ====================
        header = self._create_header()
        root.addWidget(header)
        
        # ==================== MAIN CONTENT ====================
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(40, 20, 40, 40)
        content_layout.setSpacing(30)
        
        # Current Floor Display (Glass Card)
        floor_card = self._create_floor_display()
        content_layout.addWidget(floor_card)
        
        # Floor Selection Grid
        floor_grid = self._create_floor_grid()
        content_layout.addLayout(floor_grid, stretch=1)
        
        # Door Controls
        door_controls = self._create_door_controls()
        content_layout.addWidget(door_controls)
        
        # Emergency Button
        emergency = self._create_emergency_button()
        content_layout.addWidget(emergency)
        
        root.addWidget(content)
    
    def _add_glass_effect(self, widget):
        """Add glassmorphism shadow effect"""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setXOffset(0)
        shadow.setYOffset(8)
        shadow.setColor(QColor(0, 0, 0, 60))
        widget.setGraphicsEffect(shadow)
    
    def _create_header(self):
        """Glass morphism header"""
        header = QFrame()
        header.setFixedHeight(80)
        header.setStyleSheet(f"""
            QFrame {{
                background: {self.theme['PANEL']};
                border: 1px solid {self.theme['GLASS_BORDER']};
                border-left: none;
                border-right: none;
                border-top: none;
            }}
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(30, 0, 30, 0)
        
        # Logo/Brand
        logo = QLabel("ELEVATOR")
        logo.setFont(QFont("Arial", 18, QFont.Bold))
        logo.setStyleSheet(f"color:{self.theme['BTN_ACTIVE']}; border:none; background:transparent;")
        
        # Status indicator with glow
        self.status_dot = QLabel("●")
        self.status_dot.setFont(QFont("Arial", 20))
        self.status_dot.setStyleSheet(f"""
            color:#10b981; 
            border:none;
            background:transparent;
        """)
        
        self.header_status = QLabel("READY")
        self.header_status.setFont(QFont("Arial", 11, QFont.Bold))
        self.header_status.setStyleSheet(f"color:{self.theme['TEXT_SECONDARY']}; border:none; background:transparent;")
        
        # Right controls
        self.wifi_btn = self._icon_button("📶", 40)
        self.settings_btn = self._icon_button("⚙️", 40)
        
        self.wifi_btn.clicked.connect(self.wifi_callback)
        self.settings_btn.clicked.connect(self.settings_callback)
        
        layout.addWidget(logo)
        layout.addWidget(self.status_dot)
        layout.addWidget(self.header_status)
        layout.addStretch()
        layout.addWidget(self.wifi_btn)
        layout.addSpacing(10)
        layout.addWidget(self.settings_btn)
        
        return header
    
    def _create_floor_display(self):
        """Glass morphism floor display card"""
        card = QFrame()
        card.setFixedHeight(180)
        card.setStyleSheet(f"""
            QFrame {{
                background: {self.theme['CARD']};
                border-radius: 24px;
                border: 1px solid {self.theme['GLASS_BORDER']};
            }}
        """)
        
        # Add glass effect
        self._add_glass_effect(card)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        
        # "Current Floor" label
        label = QLabel("CURRENT FLOOR")
        label.setAlignment(Qt.AlignCenter)
        label.setFont(QFont("Arial", 11, QFont.Bold))
        label.setStyleSheet(f"""
            color:{self.theme['TEXT_SECONDARY']}; 
            border:none; 
            letter-spacing: 2px;
            background:transparent;
        """)
        
        # Floor number with glow
        self.floor_lbl = QLabel("1")
        self.floor_lbl.setAlignment(Qt.AlignCenter)
        self.floor_lbl.setFont(QFont("Arial", 76, QFont.Bold))
        self.floor_lbl.setStyleSheet(f"""
            color:{self.theme['TEXT_PRIMARY']}; 
            border:none;
            background:transparent;
        """)
        
        # Status text
        self.state_lbl = QLabel("Ready")
        self.state_lbl.setAlignment(Qt.AlignCenter)
        self.state_lbl.setFont(QFont("Arial", 14))
        self.state_lbl.setStyleSheet(f"""
            color:{self.theme['TEXT_SECONDARY']}; 
            border:none;
            background:transparent;
        """)
        
        layout.addStretch()
        layout.addWidget(label)
        layout.addWidget(self.floor_lbl)
        layout.addWidget(self.state_lbl)
        layout.addStretch()
        
        return card
    
    def _create_floor_grid(self):
        """Glass morphism floor buttons"""
        grid = QGridLayout()
        grid.setSpacing(20)
        grid.setContentsMargins(20, 20, 20, 20)
        
        self.floor_buttons = {}
        floors = [4, 3, 2, 1]
        
        for i, floor in enumerate(floors):
            btn = self._create_floor_button(str(floor))
            btn.clicked.connect(lambda f=floor: self.sm.request_floor(f))
            self.floor_buttons[floor] = btn
            grid.addWidget(btn, i // 2, i % 2)
        
        return grid
    
    def _create_floor_button(self, text):
        """Individual glass morphism floor button"""
        btn = QPushButton(text)
        btn.setFixedSize(180, 180)
        btn.setFont(QFont("Arial", 42, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {self.theme['BTN_BG']};
                color: {self.theme['BTN_TEXT']};
                border: 2px solid {self.theme['BTN_BORDER']};
                border-radius: 90px;
            }}
            
            QPushButton:hover {{
                background: {self.theme['GLASS']};
                border: 3px solid {self.theme['BTN_ACTIVE']};
                color: {self.theme['BTN_ACTIVE']};
            }}
            
            QPushButton:pressed {{
                background: {self.theme['BTN_ACTIVE']};
                color: #000000;
                border: 3px solid {self.theme['BTN_ACTIVE']};
            }}
            
            QPushButton:disabled {{
                background: rgba(20, 25, 40, 0.3);
                color: {self.theme['BTN_TEXT_DIM']};
                border: 2px solid rgba(255, 255, 255, 0.05);
            }}
        """)
        
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 80))
        btn.setGraphicsEffect(shadow)
        
        return btn
    
    def _set_floor_active(self, btn, active=True):
        """Highlight selected floor with glow"""
        if active:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {self.theme['BTN_ACTIVE']};
                    color: #000000;
                    border: 3px solid {self.theme['BTN_ACTIVE']};
                    border-radius: 90px;
                }}
            """)
            
            # Enhanced glow for active
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(40)
            shadow.setXOffset(0)
            shadow.setYOffset(0)
            shadow.setColor(QColor(201, 169, 97, 150))
            btn.setGraphicsEffect(shadow)
        else:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {self.theme['BTN_BG']};
                    color: {self.theme['BTN_TEXT']};
                    border: 2px solid {self.theme['BTN_BORDER']};
                    border-radius: 90px;
                }}
                
                QPushButton:hover {{
                    background: {self.theme['GLASS']};
                    border: 3px solid {self.theme['BTN_ACTIVE']};
                    color: {self.theme['BTN_ACTIVE']};
                }}
                
                QPushButton:disabled {{
                    background: rgba(20, 25, 40, 0.3);
                    color: {self.theme['BTN_TEXT_DIM']};
                    border: 2px solid rgba(255, 255, 255, 0.05);
                }}
            """)
            
            # Normal shadow
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(25)
            shadow.setXOffset(0)
            shadow.setYOffset(6)
            shadow.setColor(QColor(0, 0, 0, 80))
            btn.setGraphicsEffect(shadow)
    
    def _create_door_controls(self):
        """Glass morphism door controls"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(container)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 0, 20, 0)
        
        self.open_btn = self._create_control_button("◁◁  OPEN", "#10b981")
        self.close_btn = self._create_control_button("CLOSE  ▷▷", "#3b82f6")
        
        self.open_btn.clicked.connect(self.sm.request_door_open)
        self.close_btn.clicked.connect(self.sm.request_door_close)
        
        layout.addWidget(self.open_btn)
        layout.addWidget(self.close_btn)
        
        return container
    
    def _create_control_button(self, text, accent_color):
        """Glass control button"""
        btn = QPushButton(text)
        btn.setFixedHeight(75)
        btn.setFont(QFont("Arial", 18, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {self.theme['BTN_BG']};
                color: {self.theme['BTN_TEXT']};
                border: 2px solid {self.theme['BTN_BORDER']};
                border-radius: 12px;
                padding: 0 20px;
            }}
            
            QPushButton:hover {{
                background: {self.theme['GLASS']};
                border: 2px solid {accent_color};
                color: {accent_color};
            }}
            
            QPushButton:pressed {{
                background: {accent_color};
                color: white;
                border: 2px solid {accent_color};
            }}
            
            QPushButton:disabled {{
                background: rgba(20, 25, 40, 0.3);
                color: {self.theme['BTN_TEXT_DIM']};
                border: 2px solid rgba(255, 255, 255, 0.05);
            }}
        """)
        
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 70))
        btn.setGraphicsEffect(shadow)
        
        return btn
    
    def _create_emergency_button(self):
        """Glass emergency button with strong glow"""
        btn = QPushButton("⚠  EMERGENCY STOP")
        btn.setFixedHeight(85)
        btn.setFont(QFont("Arial", 22, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {self.theme['EMG_BG']};
                color: white;
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 14px;
                letter-spacing: 2px;
            }}
            
            QPushButton:pressed {{
                background: rgba(153, 27, 27, 0.9);
            }}
        """)
        
        # Red glow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(35)
        shadow.setXOffset(0)
        shadow.setYOffset(0)
        shadow.setColor(QColor(220, 38, 38, 120))
        btn.setGraphicsEffect(shadow)
        
        btn.clicked.connect(self.sm.request_emergency)
        return btn
    
    def _icon_button(self, icon, size):
        """Glass icon button"""
        btn = QPushButton(icon)
        btn.setFixedSize(size, size)
        btn.setFont(QFont("Arial", 16))
        btn.setCursor(Qt.PointingHandCursor)
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background: rgba(30, 35, 50, 0.3);
                color: {self.theme['TEXT_SECONDARY']};
                border: 1px solid {self.theme['GLASS_BORDER']};
                border-radius: {size // 2}px;
            }}
            
            QPushButton:hover {{
                color: {self.theme['BTN_ACTIVE']};
                border: 1px solid {self.theme['BTN_ACTIVE']};
                background: {self.theme['GLASS']};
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
        
        # Update floor display
        if self.sm.floor is not None:
            self.floor_lbl.setText(str(self.sm.floor))
        
        # Update status text
        status_map = {
            "DISCONNECTED": "Disconnected",
            "IDLE": "Ready",
            "MOVING_UP": "Going Up ↑",
            "MOVING_DOWN": "Going Down ↓",
            "DOOR_OPEN": "Door Open",
            "DOOR_OPENING": "Opening...",
            "DOOR_CLOSING": "Closing...",
            "EMERGENCY": "EMERGENCY!",
            "LEVELING": "Leveling..."
        }
        
        self.state_lbl.setText(status_map.get(state, state))
        self.header_status.setText(status_map.get(state, state).upper())
        
        # Update status indicator with glow
        if state == "EMERGENCY":
            self.status_dot.setStyleSheet("""
                color:#ef4444; 
                border:none;
                background:transparent;
            """)
        elif state == "DISCONNECTED":
            self.status_dot.setStyleSheet("""
                color:#6b7280; 
                border:none;
                background:transparent;
            """)
        elif state in ["MOVING_UP", "MOVING_DOWN"]:
            self.status_dot.setStyleSheet("""
                color:#f59e0b; 
                border:none;
                background:transparent;
            """)
        else:
            self.status_dot.setStyleSheet("""
                color:#10b981; 
                border:none;
                background:transparent;
            """)
        
        # Enable/disable buttons
        active = state in ["IDLE", "DOOR_OPEN"]
        
        for floor, btn in self.floor_buttons.items():
            btn.setEnabled(active)
            
            # Highlight target floor
            is_target = hasattr(self.sm, 'target_floor') and floor == self.sm.target_floor
            self._set_floor_active(btn, is_target and active)
        
        # Door controls
        self.open_btn.setEnabled(state == "IDLE")
        self.close_btn.setEnabled(state == "DOOR_OPEN")
    
    def refresh_theme(self):
        """Reload theme and rebuild UI"""
        self.theme = ThemeManager.get_theme(self.db.get_setting('theme'))
        
        # Clear and rebuild
        for i in reversed(range(self.layout().count())): 
            widget = self.layout().itemAt(i).widget()
            if widget:
                widget.setParent(None)
        
        self._ui()