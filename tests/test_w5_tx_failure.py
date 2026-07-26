"""W5: TX failure must not be silent command loss.

Part 1 (CANProvider unit test, fake `can` module - no hardware, follows
the tests/test_q2_byteorder.py pattern): one failed send + successful
retry still delivers the frame and stays healthy; 3 persistent failures
(each after its own retry) trip tx_healthy() False; a later successful
write heals it.

Part 2 (state-machine integration, harness FakeProvider extended with a
directly-controllable tx_healthy()): tx_healthy()==False is treated
exactly like the link-watchdog failure -> DISCONNECTED; healing flows
through the existing recovery path, including W4's retransmit.
"""
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

_buses = []


class FakeMessage:
    def __init__(self, arbitration_id, data, is_extended_id=False):
        self.arbitration_id = arbitration_id
        self.data = bytes(data)
        self.dlc = len(self.data)
        self.is_extended_id = is_extended_id


class FlakyBus:
    """send() raises for the first `fail_count` calls, then succeeds -
    drives CANProvider.write()'s retry-once path."""

    def __init__(self, **kwargs):
        self.sent = []
        self.send_calls = 0
        self.fail_count = 0
        _buses.append(self)

    def recv(self, timeout=1.0):
        return None

    def send(self, msg):
        self.send_calls += 1
        if self.send_calls <= self.fail_count:
            raise RuntimeError("simulated bus error")
        self.sent.append(msg)

    def shutdown(self):
        pass


fake_can = types.ModuleType('can')
fake_can.Message = FakeMessage
fake_can.interface = types.SimpleNamespace(Bus=lambda **kw: FlakyBus(**kw))
sys.modules['can'] = fake_can

from harness import IOBit, bits, FakeProvider, ElevatorState, SAFE, make  # noqa: E402
from hardware.can_provider import CANProvider  # noqa: E402


def test_provider_retry_then_succeed():
    provider = CANProvider(channel='fake0', rx_id=0x100, tx_id=0x101)
    bus = _buses[-1]
    try:
        bus.fail_count = 1  # first send fails, the retry succeeds
        provider.write(bits(IOBit.C2))
        assert len(bus.sent) == 1, "the retried frame must still go out"
        assert provider.tx_healthy() is True, "one recovered failure must stay healthy"
    finally:
        provider.stop()
    print("test_w5_tx_failure (provider: retry then succeed): PASS")


def test_provider_persistent_failure_then_heal():
    provider = CANProvider(channel='fake0', rx_id=0x100, tx_id=0x101)
    bus = _buses[-1]
    try:
        # Every send (both the attempt and its retry) fails for three
        # consecutive write() calls.
        bus.fail_count = 999
        for _ in range(3):
            provider.write(bits(IOBit.C1))
        assert provider.tx_healthy() is False, \
            "3 persistent write() failures must trip tx_healthy()"

        # Heal: the next write succeeds outright.
        bus.fail_count = 0
        provider.write(bits(IOBit.C1))
        assert provider.tx_healthy() is True, "a successful write must heal tx_healthy()"
    finally:
        provider.stop()
    print("test_w5_tx_failure (provider: persistent failure then heal): PASS")


class TxHealthProvider(FakeProvider):
    """FakeProvider with a directly-controllable tx_healthy(), so the
    state-machine integration case doesn't need real retry timing."""

    def __init__(self):
        super().__init__()
        self.healthy = True

    def tx_healthy(self):
        return self.healthy


def test_state_machine_tx_failure_disconnects_and_recovers():
    provider = TxHealthProvider()
    p, io, sm = make(provider=provider)

    def tick():
        sm.update_from_io(io)

    p.v = SAFE | bits(IOBit.DZ, IOBit.P1)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state

    io.request_buzzer(True)
    reg_before_failure = p.tx[-1]

    p.healthy = False
    tick()
    assert sm.state == ElevatorState.DISCONNECTED, sm.state

    n = len(p.tx)
    p.healthy = True
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state
    assert len(p.tx) == n + 1, "healing must trigger exactly one W4 retransmit frame"
    assert p.tx[-1] == reg_before_failure, \
        "retransmit must equal the pre-failure write register"

    print("test_w5_tx_failure (state machine: DISCONNECTED + recovery retransmit): PASS")


def main():
    test_provider_retry_then_succeed()
    test_provider_persistent_failure_then_heal()
    test_state_machine_tx_failure_disconnects_and_recovers()
    print("test_w5_tx_failure: ALL PASS")


if __name__ == '__main__':
    main()
