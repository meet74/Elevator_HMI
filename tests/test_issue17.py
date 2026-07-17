"""Issue 17: optional TX heartbeat (HMI-alive signal).

Default (ELEVATOR_TX_HEARTBEAT unset = 0): disabled - idle ticks send
nothing. Enabled (subprocess with the env set): tick() retransmits the
current write register every N seconds.
"""
import os
import subprocess
import sys
import time


def run_default_disabled():
    from harness import IOBit, make, run_happy_path

    p, io, sm = make()
    io.request_car_call(2)
    n = len(p.tx)
    time.sleep(0.15)
    for _ in range(5):
        io.tick()
    assert len(p.tx) == n, "heartbeat disabled: idle ticks must not TX"

    run_happy_path()
    print("test_issue17 (disabled by default): PASS")


def run_enabled():
    from harness import Config, IOBit, make
    assert Config.TX_HEARTBEAT == 0.1, Config.TX_HEARTBEAT

    p, io, sm = make()
    io.request_car_call(4)
    reg = p.tx[-1]
    n = len(p.tx)

    io.tick()  # interval not yet elapsed: nothing
    assert len(p.tx) == n

    time.sleep(0.15)
    io.tick()
    assert len(p.tx) == n + 1, "heartbeat must retransmit after interval"
    assert p.tx[-1] == reg, "heartbeat frame must equal the write register"

    io.tick()  # interval reset by the retransmit: nothing again
    assert len(p.tx) == n + 1
    print("test_issue17 (enabled, 0.1s): PASS")


def main():
    if '--enabled' in sys.argv:
        run_enabled()
        return
    assert 'ELEVATOR_TX_HEARTBEAT' not in os.environ, \
        "run the default case with ELEVATOR_TX_HEARTBEAT unset"
    run_default_disabled()
    env = {**os.environ, 'ELEVATOR_TX_HEARTBEAT': '0.1'}
    subprocess.run([sys.executable, __file__, '--enabled'],
                   env=env, check=True)
    print("test_issue17: ALL PASS")


if __name__ == '__main__':
    main()
