"""
READ CONSOLE - development / hardware-verification tool. NOT for production.

Shows, live, exactly how the HMI reads the elevator controller:
  raw CAN frame -> byte-order decode -> 40-bit register -> named IO bits
  -> interpretation rules (READY / FLOOR / DIRECTION / GATE) -> HMI state.

Purpose: sit next to the hardware team with the real controller on the
bus and confirm, signal by signal, that what the firmware sends is what
the HMI understands. Directly answers the open questions in
docs/OPEN_QUESTIONS.md:

  Q1 (UL/DL semantics): the UL/DL tracker times every rise/fall and
      shows held duration - continuous-during-travel vs leveling-pulse
      is visible at a glance.
  Q2 (byte order): flip inputs one at a time on the controller; the bit
      that lights in the grid is the bit the HMI decoded. Run with
      ELEVATOR_CAN_BYTE_ORDER=little to compare the mirrored decode.

STRICTLY READ-ONLY: the provider is wrapped so ANY write attempt raises.
This tool can never drive the bus, the doors, or the car.

Usage:
  On the Pi with real CAN:   python3 tools/read_console.py
  On a laptop, no hardware:  python3 tools/read_console.py --sim
  Byte-order comparison:     ELEVATOR_CAN_BYTE_ORDER=little python3 tools/read_console.py
"""
import argparse
import os
import sys
import threading
import time
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QGridLayout, QVBoxLayout, QHBoxLayout,
    QFrame, QPlainTextEdit,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

from config import Config
from hardware.io_map import IOBit, IO_INFO, SAFETY_BITS, FLOOR_BITS
from hardware.io_manager import IOManager
from core.state_machine import ElevatorStateMachine, ElevatorState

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


class ReadOnlyProvider:
    """Wraps any provider and hard-refuses writes. A verification tool
    parked next to a live elevator must be physically incapable of
    driving the bus, no matter what code path is reached."""

    def __init__(self, inner):
        self._inner = inner

    def read(self):
        return self._inner.read()

    def write(self, data):
        raise RuntimeError(
            "read_console is READ-ONLY - write() refused (tried to send "
            f"0x{data:010X})")

    def last_rx_age(self):
        fn = getattr(self._inner, 'last_rx_age', None)
        return fn() if fn else 0.0

    def stop(self):
        fn = getattr(self._inner, 'stop', None)
        if fn:
            fn()


class SimProvider:
    """Scripted ride so the console runs with no hardware: floor 1 ready,
    call up, travel with UL, level, arrive floor 3, sit, gate blip,
    recover, repeat. Includes one impossible-pattern frame so the
    rejection path can be demonstrated to the hardware team."""

    def __init__(self):
        def b(*bs):
            x = 0
            for bit in bs:
                x |= 1 << bit
            return x

        SAFE = b(IOBit.MSC1, IOBit.MSC, IOBit.GC1, IOBit.GC,
                 IOBit.TLC, IOBit.LT, IOBit.UT)
        self._script = [
            (2.0, SAFE | b(IOBit.DZ, IOBit.P1)),                # floor 1 ready
            (3.0, SAFE | b(IOBit.UL)),                          # travelling up
            (1.5, SAFE | b(IOBit.UL, IOBit.DZ, IOBit.P3)),      # leveling at 3
            (3.0, SAFE | b(IOBit.DZ, IOBit.P3)),                # floor 3 ready
            (1.0, SAFE | b(IOBit.DZ, IOBit.P3, IOBit.DOB)),     # DOB held
            (2.0, SAFE | b(IOBit.DZ, IOBit.P3)),
            (2.0, (SAFE & ~(1 << IOBit.GC)) | b(IOBit.DZ, IOBit.P3)),  # front gate open
            (2.0, SAFE | b(IOBit.DZ, IOBit.P3)),                # recovered
            (1.0, SAFE | b(IOBit.DZ, IOBit.P1, IOBit.P3)),      # impossible P1+P3
            (2.0, SAFE | b(IOBit.DL)),                          # travelling down
            (1.5, SAFE | b(IOBit.DL, IOBit.DZ, IOBit.P1)),      # leveling at 1
        ]
        self._value = self._script[0][1]
        self._last_rx = time.time()
        self._running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while self._running:
            for hold, value in self._script:
                if not self._running:
                    return
                self._value = value
                self._last_rx = time.time()
                end = time.time() + hold
                while time.time() < end and self._running:
                    self._last_rx = time.time()  # frames keep arriving
                    time.sleep(0.1)

    def read(self):
        return self._value

    def last_rx_age(self):
        return time.time() - self._last_rx

    def stop(self):
        self._running = False


