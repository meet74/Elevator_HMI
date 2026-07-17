"""Issue 10: EMERGENCY must be exitable and BZ/EL must unlatch.

reset_emergency() clears the sticky alarm (admin-only path; the UI hook
lives behind the settings login). After a successful reset the caller
drops BZ/EL - mirroring AdvancedSettingsDialog._reset_emergency - and
the next tick re-derives the true state from IO. Resetting while not in
EMERGENCY returns False and sends nothing.
"""
from harness import (
    IOBit, ElevatorState, SAFE, bits, make, run_happy_path,
)


def test_reset_emergency():
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    p.v = SAFE | bits(IOBit.DZ, IOBit.P1)
    tick()
    assert sm.state == ElevatorState.IDLE

    # Passenger hits emergency: sticky state + BZ/EL latched on the bus
    sm.request_emergency()
    io.request_buzzer(True)
    io.request_emergency_light(True)
    tick()
    tick()
    assert sm.state == ElevatorState.EMERGENCY, sm.state
    assert p.tx[-1] & (1 << IOBit.BZ)
    assert p.tx[-1] & (1 << IOBit.EL)

    # Admin reset (what AdvancedSettingsDialog._reset_emergency does)
    assert sm.reset_emergency() is True
    assert sm.state == ElevatorState.IDLE, sm.state
    io.request_buzzer(False)
    io.request_emergency_light(False)
    assert not (p.tx[-1] & (1 << IOBit.BZ)), "BZ must be cleared in TX"
    assert not (p.tx[-1] & (1 << IOBit.EL)), "EL must be cleared in TX"

    # Next tick re-derives the true state from IO
    tick()
    assert sm.state == ElevatorState.IDLE
    assert sm.floor == 1

    # Reset while not in EMERGENCY: False, and the caller sends nothing
    n = len(p.tx)
    assert sm.reset_emergency() is False
    assert len(p.tx) == n, "no TX on a no-op reset"


def main():
    test_reset_emergency()
    run_happy_path()
    print("test_issue10: ALL PASS")


if __name__ == '__main__':
    main()
