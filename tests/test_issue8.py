"""Issue 8: RX logging must not spam INFO.

A register change produces exactly ONE INFO line (the raw/bits summary);
the 36-row decode table and unknown-id frames log at DEBUG only.

Runs CANProvider's real _rx_loop against a fake `can` module injected
into sys.modules - no python-can, no hardware.
"""
import logging
import queue
import struct
import sys
import time
import types

# --- fake python-can, installed before hardware.can_provider imports it ---
_buses = []


class FakeMessage:
    def __init__(self, arbitration_id, data, is_extended_id=False):
        self.arbitration_id = arbitration_id
        self.data = bytes(data)
        self.dlc = len(self.data)
        self.is_extended_id = is_extended_id


class FakeBus:
    def __init__(self, **kwargs):
        self.rx_queue = queue.Queue()
        self.sent = []
        _buses.append(self)

    def recv(self, timeout=1.0):
        try:
            return self.rx_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def send(self, msg):
        self.sent.append(msg)

    def shutdown(self):
        pass


fake_can = types.ModuleType('can')
fake_can.Message = FakeMessage
fake_can.interface = types.SimpleNamespace(Bus=lambda **kw: FakeBus(**kw))
sys.modules['can'] = fake_can

from harness import IOBit, bits, capture_logs  # noqa: E402
from hardware.can_provider import CANProvider  # noqa: E402


def _wait_until(pred, timeout=3.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if pred():
            return True
        time.sleep(0.02)
    return False


def test_rx_log_levels():
    logs = capture_logs('elevator.can_provider')
    provider = CANProvider(channel='fake0', rx_id=0x100, tx_id=0x101)
    bus = _buses[-1]
    try:
        # Register change: MSC1 set
        value = bits(IOBit.MSC1)
        bus.rx_queue.put(FakeMessage(0x100, struct.pack('>Q', value)))
        assert _wait_until(lambda: logs.count(contains='raw=') >= 1), \
            "RX change was never logged"

        # One-time "CAN bus opened" startup line aside, a register change
        # must produce exactly one INFO line: the raw/bits summary.
        info_lines = logs.count(level=logging.INFO, contains='CAN RX')
        assert info_lines == 1, \
            f"expected exactly 1 INFO line per register change, got {info_lines}"
        assert logs.count(level=logging.DEBUG, contains='decoded') == 1, \
            "decode table must still appear at DEBUG"
        assert provider.read() == value

        # Same value again: no new change log at all
        bus.rx_queue.put(FakeMessage(0x100, struct.pack('>Q', value)))
        # Unknown id: DEBUG only, never INFO
        bus.rx_queue.put(FakeMessage(0x2A5, b'\x01\x02\x03\x04\x05\x06\x07\x08'))
        assert _wait_until(
            lambda: logs.count(level=logging.DEBUG, contains='UNKNOWN') >= 1), \
            "unknown-id frame was never processed"

        assert logs.count(level=logging.INFO, contains='CAN RX') == 1, \
            "repeat/unknown frames must not add INFO lines"
    finally:
        provider.stop()


def main():
    test_rx_log_levels()
    print("test_issue8: ALL PASS")


if __name__ == '__main__':
    main()
