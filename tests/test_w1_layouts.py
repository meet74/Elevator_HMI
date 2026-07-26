"""W1: dual write-bit layout (makes fix-spec Q3 a config flag, not a
rewrite).

Default (ELEVATOR_WRITE_BIT_LAYOUT unset = 'mirror'): request_car_call(3)
lands on bit 26, identical to the HMI's original hardcoded behavior.

Subprocess cases (Config reads the env at import - see tests/test_issue6.py
for the pattern this follows):
  --compact           layout='compact': call(3) -> bit 2; door_open() is a
                       no-op (no bit defined) and warns once
  --compact-override  layout='compact' + ELEVATOR_WR_BIT_DOOR_OPEN=6
  --invalid           unknown layout name -> startup raises
"""
import logging
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def run_mirror_case():
    from harness import make

    assert 'ELEVATOR_WRITE_BIT_LAYOUT' not in os.environ
    p, io, sm = make()
    io.request_car_call(3)
    assert p.tx[-1] & (1 << 26), "mirror: CALL_3 must land on bit 26"
    assert not (p.tx[-1] & (1 << 2)), "mirror: bit 2 must stay clear"
    print("test_w1_layouts (mirror default): PASS")


def run_compact_case():
    from harness import make, capture_logs
    from config import Config
    assert Config.WRITE_BIT_LAYOUT == 'compact', Config.WRITE_BIT_LAYOUT

    logs = capture_logs('elevator.io_manager')
    p, io, sm = make()

    io.request_car_call(3)
    assert p.tx[-1] & (1 << 2), "compact: CALL_3 must land on bit 2"
    assert not (p.tx[-1] & (1 << 26)), "compact: bit 26 must stay clear"

    n = len(p.tx)
    result = io.request_door_open()
    assert result is None, "no bit in layout must return None"
    assert len(p.tx) == n, "no bit in layout must not emit a TX frame"

    warnings = logs.count(level=logging.WARNING,
                          contains='DOOR_OPEN has no write-bit')
    assert warnings == 1, f"expected exactly 1 warning, got {warnings}"

    io.request_door_open()  # second call must not warn again
    warnings2 = logs.count(level=logging.WARNING,
                           contains='DOOR_OPEN has no write-bit')
    assert warnings2 == 1, f"warning must be logged once, got {warnings2}"
    print("test_w1_layouts (compact): PASS")


def run_compact_override_case():
    from harness import make
    from config import Config
    assert Config.WRITE_BIT_LAYOUT == 'compact', Config.WRITE_BIT_LAYOUT

    p, io, sm = make()
    io.request_door_open()
    assert p.tx, "override: DOOR_OPEN must emit a TX frame"
    assert p.tx[-1] & (1 << 6), "override: DOOR_OPEN must land on bit 6"
    print("test_w1_layouts (compact + env override): PASS")


def run_invalid_case():
    try:
        import config  # noqa: F401
    except RuntimeError as e:
        assert 'ELEVATOR_WRITE_BIT_LAYOUT' in str(e), e
        print("test_w1_layouts (invalid layout raises): PASS")
        return
    raise AssertionError("expected RuntimeError for an invalid layout name")


def main():
    if '--compact' in sys.argv:
        run_compact_case()
        return
    if '--compact-override' in sys.argv:
        run_compact_override_case()
        return
    if '--invalid' in sys.argv:
        run_invalid_case()
        return

    run_mirror_case()

    env = {**os.environ, 'ELEVATOR_WRITE_BIT_LAYOUT': 'compact'}
    subprocess.run([sys.executable, __file__, '--compact'],
                   env=env, check=True)

    env2 = {**os.environ, 'ELEVATOR_WRITE_BIT_LAYOUT': 'compact',
            'ELEVATOR_WR_BIT_DOOR_OPEN': '6'}
    subprocess.run([sys.executable, __file__, '--compact-override'],
                   env=env2, check=True)

    env3 = {**os.environ, 'ELEVATOR_WRITE_BIT_LAYOUT': 'bogus'}
    subprocess.run([sys.executable, __file__, '--invalid'],
                   env=env3, check=True)

    print("test_w1_layouts: ALL PASS")


if __name__ == '__main__':
    main()
