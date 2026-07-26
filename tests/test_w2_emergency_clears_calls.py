"""W2: emergency (and reset) must clear car-call bits on the bus.

request_car_call(2), request_car_call(4) -> both land in the write
register. sm.request_emergency() + one tick -> the very next TX frame has
ALL car-call bits clear, in exactly one additional frame (not one per
call), and BUZ/EL state (set beforehand) is untouched by this specific
clear. A second tick while still EMERGENCY must not re-emit the clear
(one-shot per emergency).
"""
from harness import IOBit, ElevatorState, SAFE, bits, make


def main():
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    # Settle at a known floor first, independent of harness's default
    # provider state.
    p.v = SAFE | bits(IOBit.DZ, IOBit.P1)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state

    io.request_car_call(2)
    io.request_car_call(4)
    assert p.tx[-1] & (1 << IOBit.C2), "C2 must be latched before emergency"
    assert p.tx[-1] & (1 << IOBit.C4), "C4 must be latched before emergency"

    io.request_buzzer(True)
    io.request_emergency_light(True)
    assert p.tx[-1] & (1 << IOBit.BZ)
    assert p.tx[-1] & (1 << IOBit.EL)

    n = len(p.tx)
    sm.request_emergency()
    tick()

    assert sm.state == ElevatorState.EMERGENCY, sm.state
    assert len(p.tx) == n + 1, \
        f"expected exactly one clearing frame, got {len(p.tx) - n}"

    cleared = p.tx[-1]
    assert not (cleared & (1 << IOBit.C1)), "C1 must be clear"
    assert not (cleared & (1 << IOBit.C2)), "C2 must be clear"
    assert not (cleared & (1 << IOBit.C3)), "C3 must be clear"
    assert not (cleared & (1 << IOBit.C4)), "C4 must be clear"
    assert cleared & (1 << IOBit.BZ), "BUZ must be untouched by the call clear"
    assert cleared & (1 << IOBit.EL), "EL must be untouched by the call clear"

    n2 = len(p.tx)
    tick()
    assert len(p.tx) == n2, "clear must be one-shot per emergency, not per tick"

    print("test_w2_emergency_clears_calls: PASS")


if __name__ == '__main__':
    main()
