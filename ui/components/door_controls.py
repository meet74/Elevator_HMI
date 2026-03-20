"""
Door control buttons component for elevator
"""
from PySide6.QtWidgets import QWidget, QPushButton, QHBoxLayout, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from typing import Dict, Any, Callable
from ui.i18n import t


class DoorControls(QWidget):
    """Elevator door control buttons (Open/Close)"""

    def __init__(
        self,
        open_callback: Callable[[], None],
        close_callback: Callable[[], None],
        theme: Dict[str, Any],
        parent=None
    ):
        super().__init__(parent)
        self.open_callback = open_callback
        self.close_callback = close_callback
        self.theme = theme
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Create door control UI"""
        self.setStyleSheet("background: transparent;")
        self.setFixedHeight(80)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 10)
        layout.setSpacing(15)

        # Open door button
        self.open_btn = self._create_door_button("◀  ▶", t('btn_open'))
        self.open_btn.clicked.connect(self.open_callback)

        # Close door button
        self.close_btn = self._create_door_button("▶  ◀", t('btn_close'))
        self.close_btn.clicked.connect(self.close_callback)

        layout.addWidget(self.open_btn)
        layout.addWidget(self.close_btn)

    def _create_door_button(self, icon: str, label: str) -> QPushButton:
        """Create styled door control button"""
        btn = QPushButton(f"{icon}\n{label}")
        btn.setFixedHeight(70)
        btn.setFont(QFont("SF Pro Display", 12, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)

        btn.setStyleSheet(self._door_btn_style())

        # Add subtle shadow for depth
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 120))
        btn.setGraphicsEffect(shadow)

        return btn

    def refresh_language(self) -> None:
        """Update button labels to current language."""
        self.open_btn.setText(f"◀  ▶\n{t('btn_open')}")
        self.close_btn.setText(f"▶  ◀\n{t('btn_close')}")

    def update_theme(self, theme: Dict[str, Any]) -> None:
        """Update button styles in-place (no layout rebuild)"""
        self.theme = theme
        style = self._door_btn_style()
        self.open_btn.setStyleSheet(style)
        self.close_btn.setStyleSheet(style)

    def _door_btn_style(self) -> str:
        bg = self.theme.get('BUTTON_METAL', 'rgba(70, 80, 90, 0.95)')
        border = self.theme.get('BUTTON_RING', 'rgba(140, 160, 180, 0.70)')
        hover_bg = self.theme.get('GLASS_HOVER', 'rgba(80, 100, 120, 0.50)')
        text = self.theme.get('TEXT_PRIMARY', 'rgba(255, 255, 255, 0.95)')
        return f"""
            QPushButton {{
                background: {bg};
                border: 3px solid {border};
                border-radius: 10px;
                color: {text};
                padding: 8px;
                letter-spacing: 1px;
            }}
            QPushButton:hover {{
                background: {hover_bg};
                border: 3px solid rgba(200, 220, 240, 0.80);
            }}
            QPushButton:pressed {{ background: rgba(100, 120, 140, 0.70); }}
        """
