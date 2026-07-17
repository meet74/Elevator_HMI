"""Issue 2: stuck motion label - car stalls mid-shaft.

MOVING_UP, then no DZ/UL/DL for longer than MOTION_TIMEOUT -> FAULT.
Under the timeout the state must stay MOVING_UP (a dropped tick is not
an instant fault).
"""
import os
import time

os.environ['ELEVATOR_MOTION_TIMEOUT'] = '0.1'

from harness import (  # noqa: E402
    IOBit, ElevatorState, SAFE, bits, make, run_happy_path,
)


def test_stall_faults_after_timeout():
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    p.v = SAFE | bits(IOBit.UL)
    tick()
    assert sm.state == ElevatorState.MOVING_UP, sm.state

    # Signals drop entirely (stalled between floors) - under the timeout
    # the state must NOT change.
    p.v = SAFE
    tick()
    assert sm.state == ElevatorState.MOVING_UP, sm.state

    # Past the timeout -> FAULT
    time.sleep(0.15)
    tick()
    assert sm.state == ElevatorState.FAULT, sm.state


def test_no_fault_when_direction_returns():
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    p.v = SAFE | bits(IOBit.DL)
    tick()
    assert sm.state == ElevatorState.MOVING_DOWN, sm.state

    # Direction drops briefly, then comes back; then a normal arrival.
    p.v = SAFE
    tick()
    assert sm.state == ElevatorState.MOVING_DOWN, sm.state
    p.v = SAFE | bits(IOBit.DL)
    tick()
    assert sm.state == ElevatorState.MOVING_DOWN, sm.state
    p.v = SAFE | bits(IOBit.DZ, IOBit.P1)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state
    assert sm.floor == 1


def main():
    test_stall_faults_after_timeout()
    test_no_fault_when_direction_returns()
    run_happy_path()
    print("test_issue2: ALL PASS")


if __name__ == '__main__':
    main()
