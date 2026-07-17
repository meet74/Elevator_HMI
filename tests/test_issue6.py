"""Issue 6: DOB is a button, not door state.

Default (ELEVATOR_DOOR_POS_BIT unset): behavior unchanged - DOOR_OPEN
follows DOB - and the startup warning about the missing door-position
bit is logged exactly once per state machine.

With ELEVATOR_DOOR_POS_BIT=22: DZ+Pn+bit22 -> DOOR_OPEN; DZ+Pn without
bit22 -> IDLE regardless of DOB. (Run in a subprocess since Config reads
the env at import.)
"""
import logging
import os
import subprocess
import sys


def run_default_case():
    from harness import (
        IOBit, ElevatorState, SAFE, bits, capture_logs, make, run_happy_path,
    )

    logs = capture_logs('elevator.state_machine')
    p, io, sm = make()

    warnings = logs.count(level=logging.WARNING,
                          contains='no door-position feedback bit')
    assert warnings == 1, f"expected startup warning once, got {warnings}"

    def tick():
        sm.update_from_io(io)

    # Legacy behavior: DOB held at a floor -> DOOR_OPEN; released -> IDLE
    p.v = SAFE | bits(IOBit.DZ, IOBit.P2, IOBit.DOB)
    tick()
    assert sm.state == ElevatorState.DOOR_OPEN, sm.state
    p.v = SAFE | bits(IOBit.DZ, IOBit.P2)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state

    run_happy_path()
    print("test_issue6 (default): PASS")


def run_door_pos_case():
    from harness import IOBit, ElevatorState, SAFE, bits, make

    from config import Config
    assert Config.DOOR_POS_BIT == 22, Config.DOOR_POS_BIT

    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    # bit22 set at a floor -> DOOR_OPEN (DOB irrelevant)
    p.v = SAFE | bits(IOBit.DZ, IOBit.P3, IOBit.SPARE_22)
    tick()
    assert sm.state == ElevatorState.DOOR_OPEN, sm.state

    # bit22 clear -> IDLE even with DOB held
    p.v = SAFE | bits(IOBit.DZ, IOBit.P3, IOBit.DOB)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state
    print("test_issue6 (door-pos bit 22): PASS")


def main():
    if '--with-bit' in sys.argv:
        run_door_pos_case()
        return
    assert 'ELEVATOR_DOOR_POS_BIT' not in os.environ, \
        "run the default case with ELEVATOR_DOOR_POS_BIT unset"
    run_default_case()
    env = {**os.environ, 'ELEVATOR_DOOR_POS_BIT': '22'}
    subprocess.run([sys.executable, __file__, '--with-bit'],
                   env=env, check=True)
    print("test_issue6: ALL PASS")


if __name__ == '__main__':
    main()
