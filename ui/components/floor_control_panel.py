"""
Floor control panel with button grid
"""
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from typing import Dict, Any, Callable


class FloorControlPanel(QFrame):
    """Main floor selection panel - 2x2 grid layout"""

    def __init__(
        self,
        floor_request_callback: Callable[[int], None],
        theme: Dict[str, Any],
        parent=None
    ):
        super().__init__(parent)
        self.floor_request_callback = floor_request_callback
        self.theme = theme
        self.floor_buttons: Dict[int, QFrame] = {}
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Create floor panel UI"""
        bg = self.theme.get('GLASS_BG', 'rgba(0, 0, 0, 0.25)')
        border = self.theme.get('GLASS_BORDER', 'rgba(150, 100, 160, 0.5)')

        self.setStyleSheet(f"""
            QFrame {{
                background: {bg};
                border: 2px solid {border};
                border-radius: 18px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 50, 25, 50)
        layout.setSpacing(25)

        # Create all floor buttons
        floor_4 = self._create_floor_button(4)
        floor_3 = self._create_floor_button(3)
        floor_2 = self._create_floor_button(2)
        floor_1 = self._create_floor_button(1)

        # Top row: Floor 3 | Floor 4
        top_row = QHBoxLayout()
        top_row.setSpacing(12)
        top_row.addWidget(floor_3)
        top_row.addWidget(floor_4)

        # Bottom row: Floor 1 | Floor 2
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(12)
        bottom_row.addWidget(floor_1)
        bottom_row.addWidget(floor_2)

        layout.addLayout(top_row)
        layout.addLayout(bottom_row)

        # Store in dictionary
        self.floor_buttons[1] = floor_1
        self.floor_buttons[2] = floor_2
        self.floor_buttons[3] = floor_3
        self.floor_buttons[4] = floor_4

    def _create_floor_button(self, floor: int, label: str = "") -> QFrame:
        """Create individual floor button - Realistic elevator style"""
        container = QFrame()
        container.setFixedHeight(85)
        container.setCursor(Qt.PointingHandCursor)

        # Realistic brushed steel button - flat metallic finish
        container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(95, 105, 115, 1.0),
                    stop:0.5 rgba(75, 85, 95, 1.0),
                    stop:1 rgba(95, 105, 115, 1.0));
                border: 2px solid rgba(120, 130, 140, 0.90);
                border-radius: 42px;
            }
            QFrame:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(105, 115, 125, 1.0),
                    stop:0.5 rgba(85, 95, 105, 1.0),
                    stop:1 rgba(105, 115, 125, 1.0));
                border: 2px solid rgba(140, 150, 160, 0.95);
            }
        """)

        # Realistic button depth shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 160))
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignCenter)

        # Floor number - crisp white text on metallic button
        floor_num = QLabel(str(floor))
        floor_num.setFont(QFont("SF Pro Display", 38, QFont.Bold))
        floor_num.setStyleSheet("""
            color: rgba(255, 255, 255, 0.98);
            background: transparent;
            border: none;
        """)
        floor_num.setAlignment(Qt.AlignCenter)

        layout.addWidget(floor_num)

        # Optional label
        if label:
            label_widget = QLabel(label)
            label_widget.setFont(QFont("SF Pro Text", 9, QFont.Medium))
            label_widget.setStyleSheet("""
                color: rgba(220, 220, 220, 0.85);
                background: transparent;
                border: none;
                letter-spacing: 1px;
            """)
            label_widget.setAlignment(Qt.AlignCenter)
            layout.addWidget(label_widget)

        # Click handler - only left-click registers a call; right/middle
        # clicks (e.g. context-menu taps) must not trigger a floor request.
        container.mousePressEvent = lambda event, f=floor: self._handle_click(event, f)

        return container

    def _handle_click(self, event, floor: int) -> None:
        """Forward a left-click on a floor button to the request callback."""
        if event is not None and event.button() != Qt.LeftButton:
            return
        self.floor_request_callback(floor)

    def get_button(self, floor: int) -> QFrame:
        """Get button widget for specific floor"""
        return self.floor_buttons.get(floor)

    def update_theme(self, theme: Dict[str, Any]) -> None:
        """Update panel background in-place (button styles managed by _refresh)"""
        self.theme = theme
        bg = theme.get('GLASS_BG', 'rgba(0, 0, 0, 0.25)')
        border = theme.get('GLASS_BORDER', 'rgba(150, 100, 160, 0.5)')
        self.setStyleSheet(f"""
            QFrame {{
                background: {bg};
                border: 2px solid {border};
                border-radius: 18px;
            }}
        """)
