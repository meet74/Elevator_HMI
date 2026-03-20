"""
Large floor display component showing current floor
"""
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from typing import Dict, Any
from ui.i18n import t


class FloorDisplay(QWidget):
    """Large current floor display with glow effect"""

    def __init__(self, theme: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.theme = theme
        self.current_floor_label: QLabel = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Create floor display UI"""
        self.setFixedHeight(120)
        self.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 5)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(3)

        # Current floor number
        self.current_floor_label = QLabel("1")
        self.current_floor_label.setAlignment(Qt.AlignCenter)
        self.current_floor_label.setFont(QFont("SF Pro Display", 72, QFont.Bold))

        # Use theme accent color - Amber for elevator display
        accent_color = self.theme.get('ACCENT_BRIGHT', '#ffdd66')
        self.current_floor_label.setStyleSheet(f"""
            QLabel {{
                color: {accent_color};
                background: transparent;
            }}
        """)

        # Glow effect using amber elevator display color
        floor_glow = QGraphicsDropShadowEffect()
        floor_glow.setBlurRadius(40)
        floor_glow.setXOffset(0)
        floor_glow.setYOffset(0)

        # Amber glow for elevator display
        glow_color = QColor(255, 200, 50, 180)
        floor_glow.setColor(glow_color)
        self.current_floor_label.setGraphicsEffect(floor_glow)

        layout.addWidget(self.current_floor_label)

        # Floor label
        self.floor_text_label = QLabel(t('current_floor'))
        self.floor_text_label.setAlignment(Qt.AlignCenter)
        self.floor_text_label.setFont(QFont("SF Pro Text", 10))

        text_secondary = self.theme.get('TEXT_SECONDARY', 'rgba(200, 180, 210, 0.7)')
        self.floor_text_label.setStyleSheet(f"""
            color: {text_secondary};
            background: transparent;
            border: none;
            letter-spacing: 3px;
        """)
        layout.addWidget(self.floor_text_label)

    def update_floor(self, floor: int) -> None:
        """Update displayed floor number"""
        self.current_floor_label.setText(str(floor))

    def refresh_language(self) -> None:
        """Update labels to current language."""
        self.floor_text_label.setText(t('current_floor'))

    def update_theme(self, theme: Dict[str, Any]) -> None:
        """Update label colors in-place (no layout rebuild)"""
        self.theme = theme
        accent = theme.get('ACCENT_BRIGHT', '#ffdd66')
        self.current_floor_label.setStyleSheet(
            f"QLabel {{ color: {accent}; background: transparent; }}"
        )
        text_secondary = theme.get('TEXT_SECONDARY', 'rgba(200, 180, 210, 0.7)')
        self.floor_text_label.setStyleSheet(
            f"color: {text_secondary}; background: transparent; border: none; letter-spacing: 3px;"
        )