class EdgeTracker:
    """Times rises/falls of one bit - the Q1 evidence collector."""

    def __init__(self):
        self.value = False
        self.rise_t = None
        self.fall_t = None
        self.rise_count = 0
        self.last_held = None  # duration of the most recent completed pulse

    def update(self, value: bool, now: float):
        if value and not self.value:
            self.rise_t = now
            self.rise_count += 1
        elif not value and self.value:
            self.fall_t = now
            if self.rise_t is not None:
                self.last_held = now - self.rise_t
        self.value = value

    def describe(self) -> str:
        if self.value and self.rise_t is not None:
            return f"HIGH {time.time() - self.rise_t:6.1f}s  (rises: {self.rise_count})"
        if self.last_held is not None:
            return f"low   last pulse {self.last_held:5.2f}s  (rises: {self.rise_count})"
        return f"low   never asserted"


class ReadConsole(QWidget):
    def __init__(self, io: IOManager, sm: ElevatorStateMachine, source: str):
        super().__init__()
        self.io = io
        self.sm = sm
        self.source = source
        self.prev_register = None
        self.frame_changes = 0
        self.ul_track = EdgeTracker()
        self.dl_track = EdgeTracker()
        self.log_lines = deque(maxlen=400)
        self._bit_labels = {}
        self._build()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh)
        self.timer.start(100)

    # ---------------- UI construction ----------------

    def _card(self):
        f = QFrame()
        f.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};"
                        f"border-radius:8px;}} QLabel{{border:none;}}")
        return f

    def _build(self):
        self.setWindowTitle("Elevator HMI - READ CONSOLE (dev only)")
        self.setStyleSheet(f"background:{BG}; color:{TEXT};")
        self.resize(1180, 720)

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        # --- header ---
        head = self._card()
        hl = QHBoxLayout(head)
        hl.setContentsMargins(14, 8, 14, 8)
        title = QLabel("READ CONSOLE  -  dev/verification only, bus writes blocked")
        title.setFont(MONO)
        title.setStyleSheet(f"color:{AMBER};")
        self.head_right = QLabel("")
        self.head_right.setFont(MONO)
        hl.addWidget(title)
        hl.addStretch()
        hl.addWidget(self.head_right)
        root.addWidget(head)

        mid = QHBoxLayout()
        mid.setSpacing(10)
        root.addLayout(mid, stretch=3)

        # --- bit grid ---
        grid_card = self._card()
        gv = QVBoxLayout(grid_card)
        gv.setContentsMargins(14, 10, 14, 10)
        gt = QLabel("RAW REGISTER BITS  (what each wire reads as, right now)")
        gt.setFont(MONO)
        gt.setStyleSheet(f"color:{DIM};")
        gv.addWidget(gt)
        self.raw_label = QLabel("raw: -")
        self.raw_label.setFont(MONO_BIG)
        gv.addWidget(self.raw_label)

        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(3)
        bits_sorted = sorted(IO_INFO.keys(), key=int)
        cols = 3
        rows = (len(bits_sorted) + cols - 1) // cols
        for i, bit in enumerate(bits_sorted):
            name = IO_INFO[bit][0]
            lbl = QLabel(f"● {int(bit):2d} {name}")
            lbl.setFont(MONO)
            lbl.setStyleSheet(f"color:{DIM};")
            self._bit_labels[bit] = lbl
            grid.addWidget(lbl, i % rows, i // rows)
        gv.addLayout(grid)
        gv.addStretch()
        mid.addWidget(grid_card, stretch=5)

        # --- derived panel ---
        der_card = self._card()
        dv = QVBoxLayout(der_card)
        dv.setContentsMargins(14, 10, 14, 10)
        dt = QLabel("HOW THE HMI INTERPRETS IT  (rule -> result)")
        dt.setFont(MONO)
        dt.setStyleSheet(f"color:{DIM};")
        dv.addWidget(dt)
        self.derived_label = QLabel("")
        self.derived_label.setFont(MONO)
        self.derived_label.setTextFormat(Qt.RichText)
        dv.addWidget(self.derived_label)
        dv.addSpacing(8)
        q1 = QLabel("Q1 EVIDENCE - UL/DL timing (continuous vs pulse?)")
        q1.setFont(MONO)
        q1.setStyleSheet(f"color:{DIM};")
        dv.addWidget(q1)
        self.q1_label = QLabel("")
        self.q1_label.setFont(MONO)
        dv.addWidget(self.q1_label)
        dv.addStretch()
        mid.addWidget(der_card, stretch=4)

        # --- change log ---
        log_card = self._card()
        lv = QVBoxLayout(log_card)
        lv.setContentsMargins(14, 10, 14, 10)
        lt = QLabel("REGISTER CHANGE LOG  (timestamp, raw, which bits rose/fell)")
        lt.setFont(MONO)
        lt.setStyleSheet(f"color:{DIM};")
        lv.addWidget(lt)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(MONO)
        self.log.setStyleSheet(f"QPlainTextEdit{{background:{BG};color:{TEXT};"
                               f"border:1px solid {BORDER};border-radius:6px;}}")
        lv.addWidget(self.log)
        root.addWidget(log_card, stretch=2)

    # ---------------- refresh ----------------

    def _refresh(self):
        now = time.time()
        snapshot = self.io.getData()
        self.sm.update_from_io(self.io)

        age = self.io.last_rx_age()
        age_col = GREEN if age <= Config.CAN_LINK_TIMEOUT else RED
        self.head_right.setText(
            f"src={self.source}  byte_order={Config.CAN_BYTE_ORDER}  "
            f"rx_id=0x{Config.CAN_RX_ID:03X}  link_age=")
        self.head_right.setText(
            f'<span style="color:{DIM}">src={self.source}  '
            f'byte_order={Config.CAN_BYTE_ORDER}  rx_id=0x{Config.CAN_RX_ID:03X}  '
            f'changes={self.frame_changes}  link_age=</span>'
            f'<span style="color:{age_col}">{age:5.1f}s</span>')
        self.head_right.setTextFormat(Qt.RichText)

        self.raw_label.setText(f"raw: 0x{snapshot:010X}   0b{snapshot:040b}")

        for bit, lbl in self._bit_labels.items():
            on = bool(snapshot & (1 << bit))
            name = IO_INFO[bit][0]
            color = GREEN if on else DIM
            lbl.setText(f"{'●' if on else '○'} {int(bit):2d} {name}")
            lbl.setStyleSheet(f"color:{color};")

        # derived values, each with the rule it came from
        ready = self.io.is_ready(snapshot)
        floor = self.io.get_floor(snapshot)
        floor_ready = self.io.get_floor_ready(snapshot)
        direction = self.io.get_direction(snapshot)
        gate = self.io.get_gate_status(snapshot)
        dob = self.io.is_door_open_pressed(snapshot)
        state = self.sm.state

        def row(rule, value, good=None):
            col = TEXT if good is None else (GREEN if good else RED)
            return (f'<span style="color:{DIM}">{rule:<34s}</span>'
                    f'<span style="color:{col}">{value}</span><br>')

        state_col = {
            ElevatorState.FAULT: RED,
            ElevatorState.DISCONNECTED: RED,
            ElevatorState.EMERGENCY: RED,
            ElevatorState.LEVELING: AMBER,
        }.get(state, GREEN)

        html = '<pre style="margin:0">'
        html += row("READY (7 safety bits all 1)", "YES" if ready else "NO", ready)
        html += row("FLOOR (DZ + exactly one Pn)",
                    str(floor) if floor else "-", floor is not None)
        html += row("FLOOR READY (ready + floor)",
                    str(floor_ready) if floor_ready else "-", floor_ready is not None)
        html += row("DIRECTION (UL/DL)", direction or "-")
        html += row("GATE DIAGNOSIS", gate or "-", gate is None)
        html += row("DOB (door-open button)", "PRESSED" if dob else "-")
        html += (f'<span style="color:{DIM}">{"HMI STATE":<34s}</span>'
                 f'<span style="color:{state_col};font-weight:bold">{state.value}</span>')
        if state == ElevatorState.FAULT and self.sm.fault_detail:
            html += f'  <span style="color:{RED}">{self.sm.fault_detail}</span>'
        html += '</pre>'
        self.derived_label.setText(html)

        self.ul_track.update(bool(snapshot & (1 << IOBit.UL)), now)
        self.dl_track.update(bool(snapshot & (1 << IOBit.DL)), now)
        self.q1_label.setText(f"UL: {self.ul_track.describe()}\n"
                              f"DL: {self.dl_track.describe()}")

        # change log
        if snapshot != self.prev_register:
            if self.prev_register is not None:
                rose = snapshot & ~self.prev_register
                fell = self.prev_register & ~snapshot
                rose_n = [IO_INFO[b][0] for b in IO_INFO if rose & (1 << b)]
                fell_n = [IO_INFO[b][0] for b in IO_INFO if fell & (1 << b)]
                parts = []
                if rose_n:
                    parts.append("+" + " +".join(rose_n))
                if fell_n:
                    parts.append("-" + " -".join(fell_n))
                stamp = time.strftime("%H:%M:%S", time.localtime(now))
                ms = int((now % 1) * 1000)
                self.log_lines.append(
                    f"{stamp}.{ms:03d}  0x{snapshot:010X}  {'  '.join(parts)}")
                self.log.setPlainText("\n".join(reversed(self.log_lines)))
                self.frame_changes += 1
            self.prev_register = snapshot


def main():
    ap = argparse.ArgumentParser(description="Elevator HMI read console (dev only)")
    ap.add_argument("--sim", action="store_true",
                    help="scripted fake ride instead of real CAN hardware")
    args = ap.parse_args()

    if args.sim:
        provider = SimProvider()
        source = "SIM"
    else:
        from hardware.can_provider import CANProvider
        provider = CANProvider(
            channel=Config.CAN_CHANNEL, bitrate=Config.CAN_BITRATE,
            rx_id=Config.CAN_RX_ID, tx_id=Config.CAN_TX_ID)
        source = Config.CAN_CHANNEL

    provider = ReadOnlyProvider(provider)
    io = IOManager(provider)
    sm = ElevatorStateMachine()

    app = QApplication(sys.argv)
    win = ReadConsole(io, sm, source)
    win.show()
    code = app.exec()
    provider.stop()
    sys.exit(code)


if __name__ == "__main__":
    main()
