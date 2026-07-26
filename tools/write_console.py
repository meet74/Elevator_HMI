"""
WRITE CONSOLE - development / hardware-verification tool. NOT for production.

Mirror of tools/read_console.py, opposite direction: the HMI transmits,
Cangaroo receives. Purpose: the hardware team clicks one logical write
signal at a time and reads which byte lights in Cangaroo's trace - that
answers fix-spec Q3 in minutes, for both candidate bit layouts.

  ELEVATOR_WRITE_BIT_LAYOUT=mirror|compact  which layout to bench
  ELEVATOR_CAN_BYTE_ORDER=big|little        which byte order to bench

STRICTLY BENCH-ONLY: this tool TRANSMITS REAL COMMANDS onto the write
register. It refuses to start unless ELEVATOR_WRITE_CONSOLE_ARMED=1 is
set, and it never gains a --sim convenience path that auto-transmits -
every frame on the wire requires an explicit click in the UI.

Usage:
  ELEVATOR_WRITE_CONSOLE_ARMED=1 python3 tools/write_console.py
"""
import os
import struct
import sys
import time
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QGridLayout, QVBoxLayout, QHBoxLayout,
    QFrame, QPlainTextEdit, QPushButton,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

from config import Config
from hardware.io_map import WriteSignal, WRITE_SIGNAL_NAMES, format_write_table
from hardware.io_manager import IOManager

MONO = QFont("DejaVu Sans Mono", 10)
MONO_BIG = QFont("DejaVu Sans Mono", 13, QFont.Bold)

GREEN = "#3fb950"
RED = "#f85149"
DIM = "#7d8590"
AMBER = "#d29922"
BG = "#0d1117"
CARD = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"

_REGISTER_MASK = 0xFFFFFFFFFF

ARM_ENV = 'ELEVATOR_WRITE_CONSOLE_ARMED'
ARM_MESSAGE = (
    "write_console refused to start: set ELEVATOR_WRITE_CONSOLE_ARMED=1 "
    "to confirm this is a bench setup, not a live elevator. This tool "
    "TRANSMITS REAL COMMANDS onto the write register."
)


class TxLogProvider:
    """Wraps any provider and records every write() as (timestamp, raw
    value, packed bytes) for the on-screen TX log. The actual frame on
    the wire is sent by the wrapped provider unchanged (CANProvider, same
    as the running app) - the packing shown here is only a readout of
    what already went out, computed with the same byte order, not a
    second independent encoding path."""

    def __init__(self, inner):
        self._inner = inner
        self.log = deque(maxlen=500)
        self._byte_fmt = '<Q' if Config.CAN_BYTE_ORDER == 'little' else '>Q'

    def read(self):
        return self._inner.read()

    def write(self, data):
        self._inner.write(data)
        packed = struct.pack(self._byte_fmt, data & _REGISTER_MASK)
        self.log.append((time.time(), data, packed))

    def last_rx_age(self):
        fn = getattr(self._inner, 'last_rx_age', None)
        return fn() if fn else 0.0

    def tx_healthy(self):
        fn = getattr(self._inner, 'tx_healthy', None)
        return fn() if fn else True

    def stop(self):
        fn = getattr(self._inner, 'stop', None)
        if fn:
            fn()


