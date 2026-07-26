"""W7: write_console smoke test - headless (QT_QPA_PLATFORM=offscreen),
no hardware, FakeProvider only.

Verifies the arming interlock (refuses to construct without
ELEVATOR_WRITE_CONSOLE_ARMED=1) and that clicking a signal button emits
a TX frame with the right bit set, then RELEASE ALL transmits the zero
frame - exercising the exact same IOManager path the running app uses.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harness import FakeProvider  # noqa: E402


def test_refuses_without_arming():
    os.environ.pop('ELEVATOR_WRITE_CONSOLE_ARMED', None)
    from hardware.io_manager import IOManager
    from tools.write_console import WriteConsole

    io = IOManager(FakeProvider())
    try:
        WriteConsole(io, source='test')
    except RuntimeError as e:
        assert 'ELEVATOR_WRITE_CONSOLE_ARMED' in str(e), e
    else:
        raise AssertionError("expected RuntimeError when unarmed")
    print("test_w7_console_smoke (refuses unarmed): PASS")


def test_toggle_and_release():
    os.environ['ELEVATOR_WRITE_CONSOLE_ARMED'] = '1'
    from PySide6.QtWidgets import QApplication
    from hardware.io_map import WriteSignal
    from hardware.io_manager import IOManager
    from tools.write_console import WriteConsole
    from config import Config

    QApplication.instance() or QApplication(sys.argv)

    p = FakeProvider()
    io = IOManager(p)
    console = WriteConsole(io, source='test')

    call3_btn = console._signal_buttons[WriteSignal.CALL_3]
    assert call3_btn.isEnabled(), "CALL_3 must have a bit in the default (mirror) layout"
    call3_btn.click()

    bit = Config.WRITE_LAYOUT[WriteSignal.CALL_3]
    assert p.tx, "clicking a signal button must emit a TX frame"
    assert p.tx[-1] & (1 << bit), "TX frame must have the CALL_3 bit set"

    console.release_btn.click()
    assert p.tx[-1] == 0, "RELEASE ALL must transmit the zero frame"

    console.close()
    print("test_w7_console_smoke (toggle + release all): PASS")


def main():
    test_refuses_without_arming()
    test_toggle_and_release()
    print("test_w7_console_smoke: ALL PASS")


if __name__ == '__main__':
    main()
