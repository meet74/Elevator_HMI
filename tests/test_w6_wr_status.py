"""W6: write-side inspection symmetry - get_write_bit / get_all_wr_status
mirror the read side's get_bit / get_all_rd_status.

Default (mirror layout): latching CALL_2 + BUZZER shows exactly those two
signals True in get_all_wr_status(), everything else False (every mirror
signal has a bit).

Subprocess case (Config reads the env at import): compact layout has no
bit for DOOR_OPEN, so it must read back None rather than False.
"""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def run_mirror_case():
    from harness import make
    from hardware.io_map import WriteSignal

    assert 'ELEVATOR_WRITE_BIT_LAYOUT' not in os.environ
    p, io, sm = make()

    assert io.get_write_bit(WriteSignal.CALL_2) is False
    io.request_car_call(2)
    io.request_buzzer(True)

    status = io.get_all_wr_status()
    for signal in WriteSignal:
        expected = signal in (WriteSignal.CALL_2, WriteSignal.BUZZER)
        assert status[signal] is expected, f"{signal}: expected {expected}, got {status[signal]}"

    print("test_w6_wr_status (mirror): PASS")


def run_compact_case():
    from harness import make
    from hardware.io_map import WriteSignal
    from config import Config
    assert Config.WRITE_BIT_LAYOUT == 'compact', Config.WRITE_BIT_LAYOUT

    p, io, sm = make()
    assert io.get_write_bit(WriteSignal.DOOR_OPEN) is None, \
        "compact: DOOR_OPEN has no bit, must read back None"

    status = io.get_all_wr_status()
    assert status[WriteSignal.DOOR_OPEN] is None
    assert status[WriteSignal.DOOR_CLOSE] is None
    assert status[WriteSignal.EMERGENCY_LIGHT] is None
    assert status[WriteSignal.CALL_1] is False  # has a bit, just unset

    print("test_w6_wr_status (compact): PASS")


def main():
    if '--compact' in sys.argv:
        run_compact_case()
        return

    run_mirror_case()

    env = {**os.environ, 'ELEVATOR_WRITE_BIT_LAYOUT': 'compact'}
    subprocess.run([sys.executable, __file__, '--compact'],
                   env=env, check=True)

    print("test_w6_wr_status: ALL PASS")


if __name__ == '__main__':
    main()
