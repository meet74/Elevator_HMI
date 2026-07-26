"""W3: startup and shutdown zero-frames (crash hygiene).

release_outputs() must transmit the zero frame unconditionally - even
when the register is already 0, the point is the frame actually on the
wire, since a crash+restart re-initializes the in-memory register to 0
but the controller may still be holding pre-crash commands until a fresh
frame arrives.
"""
from harness import IOBit, make


def main():
    # Fresh IOManager, nothing latched: release_outputs() still transmits.
    p, io, sm = make()
    io.release_outputs()
    assert p.tx == [0], f"expected exactly one zero frame, got {p.tx}"

    # With bits latched: release_outputs() clears them and transmits 0.
    io.request_car_call(2)
    io.request_buzzer(True)
    assert p.tx[-1] != 0, "sanity: bits must be latched before release"

    io.release_outputs()
    assert p.tx[-1] == 0, "last TX must be the zero frame"
    assert io._write_data == 0, "write register must be zeroed"

    print("test_w3_zero_frames: PASS")


if __name__ == '__main__':
    main()
