"""Issue 5: physically impossible bit patterns must not pass silently.

P1+P3 both set with DZ=1 -> no floor (was: silently floor 1).
UL+DL both set          -> no direction (was: silently "UP").
Each distinct bad register logs exactly one ERROR, not one per tick.
"""
import logging

from harness import (
    IOBit, ElevatorState, SAFE, bits, capture_logs, make, run_happy_path,
)


def test_multiple_floor_bits():
    p, io, sm = make()
    logs = capture_logs('elevator.io_manager')

    p.v = SAFE | bits(IOBit.DZ, IOBit.P1, IOBit.P3)
    for _ in range(10):
        assert io.get_floor(p.v) is None
        sm.update_from_io(io)

    errors = logs.count(level=logging.ERROR, contains='Impossible floor')
    assert errors == 1, f"expected exactly 1 ERROR across 10 ticks, got {errors}"

    # A good register clears the rate-limit latch; the same fault recurring
    # later is a new episode and logs again.
    p.v = SAFE | bits(IOBit.DZ, IOBit.P1)
    assert io.get_floor(p.v) == 1
    p.v = SAFE | bits(IOBit.DZ, IOBit.P1, IOBit.P3)
    assert io.get_floor(p.v) is None
    errors = logs.count(level=logging.ERROR, contains='Impossible floor')
    assert errors == 2, f"expected re-log on new fault episode, got {errors}"


def test_both_direction_bits():
    p, io, sm = make()
    logs = capture_logs('elevator.io_manager')

    p.v = SAFE | bits(IOBit.UL, IOBit.DL)
    for _ in range(10):
        assert io.get_direction(p.v) is None
        sm.update_from_io(io)

    errors = logs.count(level=logging.ERROR, contains='Impossible direction')
    assert errors == 1, f"expected exactly 1 ERROR across 10 ticks, got {errors}"


def test_single_bits_still_work():
    p, io, sm = make()
    assert io.get_floor(SAFE | bits(IOBit.DZ, IOBit.P4)) == 4
    assert io.get_direction(SAFE | bits(IOBit.UL)) == "UP"
    assert io.get_direction(SAFE | bits(IOBit.DL)) == "DOWN"
    assert io.get_direction(SAFE) is None


def main():
    test_multiple_floor_bits()
    test_both_direction_bits()
    test_single_bits_still_work()
    run_happy_path()
    print("test_issue5: ALL PASS")


if __name__ == '__main__':
    main()
