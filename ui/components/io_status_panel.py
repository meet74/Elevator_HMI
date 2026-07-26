"""
IO Status Panel - Displays IO signals as green/red indicators

Shows all RD-type IO signals with color-coded status lights.
Grouped by function: Safety, Position, Direction, Power, Control.
Prominent READY/NOT READY status based on safety circuit bits.
"""
from PySide6.QtWidgets import (
    QFrame, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from typing import Dict, Any, Optional
from hardware.io_map import (
    IOBit, IO_INFO, IO_GROUPS, SAFETY_BITS, IOType, WriteSignal, WRITE_SIGNAL_NAMES,
)


class IOStatusPanel(QFrame):
    """Elevator IO status display panel with green/red indicators"""

    def __init__(self, theme: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.theme = theme
        self.indicators: Dict[IOBit, QLabel] = {}
        self.wr_indicators: Dict[WriteSignal, QLabel] = {}
        self.ready_label: Optional[QLabel] = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the IO status panel UI"""
        glass_bg = self.theme.get('GLASS_BG', 'rgba(35, 40, 48, 0.85)')
        glass_border = self.theme.get('GLASS_BORDER', 'rgba(100, 120, 140, 0.60)')

        self.setStyleSheet(f"""
            QFrame#io_panel {{
                background: {glass_bg};
                border: 2px solid {glass_border};
                border-radius: 14px;
            }}
        """)
        self.setObjectName("io_panel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 12, 15, 12)
        main_layout.setSpacing(8)

        text_primary = self.theme.get('TEXT_PRIMARY', 'rgba(255, 255, 255, 0.95)')
        text_secondary = self.theme.get('TEXT_SECONDARY', 'rgba(180, 200, 220, 0.75)')

        # Title
        title = QLabel("IO STATUS")
        title.setFont(QFont("SF Pro Display", 14, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            color: {text_primary};
            background: transparent;
            border: none;
            letter-spacing: 2px;
            padding: 2px;
        """)
        main_layout.addWidget(title)

        # READY / NOT READY status
        self.ready_label = QLabel("NOT READY")
        self.ready_label.setFont(QFont("SF Pro Display", 16, QFont.Bold))
        self.ready_label.setAlignment(Qt.AlignCenter)
        self.ready_label.setFixedHeight(36)
        self.ready_label.setStyleSheet("""
            color: rgba(255, 80, 80, 0.95);
            background: rgba(255, 50, 50, 0.12);
            border: 1px solid rgba(255, 80, 80, 0.40);
            border-radius: 6px;
            letter-spacing: 3px;
        """)
        main_layout.addWidget(self.ready_label)

        # IO groups
        display_groups = ['Safety', 'Position', 'Direction', 'Power', 'Control']
        for group_name in display_groups:
            if group_name not in IO_GROUPS:
                continue

            bits = IO_GROUPS[group_name]

            # Group header
            header = QLabel(group_name.upper())
            header.setFont(QFont("SF Pro Text", 9, QFont.Medium))
            header.setStyleSheet(f"""
                color: {text_secondary};
                background: transparent;
                border: none;
                letter-spacing: 1px;
                padding-top: 4px;
            """)
            main_layout.addWidget(header)

            # IO indicators in a flow layout
            row_widget = QWidget()
            row_widget.setStyleSheet("background: transparent; border: none;")
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(6)

            for bit in bits:
                info = IO_INFO.get(bit)
                if not info:
                    continue

                name = info[0]
                io_type = info[1]

                # Skip WR-only bits (they are outputs, not status indicators)
                if io_type == IOType.WR:
                    continue

                indicator = self._create_indicator(name, text_secondary)
                self.indicators[bit] = indicator
                row_layout.addWidget(indicator)

            row_layout.addStretch()
            main_layout.addWidget(row_widget)

        # Car Calls group (WR bits - show what HMI is requesting)
        car_call_bits = IO_GROUPS.get('Car Calls', [])
        if car_call_bits:
            header = QLabel("CAR CALLS")
            header.setFont(QFont("SF Pro Text", 9, QFont.Medium))
            header.setStyleSheet(f"""
                color: {text_secondary};
                background: transparent;
                border: none;
                letter-spacing: 1px;
                padding-top: 4px;
            """)
            main_layout.addWidget(header)

            row_widget = QWidget()
            row_widget.setStyleSheet("background: transparent; border: none;")
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(6)

            for bit in car_call_bits:
                info = IO_INFO.get(bit)
                if not info:
                    continue
                name = info[0]
                indicator = self._create_indicator(name, text_secondary)
                self.indicators[bit] = indicator
                row_layout.addWidget(indicator)

            row_layout.addStretch()
            main_layout.addWidget(row_widget)

        # HMI OUTPUTS group (write side - what the HMI is currently
        # commanding under the active write-bit layout; dash for signals
        # the active layout has no bit for. Fix-spec W6, the write-side
        # mirror of the RD groups above).
        header = QLabel("HMI OUTPUTS")
        header.setFont(QFont("SF Pro Text", 9, QFont.Medium))
        header.setStyleSheet(f"""
            color: {text_secondary};
            background: transparent;
            border: none;
            letter-spacing: 1px;
            padding-top: 4px;
        """)
        main_layout.addWidget(header)

        row_widget = QWidget()
        row_widget.setStyleSheet("background: transparent; border: none;")
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(6)

        for signal in WriteSignal:
            name = WRITE_SIGNAL_NAMES[signal]
            indicator = self._create_indicator(name, text_secondary)
            self.wr_indicators[signal] = indicator
            row_layout.addWidget(indicator)

        row_layout.addStretch()
        main_layout.addWidget(row_widget)

        main_layout.addStretch()

    def _create_indicator(self, name: str, text_color: str) -> QLabel:
        """Create a single IO indicator label with dot + name"""
        indicator = QLabel(f"  {name}")
        indicator.setFont(QFont("SF Mono", 10))
        indicator.setFixedHeight(22)
        indicator.setStyleSheet(f"""
            color: {text_color};
            background: transparent;
            border: none;
            padding: 0px 4px;
        """)
        return indicator

    def update_io_status(self, io_data: int) -> None:
        """
        Update all indicators based on the current IO data.
        RD signals: 1 = Green, 0 = Red
        """
        # Update READY status
        all_safety_ok = all(io_data & (1 << bit) for bit in SAFETY_BITS)
        if all_safety_ok:
            self.ready_label.setText("READY")
            self.ready_label.setStyleSheet("""
                color: rgba(80, 255, 120, 0.95);
                background: rgba(50, 255, 80, 0.12);
                border: 1px solid rgba(80, 255, 120, 0.40);
                border-radius: 6px;
                letter-spacing: 3px;
            """)
        else:
            self.ready_label.setText("NOT READY")
            self.ready_label.setStyleSheet("""
                color: rgba(255, 80, 80, 0.95);
                background: rgba(255, 50, 50, 0.12);
                border: 1px solid rgba(255, 80, 80, 0.40);
                border-radius: 6px;
                letter-spacing: 3px;
            """)

        # Update individual indicators
        for bit, label in self.indicators.items():
            info = IO_INFO.get(bit)
            if not info:
                continue

            name = info[0]
            is_on = bool(io_data & (1 << bit))

            if is_on:
                # Green - active
                label.setText(f"\u25cf {name}")
                label.setStyleSheet("""
                    color: rgba(80, 255, 120, 0.95);
                    background: transparent;
                    border: none;
                    padding: 0px 4px;
                """)
            else:
                # Red - inactive
                label.setText(f"\u25cf {name}")
                label.setStyleSheet("""
                    color: rgba(255, 80, 80, 0.75);
                    background: transparent;
                    border: none;
                    padding: 0px 4px;
                """)

    def update_wr_status(self, wr_status: Dict[WriteSignal, Optional[bool]]) -> None:
        """
        Update the HMI OUTPUTS indicators from get_all_wr_status().
        True = Green (commanded on), False = Red (commanded off),
        None = dash (no bit for this signal in the active layout).
        """
        for signal, label in self.wr_indicators.items():
            name = WRITE_SIGNAL_NAMES[signal]
            state = wr_status.get(signal)

            if state is None:
                label.setText(f"— {name}")
                label.setStyleSheet("""
                    color: rgba(150, 150, 150, 0.55);
                    background: transparent;
                    border: none;
                    padding: 0px 4px;
                """)
            elif state:
                label.setText(f"● {name}")
                label.setStyleSheet("""
                    color: rgba(80, 255, 120, 0.95);
                    background: transparent;
                    border: none;
                    padding: 0px 4px;
                """)
            else:
                label.setText(f"● {name}")
                label.setStyleSheet("""
                    color: rgba(255, 80, 80, 0.75);
                    background: transparent;
                    border: none;
                    padding: 0px 4px;
                """)

    def update_theme(self, theme: Dict[str, Any]) -> None:
        """Update component theme"""
        self.theme = theme
        # Clear and rebuild
        layout = self.layout()
        if layout:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.setParent(None)
        self.indicators.clear()
        self.wr_indicators.clear()
        self._setup_ui()
