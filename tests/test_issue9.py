"""Issue 9: DO/DC command bits must not latch forever.

request_door_open sets DO on the bus; if no confirmation ever arrives,
tick() clears it after DOOR_CMD_PULSE seconds. No extra TX frames when
there is nothing to clear. Confirmation-based clearing still works and
wins when it happens first.
"""
import os
import time

os.environ['ELEVATOR_DOOR_CMD_PULSE'] = '0.1'

from harness import (  # noqa: E402
    IOBit, ElevatorState, SAFE, bits, make, run_happy_path,
)


def test_pulse_backstop_clears_do():
    p, io, sm = make()

    io.request_door_open()
    assert p.tx[-1] & (1 << IOBit.DO), "DO must be set in TX"

    # Under the pulse: tick() must not clear or retransmit anything
    n = len(p.tx)
    io.tick()
    assert len(p.tx) == n, "no TX while the pulse is still active"
    assert p.tx[-1] & (1 << IOBit.DO)

    # Past the pulse: one combined write with DO clear
    time.sleep(0.15)
    io.tick()
    assert len(p.tx) == n + 1, "exactly one clearing TX expected"
    assert not (p.tx[-1] & (1 << IOBit.DO)), "DO must be cleared"

    # Idle: further ticks send nothing
    io.tick()
    io.tick()
    assert len(p.tx) == n + 1, "no TX frames when nothing changes"


def test_pulse_backstop_clears_dc_via_state_machine():
    p, io, sm = make()

    p.v = SAFE | bits(IOBit.UL)  # moving: arrival branch never runs,
    io.request_door_close()      # so no confirmation-based clear
    assert p.tx[-1] & (1 << IOBit.DC)

    time.sleep(0.15)
    sm.update_from_io(io)        # state machine drives io.tick()
    assert not (p.tx[-1] & (1 << IOBit.DC)), "DC must be cleared via tick()"
    assert sm.state == ElevatorState.MOVING_UP


def test_confirmation_clear_still_wins():
    p, io, sm = make()

    io.request_door_open()
    assert p.tx[-1] & (1 << IOBit.DO)

    # Door confirmed open (DOB held at a floor) before the pulse elapses
    p.v = SAFE | bits(IOBit.DZ, IOBit.P2, IOBit.DOB)
    sm.update_from_io(io)
    assert sm.state == ElevatorState.DOOR_OPEN, sm.state
    assert not (p.tx[-1] & (1 << IOBit.DO)), "confirmation clear must fire"

    # Pulse expiry afterwards must not produce an extra TX
    n = len(p.tx)
    time.sleep(0.15)
    io.tick()
    assert len(p.tx) == n, "no extra TX after confirmation already cleared"


def main():
    test_pulse_backstop_clears_do()
    test_pulse_backstop_clears_dc_via_state_machine()
    test_confirmation_clear_still_wins()
    run_happy_path()
    print("test_issue9: ALL PASS")


if __name__ == '__main__':
    main()
