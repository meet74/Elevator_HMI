"""Fix-spec Q2: ELEVATOR_CAN_BYTE_ORDER must flip RX decode and TX pack.

Default 'big': MSC1 travels in byte[7]. 'little' (subprocess): MSC1 in
byte[0]. Uses a fake `can` module - no python-can, no hardware.
"""
import os
import queue
import struct
import subprocess
import sys
import time
import types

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

from harness import IOBit, bits  # noqa: E402
from hardware.can_provider import CANProvider  # noqa: E402


def _wait_until(pred, timeout=3.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if pred():
            return True
        time.sleep(0.02)
    return False


def run_case(fmt):
    """fmt is '>Q' (big) or '<Q' (little) - what the wire actually uses."""
    provider = CANProvider(channel='fake0', rx_id=0x100, tx_id=0x101)
    bus = _buses[-1]
    try:
        value = bits(IOBit.MSC1)
        bus.rx_queue.put(FakeMessage(0x100, struct.pack(fmt, value)))
        assert _wait_until(lambda: provider.read() == value), \
            f"MSC1 frame packed {fmt!r} decoded to 0x{provider.read():X}"

        provider.write(value)
        assert bus.sent, "TX frame not sent"
        assert bus.sent[-1].data == struct.pack(fmt, value), \
            "TX pack must match the configured byte order"
    finally:
        provider.stop()


def main():
    if '--little' in sys.argv:
        run_case('<Q')
        print("test_q2_byteorder (little): PASS")
        return
    assert 'ELEVATOR_CAN_BYTE_ORDER' not in os.environ
    run_case('>Q')
    print("test_q2_byteorder (big, default): PASS")
    env = {**os.environ, 'ELEVATOR_CAN_BYTE_ORDER': 'little'}
    subprocess.run([sys.executable, __file__, '--little'],
                   env=env, check=True)
    print("test_q2_byteorder: ALL PASS")


if __name__ == '__main__':
    main()
