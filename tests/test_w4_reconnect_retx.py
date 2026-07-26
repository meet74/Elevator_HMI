"""W4: retransmit current write register after link recovery.

Latch BUZ, kill the link (provider._age above timeout, tick ->
DISCONNECTED), restore the link, tick again -> the TX list gains exactly
one frame, equal to the pre-death register unchanged.
"""
from harness import IOBit, ElevatorState, SAFE, bits, make, Config


def main():
    p, io, sm = make()

    def tick():
        sm.update_from_io(io)

    p.v = SAFE | bits(IOBit.DZ, IOBit.P1)
    tick()
    assert sm.state == ElevatorState.IDLE, sm.state

    io.request_buzzer(True)
    reg_before_death = p.tx[-1]
    assert reg_before_death & (1 << IOBit.BZ)

    p._age = Config.CAN_LINK_TIMEOUT + 0.1
    tick()
    assert sm.state == ElevatorState.DISCONNECTED, sm.state

    n = len(p.tx)
    p._age = 0.1
    tick()

    assert sm.state == ElevatorState.IDLE, sm.state
    assert len(p.tx) == n + 1, \
        f"expected exactly one retransmit frame, got {len(p.tx) - n}"
    assert p.tx[-1] == reg_before_death, \
        "retransmit must equal the pre-death write register unchanged"

    print("test_w4_reconnect_retx: PASS")


if __name__ == '__main__':
    main()
