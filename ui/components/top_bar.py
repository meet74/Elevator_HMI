"""
Top bar component with WiFi and Settings buttons
"""
from PySide6.QtWidgets import QWidget, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from typing import Callable, Dict, Any


class TopBar(QWidget):
    """Top bar with WiFi and Settings icons"""

    def __init__(
        self,
        wifi_callback: Callable[[], None],
        settings_callback: Callable[[], None],
        theme: Dict[str, Any],
        parent=None
    ):
        super().__init__(parent)
        self.wifi_callback = wifi_callback
        self.settings_callback = settings_callback
        self.theme = theme
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Create top bar UI"""
        self.setStyleSheet("background: transparent;")
        self.setFixedHeight(35)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # WiFi button
        self.wifi_btn = self._create_icon_button("📶")
        self.wifi_btn.clicked.connect(self.wifi_callback)

        layout.addWidget(self.wifi_btn)
        layout.addStretch()

        # Settings button
        self.settings_btn = self._create_icon_button("⚙")
        self.settings_btn.clicked.connect(self.settings_callback)

        layout.addWidget(self.settings_btn)

    def _create_icon_button(self, icon: str) -> QPushButton:
        """Create icon button with consistent styling"""
        btn = QPushButton(icon)
        btn.setFixedSize(35, 35)
        btn.setFont(QFont("Arial", 16))
        btn.setCursor(Qt.PointingHandCursor)

        btn.setStyleSheet(self._btn_style())

        return btn

    def update_theme(self, theme: Dict[str, Any]) -> None:
        """Update button styles in-place (no layout rebuild)"""
        self.theme = theme
        style = self._btn_style()
        self.wifi_btn.setStyleSheet(style)
        self.settings_btn.setStyleSheet(style)

    def _btn_style(self) -> str:
        bg = self.theme.get('GLASS_BG', 'rgba(100, 80, 110, 0.3)')
        border = self.theme.get('GLASS_BORDER', 'rgba(150, 100, 160, 0.5)')
        hover_bg = self.theme.get('GLASS_ACTIVE', 'rgba(150, 100, 160, 0.5)')
        return f"""
            QPushButton {{
                background: {bg};
                border: 1px solid {border};
                border-radius: 8px;
                color: rgba(255, 255, 255, 0.8);
            }}
            QPushButton:hover {{ background: {hover_bg}; }}
        """