class WriteConsole(QWidget):
    def __init__(self, io: IOManager, source: str):
        if os.environ.get(ARM_ENV) != '1':
            raise RuntimeError(ARM_MESSAGE)
        super().__init__()
        self.io = io
        self.source = source
        self._signal_buttons = {}
        self._logged = 0
        self._build()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh)
        self.timer.start(150)

    # ---------------- UI construction ----------------

    def _card(self):
        f = QFrame()
        f.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};"
                        f"border-radius:8px;}} QLabel{{border:none;}}")
        return f

    def _build(self):
        self.setWindowTitle("Elevator HMI - WRITE CONSOLE (bench only)")
        self.setStyleSheet(f"background:{BG}; color:{TEXT};")
        self.resize(1080, 720)

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        # --- red banner ---
        banner = QLabel(
            "⚠  WRITE CONSOLE — TRANSMITS REAL COMMANDS.  "
            "Bench use only.  Never run connected to a live elevator.")
        banner.setFont(MONO_BIG)
        banner.setAlignment(Qt.AlignCenter)
        banner.setFixedHeight(40)
        banner.setStyleSheet(
            f"background:{RED}; color:#ffffff; border-radius:6px; letter-spacing:1px;")
        root.addWidget(banner)

        # --- header ---
        head = self._card()
        hl = QHBoxLayout(head)
        hl.setContentsMargins(14, 8, 14, 8)
        title = QLabel(
            f"layout={Config.WRITE_BIT_LAYOUT}  byte_order={Config.CAN_BYTE_ORDER}  "
            f"tx_id=0x{Config.CAN_TX_ID:03X}  source={self.source}")
        title.setFont(MONO)
        title.setStyleSheet(f"color:{AMBER};")
        hl.addWidget(title)
        hl.addStretch()
        root.addWidget(head)

        mid = QHBoxLayout()
        mid.setSpacing(10)
        root.addLayout(mid, stretch=3)

        # --- signal buttons + live write table ---
        left_card = self._card()
        lv = QVBoxLayout(left_card)
        lv.setContentsMargins(14, 10, 14, 10)
        lt = QLabel("WRITE SIGNALS  (click to toggle - each click is one CAN frame)")
        lt.setFont(MONO)
        lt.setStyleSheet(f"color:{DIM};")
        lv.addWidget(lt)

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)
        for i, signal in enumerate(WriteSignal):
            name = WRITE_SIGNAL_NAMES[signal]
            bit = Config.WRITE_LAYOUT.get(signal)
            has_bit = bit is not None
            btn = QPushButton(name if has_bit else f"{name}  (no bit in layout)")
            btn.setFont(MONO)
            btn.setEnabled(has_bit)
            btn.setFixedHeight(36)
            if has_bit:
                btn.clicked.connect(lambda _checked=False, s=signal: self._toggle(s))
            self._signal_buttons[signal] = btn
            grid.addWidget(btn, i // 2, i % 2)
        lv.addLayout(grid)

        self.release_btn = QPushButton("RELEASE ALL")
        self.release_btn.setFont(MONO_BIG)
        self.release_btn.setFixedHeight(44)
        self.release_btn.setStyleSheet(f"background:{RED}; color:#ffffff; border-radius:6px;")
        self.release_btn.clicked.connect(self._release_all)
        lv.addWidget(self.release_btn)

        lv.addSpacing(6)
        wt = QLabel("WRITE REGISTER  (format_write_table - the active layout, live)")
        wt.setFont(MONO)
        wt.setStyleSheet(f"color:{DIM};")
        lv.addWidget(wt)
        self.write_table_label = QLabel("")
        self.write_table_label.setFont(MONO)
        lv.addWidget(self.write_table_label)
        lv.addStretch()
        mid.addWidget(left_card, stretch=1)

        # --- TX log ---
        log_card = self._card()
        rv = QVBoxLayout(log_card)
        rv.setContentsMargins(14, 10, 14, 10)
        rt = QLabel("TX LOG  (raw hex bytes exactly as packed - compare 1:1 against Cangaroo)")
        rt.setFont(MONO)
        rt.setStyleSheet(f"color:{DIM};")
        rv.addWidget(rt)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setFont(MONO)
        self.log_view.setStyleSheet(
            f"QPlainTextEdit{{background:{BG};color:{TEXT};"
            f"border:1px solid {BORDER};border-radius:6px;}}")
        rv.addWidget(self.log_view)
        mid.addWidget(log_card, stretch=1)

    # ---------------- actions ----------------

    def _toggle(self, signal: WriteSignal) -> None:
        """Flip one signal's bit directly via the raw-bit tooling API
        (IOManager.set_bit) - the bench console cares only about which
        physical bit lights up, not the app's higher-level business rules
        (e.g. DO/DC mutual exclusion)."""
        bit = Config.WRITE_LAYOUT.get(signal)
        if bit is None:
            return
        current = bool(self.io.write_data & (1 << bit))
        self.io.set_bit(bit, not current)

    def _release_all(self) -> None:
        self.io.release_outputs()

    # ---------------- refresh ----------------

    def _refresh(self) -> None:
        self.write_table_label.setText(
            format_write_table(self.io.write_data, Config.WRITE_LAYOUT))

        for signal, btn in self._signal_buttons.items():
            bit = Config.WRITE_LAYOUT.get(signal)
            if bit is None:
                continue
            on = bool(self.io.write_data & (1 << bit))
            btn.setStyleSheet(
                f"background:{GREEN}; color:#062b0d; font-weight:bold;"
                if on else f"background:{BORDER}; color:{TEXT};")

        provider = getattr(self.io, 'provider', None)
        tx_log = getattr(provider, 'log', None)
        if tx_log is None:
            return
        while self._logged < len(tx_log):
            ts, raw, packed = tx_log[self._logged]
            self._logged += 1
            hex_bytes = ' '.join(f'{b:02X}' for b in packed)
            stamp = time.strftime("%H:%M:%S", time.localtime(ts))
            ms = int((ts % 1) * 1000)
            self.log_view.appendPlainText(
                f"{stamp}.{ms:03d}  raw=0x{raw:010X}  bytes=[{hex_bytes}]")

    # ---------------- exit ----------------

    def closeEvent(self, event) -> None:
        try:
            self.io.release_outputs()
        except Exception:
            pass
        super().closeEvent(event)


def main():
    if os.environ.get(ARM_ENV) != '1':
        sys.exit(ARM_MESSAGE)

    from hardware.can_provider import CANProvider
    provider = CANProvider(
        channel=Config.CAN_CHANNEL, bitrate=Config.CAN_BITRATE,
        rx_id=Config.CAN_RX_ID, tx_id=Config.CAN_TX_ID)
    source = Config.CAN_CHANNEL

    tx_log_provider = TxLogProvider(provider)
    io = IOManager(tx_log_provider)

    app = QApplication(sys.argv)
    win = WriteConsole(io, source)
    win.show()
    code = app.exec()
    try:
        io.release_outputs()
    finally:
        tx_log_provider.stop()
    sys.exit(code)


if __name__ == "__main__":
    main()
