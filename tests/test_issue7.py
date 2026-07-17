"""Issue 7: CAN link watchdog default and docs must agree.

Decision (project owner): the default stays 10.0s; the docs that claimed
2s (vulnerablity.txt) were wrong and have been aligned to 10s.

Default-config run: link age 10.1s -> DISCONNECTED; fresh frames ->
recovery. Still configurable via ELEVATOR_CAN_LINK_TIMEOUT.
"""
import os

assert 'ELEVATOR_CAN_LINK_TIMEOUT' not in os.environ, \
    "this test checks the DEFAULT timeout - unset ELEVATOR_CAN_LINK_TIMEOUT"

from harness import (  # noqa: E402
    Config, IOBit, ElevatorState, SAFE, bits, make, run_happy_path,
)


def test_default_is_ten_seconds():
    assert Config.CAN_LINK_TIMEOUT == 10.0, Config.CAN_LINK_TIMEOUT


def test_watchdog_trips_past_default():
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    p.v = SAFE | bits(IOBit.DZ, IOBit.P1)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state

    # Just under the timeout: still trusted
    p._age = 9.9
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state

    # Just past it: DISCONNECTED
    p._age = 10.1
    tick()
    assert sm.state == ElevatorState.DISCONNECTED, sm.state

    p._age = 0.1
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state


def main():
    test_default_is_ten_seconds()
    test_watchdog_trips_past_default()
    run_happy_path()
    print("test_issue7: ALL PASS")


if __name__ == '__main__':
    main()
