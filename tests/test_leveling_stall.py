"""Audit finding (post-fix review): a car in LEVELING whose signals all
vanish (no floor, no direction) must not stick on LEVELING forever - it
falls under the same stall timeout as MOVING_UP/MOVING_DOWN (Issue 2).

Also regression-checks that normal leveling under the timeout still
resolves to IDLE on arrival.
"""
import time

from harness import Config, IOBit, ElevatorState, SAFE, bits, make, run_happy_path


def test_leveling_stall_times_out():
    p, io, sm = make()
    old = Config.MOTION_TIMEOUT
    try:
        Config.MOTION_TIMEOUT = 0.05
        p.v = SAFE | bits(IOBit.DZ, IOBit.P2, IOBit.UL)
        sm.update_from_io(io)
        assert sm.state == ElevatorState.LEVELING, sm.state

        p.v = SAFE  # every signal vanishes mid-leveling
        time.sleep(0.08)
        sm.update_from_io(io)
        assert sm.state == ElevatorState.FAULT, sm.state

        p.v = SAFE | bits(IOBit.DZ, IOBit.P2)
        sm.update_from_io(io)
        assert sm.state == ElevatorState.IDLE, sm.state
    finally:
        Config.MOTION_TIMEOUT = old


def test_normal_leveling_still_resolves():
    p, io, sm = make()
    p.v = SAFE | bits(IOBit.DZ, IOBit.P3, IOBit.UL)
    sm.update_from_io(io)
    assert sm.state == ElevatorState.LEVELING, sm.state
    p.v = SAFE | bits(IOBit.DZ, IOBit.P3)
    sm.update_from_io(io)
    assert sm.state == ElevatorState.IDLE, sm.state
    assert sm.floor == 3, sm.floor


def main():
    test_leveling_stall_times_out()
    test_normal_leveling_still_resolves()
    run_happy_path()
    print("test_leveling_stall: ALL PASS")


if __name__ == '__main__':
    main()
