"""Shared headless test harness (Appendix A of the fix spec).

No Qt, no python-can: drives ElevatorStateMachine + IOManager against a
FakeProvider. Import this first in every test file - it puts the repo
root on sys.path before pulling in project modules.

Run any test file directly:  python3 tests/test_issueN.py
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import Config                                        # noqa: E402
from hardware.io_map import IOBit                                # noqa: E402
from hardware.io_manager import IOManager                        # noqa: E402
from core.state_machine import ElevatorStateMachine, ElevatorState  # noqa: E402


class FakeProvider:
    def __init__(self):
        self.v = 0          # register the "controller" is broadcasting
        self.tx = []        # every frame the HMI wrote
        self._age = 0.0     # simulated link age
        self.reads = 0      # how many times the HMI read the register

    def read(self):
        self.reads += 1
        return self.v

    def write(self, d):
        self.tx.append(d)

    def last_rx_age(self):
        return self._age


def bits(*bs):
    x = 0
    for b in bs:
        x |= 1 << b
    return x


SAFE = bits(IOBit.MSC1, IOBit.MSC, IOBit.GC1, IOBit.GC,
            IOBit.TLC, IOBit.LT, IOBit.UT)


def make(provider=None):
    """Fresh provider + IO manager + state machine triple."""
    p = provider if provider is not None else FakeProvider()
    io = IOManager(provider=p)
    sm = ElevatorStateMachine()
    return p, io, sm


class CapturingHandler(logging.Handler):
    """Collects log records so tests can assert on what got logged."""

    def __init__(self):
        super().__init__()
        self.records = []

    def emit(self, record):
        self.records.append(record)

    def count(self, level=None, contains=None):
        n = 0
        for r in self.records:
            if level is not None and r.levelno != level:
                continue
            if contains is not None and contains not in r.getMessage():
                continue
            n += 1
        return n


def capture_logs(logger_name='elevator'):
    h = CapturingHandler()
    lg = logging.getLogger(logger_name)
    lg.addHandler(h)
    lg.setLevel(logging.DEBUG)
    return h


def run_happy_path():
    """Appendix A happy-path regression - must always pass."""
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    # 1. stationary at floor 1
    p.v = SAFE | bits(IOBit.DZ, IOBit.P1)
    tick()
    assert sm.state == ElevatorState.IDLE, f"step1: {sm.state}"
    assert sm.floor == 1, f"step1: floor {sm.floor}"

    # 2. call floor 3
    assert sm.request_floor(3) is True, "step2: call not registered"
    io.request_car_call(3)
    assert p.tx and (p.tx[-1] & (1 << IOBit.C3)), "step2: C3 not in TX"

    # 3. traveling up
    p.v = SAFE | bits(IOBit.UL)
    tick()
    assert sm.state == ElevatorState.MOVING_UP, f"step3: {sm.state}"

    # 4. arrive at floor 3
    p.v = SAFE | bits(IOBit.DZ, IOBit.P3)
    tick()
    assert sm.state == ElevatorState.IDLE, f"step4: {sm.state}"
    assert sm.floor == 3, f"step4: floor {sm.floor}"
    assert sm.pending_calls == frozenset(), f"step4: pending {sm.pending_calls}"
    assert not (p.tx[-1] & (1 << IOBit.C3)), "step4: C3 not cleared"

    # 5. link watchdog trips, then recovers
    p._age = Config.CAN_LINK_TIMEOUT + 0.1
    tick()
    assert sm.state == ElevatorState.DISCONNECTED, f"step5: {sm.state}"
    p._age = 0.1
    tick()
    assert sm.state == ElevatorState.IDLE, f"step5 recovery: {sm.state}"

    # 6. emergency is sticky across ticks
    sm.request_emergency()
    tick()
    assert sm.state == ElevatorState.EMERGENCY, f"step6: {sm.state}"
    tick()
    assert sm.state == ElevatorState.EMERGENCY, f"step6 sticky: {sm.state}"

    return p, io, sm
