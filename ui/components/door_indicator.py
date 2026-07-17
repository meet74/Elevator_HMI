"""
Door status indicator component - Text-only display
"""
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from typing import Dict, Any, Optional
from ui.i18n import t


class DoorIndicator(QWidget):
    """Text-based status indicator showing elevator state"""

    def __init__(self, theme: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.theme = theme
        self.status_label: QLabel = None
        self._arrows_visible: bool = True
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Create door indicator UI"""
        self.setStyleSheet("background: transparent;")
        self.setFixedHeight(50)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 5)
        layout.setSpacing(0)

        # Status label - clean text display
        self.status_label = QLabel("● IDLE")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFont(QFont("SF Pro Text", 13, QFont.Bold))
        text_secondary = self.theme.get('TEXT_SECONDARY', 'rgba(180, 200, 220, 0.75)')
        self.status_label.setStyleSheet(f"""
            QLabel {{
                color: {text_secondary};
                background: transparent;
                letter-spacing: 2px;
                padding: 10px;
            }}
        """)

        layout.addWidget(self.status_label)

    def set_arrows_visible(self, visible: bool) -> None:
        """Toggle direction arrow characters in status display."""
        self._arrows_visible = visible

    def update_status(self, state: str, detail: Optional[str] = None) -> None:
        """Update door status display.

        detail: optional fault diagnosis code (e.g. 'FRONT_GATE_OPEN'),
        appended to the OUT OF SERVICE text while state is FAULT.
        """
        up_key   = 'moving_up_arrow'   if self._arrows_visible else 'moving_up'
        down_key = 'moving_down_arrow' if self._arrows_visible else 'moving_down'
        status_map = {
            "IDLE":         t('idle'),
            "DOOR_OPENING": t('doors_opening'),
            "DOOR_OPEN":    t('doors_open'),
            "DOOR_CLOSING": t('doors_closing'),
            "MOVING_UP":    t(up_key),
            "MOVING_DOWN":  t(down_key),
            "LEVELING":     t('leveling'),
            "EMERGENCY":    t('emergency'),
            "FAULT":        t('fault'),
            "DISCONNECTED": t('disconnected'),
        }

        display_text = status_map.get(state, f"● {state}")
        if state == "FAULT" and detail:
            # detail codes map to i18n keys by lowercasing
            # ('FRONT_GATE_OPEN' -> 'front_gate_open'); unknown codes fall
            # back to the raw code via t()'s key-echo behavior.
            display_text = f"{display_text} — {t(detail.lower())}"
        self.status_label.setText(display_text)

        # Change color based on state
        if state in ("EMERGENCY", "FAULT", "DISCONNECTED"):
            color = "rgba(255, 80, 80, 0.95)"
            weight = "ExtraBold"
        elif "MOVING" in state or "LEVELING" in state:
            color = self.theme.get('ACCENT_BRIGHT', '#ffdd66')
            weight = "Bold"
        elif "OPEN" in state:
            color = "rgba(100, 255, 120, 0.90)"
            weight = "Bold"
        elif "OPENING" in state or "CLOSING" in state:
            color = self.theme.get('ACCENT', '#ffc832')
            weight = "Bold"
        else:
            color = self.theme.get('TEXT_SECONDARY', 'rgba(180, 200, 220, 0.75)')
            weight = "Bold"

        self.status_label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                background: transparent;
                letter-spacing: 2px;
                padding: 10px;
                font-weight: {weight};
            }}
        """)

    def update_theme(self, theme: Dict[str, Any]) -> None:
        """Update label color in-place (no layout rebuild)"""
        self.theme = theme
        text_secondary = theme.get('TEXT_SECONDARY', 'rgba(180, 200, 220, 0.75)')
        self.status_label.setStyleSheet(f"""
            QLabel {{
                color: {text_secondary};
                background: transparent;
                letter-spacing: 2px;
                padding: 10px;
            }}
        """)
