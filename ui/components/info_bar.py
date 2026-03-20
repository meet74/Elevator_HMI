"""
Info bar component showing time and temperature
"""
from PySide6.QtWidgets import QFrame, QLabel, QHBoxLayout
from PySide6.QtCore import Qt, QTimer, QTime
from PySide6.QtGui import QFont
from datetime import datetime
from typing import Dict, Any


class InfoBar(QFrame):
    """Time and temperature bar"""

    def __init__(self, theme: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.theme = theme
        self.time_label: QLabel = None
        self._setup_ui()
        self._setup_timer()

    def _setup_ui(self) -> None:
        """Create info bar UI - Professional elevator display panel"""
        self.setFixedHeight(70)

        bg = self.theme.get('GLASS_BG', 'rgba(35, 40, 48, 0.85)')
        border = self.theme.get('GLASS_BORDER', 'rgba(100, 120, 140, 0.60)')

        self.setStyleSheet(f"""
            QFrame {{
                background: {bg};
                border: 2px solid {border};
                border-radius: 14px;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(30, 12, 30, 12)
        layout.setSpacing(20)

        text_primary = self.theme.get('TEXT_PRIMARY', 'rgba(255, 255, 255, 0.95)')
        text_secondary = self.theme.get('TEXT_SECONDARY', 'rgba(180, 200, 220, 0.75)')

        # Time display - clean professional style
        self.time_label = QLabel()
        self.time_label.setFont(QFont("SF Pro Display", 28, QFont.Bold))
        self.time_label.setStyleSheet(f"""
            color: {text_primary};
            background: transparent;
            border: none;
            letter-spacing: 1px;
        """)

        # Separator
        separator = QLabel("|")
        separator.setFont(QFont("SF Pro Text", 24, QFont.Light))
        separator.setStyleSheet(f"""
            color: {text_secondary};
            background: transparent;
            border: none;
        """)

        # Temperature display - professional style without emoji
        self.temp_label = QLabel("TEMP: 72°F")
        self.temp_label.setFont(QFont("SF Pro Text", 16, QFont.Medium))
        self.temp_label.setStyleSheet(f"""
            color: {text_secondary};
            background: transparent;
            border: none;
            letter-spacing: 1px;
        """)

        layout.addWidget(self.time_label)
        layout.addWidget(separator)
        layout.addWidget(self.temp_label)
        layout.addStretch()

    def _setup_timer(self) -> None:
        """Setup timer to update time display"""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_time)
        self.timer.start(1000)
        self._update_time()

    def _update_time(self) -> None:
        """Update time display - Clean professional format"""
        current_time = QTime.currentTime()
        time_str = current_time.toString("h:mm")
        am_pm = current_time.toString("AP")
        day_str = datetime.now().strftime("%a").upper()
        self.time_label.setText(f"{time_str} {am_pm}  •  {day_str}")

    def update_theme(self, theme: Dict[str, Any]) -> None:
        """Update styles in-place (no layout rebuild)"""
        self.theme = theme
        bg = theme.get('GLASS_BG', 'rgba(35, 40, 48, 0.85)')
        border = theme.get('GLASS_BORDER', 'rgba(100, 120, 140, 0.60)')
        self.setStyleSheet(f"""
            QFrame {{
                background: {bg};
                border: 2px solid {border};
                border-radius: 14px;
            }}
        """)
        text_primary = theme.get('TEXT_PRIMARY', 'rgba(255, 255, 255, 0.95)')
        text_secondary = theme.get('TEXT_SECONDARY', 'rgba(180, 200, 220, 0.75)')
        self.time_label.setStyleSheet(
            f"color: {text_primary}; background: transparent; border: none; letter-spacing: 1px;"
        )
        self.temp_label.setStyleSheet(
            f"color: {text_secondary}; background: transparent; border: none; letter-spacing: 1px;"
        )
