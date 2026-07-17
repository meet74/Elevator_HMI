"""Issue 3: gate diagnosis must reach the display path.

sm.fault_detail exposes IOManager.get_gate_status() while FAULTed on the
safety circuit, and clears on recovery. (The DoorIndicator/i18n rendering
is Qt-side and verified by inspection per the fix spec.)
"""
from harness import (
    IOBit, ElevatorState, SAFE, bits, make, run_happy_path,
)


def _clear(reg, *bs):
    for b in bs:
        reg &= ~(1 << b)
    return reg


def test_gate_diagnosis():
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    at_floor3 = SAFE | bits(IOBit.DZ, IOBit.P3)

    # GC cleared at floor 3 -> FAULT with FRONT_GATE_OPEN
    p.v = _clear(at_floor3, IOBit.GC)
    tick()
    assert sm.state == ElevatorState.FAULT, sm.state
    assert sm.fault_detail == 'FRONT_GATE_OPEN', sm.fault_detail

    # GC1 cleared instead -> REAR_GATE_OPEN
    p.v = _clear(at_floor3, IOBit.GC1)
    tick()
    assert sm.state == ElevatorState.FAULT, sm.state
    assert sm.fault_detail == 'REAR_GATE_OPEN', sm.fault_detail

    # MSC1 + MSC cleared -> MSC_OPEN
    p.v = _clear(at_floor3, IOBit.MSC1, IOBit.MSC)
    tick()
    assert sm.state == ElevatorState.FAULT, sm.state
    assert sm.fault_detail == 'MSC_OPEN', sm.fault_detail

    # Restore -> recovery, detail cleared
    p.v = at_floor3
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state
    assert sm.fault_detail is None, sm.fault_detail


def test_non_gate_fault_has_no_detail():
    p, io, sm = make()
    # Safety fault away from any floor: no gate pattern applies
    p.v = _clear(SAFE, IOBit.TLC)
    sm.update_from_io(io)
    assert sm.state == ElevatorState.FAULT, sm.state
    assert sm.fault_detail is None, sm.fault_detail


def main():
    test_gate_diagnosis()
    test_non_gate_fault_has_no_detail()
    run_happy_path()
    print("test_issue3: ALL PASS")


if __name__ == '__main__':
    main()
