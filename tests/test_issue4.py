"""Issue 4: torn reads - one register snapshot per update_from_io tick.

The RX thread can swap the cached register between provider reads; a tick
that calls read() several times can mix bits from two frames. The fix takes
one getData() snapshot per tick and passes it into every helper.
"""
from harness import (
    FakeProvider, IOBit, ElevatorState, SAFE, bits, make, run_happy_path,
)


class AlternatingProvider(FakeProvider):
    """read() returns frame A, then frame B, alternating - simulates the
    RX thread swapping the register between the tick's helper calls."""

    def __init__(self, a, b):
        super().__init__()
        self.a, self.b = a, b

    def read(self):
        v = self.a if self.reads % 2 == 0 else self.b
        self.reads += 1
        return v


def test_tick_is_consistent_with_one_frame():
    frame_a = SAFE | bits(IOBit.DZ, IOBit.P3)   # ready, idle at floor 3
    frame_b = 0                                  # everything dropped
    p, io, sm = make(AlternatingProvider(frame_a, frame_b))

    sm.update_from_io(io)

    # Must be consistent with frame A alone (the tick's single snapshot):
    # IDLE at floor 3. A torn read would have mixed in frame B's cleared
    # safety bits and produced FAULT.
    assert sm.state == ElevatorState.IDLE, sm.state
    assert sm.floor == 3, sm.floor


def test_one_provider_read_per_tick():
    frame_a = SAFE | bits(IOBit.DZ, IOBit.P2)
    p, io, sm = make(AlternatingProvider(frame_a, 0))

    sm.update_from_io(io)
    first = p.reads
    sm.update_from_io(io)

    assert first == 1, f"expected 1 read on first tick, got {first}"
    assert p.reads == 2, f"expected 1 read per tick, got {p.reads - first}"


def main():
    test_tick_is_consistent_with_one_frame()
    test_one_provider_read_per_tick()
    run_happy_path()
    print("test_issue4: ALL PASS")


if __name__ == '__main__':
    main()
