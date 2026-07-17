"""Issue 1: leveling fault detection.

Floor N Ready + UL/DL held: under the timeout -> LEVELING; past the
timeout -> FAULT (error logged once); UL drops -> recovery back to IDLE.
Normal arrivals must not trigger either (happy-path regression).
"""
import logging
import os
import time

os.environ['ELEVATOR_LEVELING_FAULT_TIMEOUT'] = '0.1'

from harness import (  # noqa: E402
    IOBit, ElevatorState, SAFE, bits, capture_logs, make, run_happy_path,
)


def test_leveling_then_fault_then_recovery():
    p, io, sm = make()
    logs = capture_logs('elevator.state_machine')

    def tick():
        sm.update_from_io(io)

    # Under the timeout: floor 2 ready + UL held -> LEVELING
    p.v = SAFE | bits(IOBit.DZ, IOBit.P2, IOBit.UL)
    tick()
    assert sm.state == ElevatorState.LEVELING, sm.state
    tick()
    assert sm.state == ElevatorState.LEVELING, sm.state

    # Held past the timeout -> FAULT, error logged exactly once
    time.sleep(0.15)
    for _ in range(5):
        tick()
    assert sm.state == ElevatorState.FAULT, sm.state
    errors = logs.count(level=logging.ERROR, contains='Leveling fault')
    assert errors == 1, f"expected exactly 1 leveling-fault ERROR, got {errors}"

    # Fault must NOT clear while UL is still held (gated recovery)
    tick()
    assert sm.state == ElevatorState.FAULT, sm.state

    # UL drops -> recovery tick returns to IDLE
    p.v = SAFE | bits(IOBit.DZ, IOBit.P2)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state
    assert sm.floor == 2


def test_leveling_clears_without_fault():
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    # Brief leveling that resolves before the timeout -> straight to IDLE
    p.v = SAFE | bits(IOBit.DZ, IOBit.P3, IOBit.DL)
    tick()
    assert sm.state == ElevatorState.LEVELING, sm.state
    p.v = SAFE | bits(IOBit.DZ, IOBit.P3)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state


def main():
    test_leveling_then_fault_then_recovery()
    test_leveling_clears_without_fault()
    run_happy_path()
    print("test_issue1: ALL PASS")


if __name__ == '__main__':
    main()
