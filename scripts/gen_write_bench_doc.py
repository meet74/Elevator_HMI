#!/usr/bin/env python3
"""Generate docs/write_bench.md from hardware/io_map.py.

Write-side bench guide (fix-spec W8): expected byte values for every
WriteSignal under both candidate write-bit layouts (fix-spec Q3) and
both candidate byte orders (fix-spec Q2), computed from the same layout
maps and struct packing the app itself uses - no hand-computed bytes.

Usage:  python3 scripts/gen_write_bench_doc.py
"""
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from hardware.io_map import (  # noqa: E402
    WriteSignal, WRITE_SIGNAL_NAMES, WRITE_LAYOUT_MIRROR, WRITE_LAYOUT_COMPACT,
)

_REGISTER_MASK = 0xFFFFFFFFFF
_LAYOUTS = [('mirror', WRITE_LAYOUT_MIRROR), ('compact', WRITE_LAYOUT_COMPACT)]
_BYTE_ORDERS = [('big', '>Q'), ('little', '<Q')]

HEADER = """\
# Elevator write-side bench guide — fix-spec Q3

Generated from `hardware/io_map.py` by `scripts/gen_write_bench_doc.py`.
Do **not** edit by hand — regenerate with:

    python3 scripts/gen_write_bench_doc.py

## Wiring

Same physical bus as the read bench (see `docs/OPEN_QUESTIONS.md` Q1/Q2
bench tests and `tools/read_console.py`): the Pi's CAN HAT and the
controller's CAN transceiver on one bus, terminated at both ends.

Put Cangaroo (or `candump can0`) in **RECEIVE mode watching ID 0x101**
(the HMI → controller TX id — `ELEVATOR_CAN_TX_ID`, configurable, but
0x101 is the default and what `run_can.sh` sets). The HMI is the
transmitter for this bench; nothing needs to originate from Cangaroo.

## Procedure

1. Run the write console on the Pi, one write-bit layout at a time:

       ELEVATOR_WRITE_CONSOLE_ARMED=1 ELEVATOR_WRITE_BIT_LAYOUT=mirror \\
           python3 tools/write_console.py

2. Click one `WriteSignal` button at a time (buttons with no bit in the
   active layout are disabled). Watch which byte changes in Cangaroo's
   trace for ID 0x101.
3. Compare the byte Cangaroo shows against the expected-bytes table
   below, for the layout and byte order currently configured
   (`ELEVATOR_CAN_BYTE_ORDER`, default `big`).
4. Click RELEASE ALL between signals so each frame isolates one bit.
5. Repeat with `ELEVATOR_WRITE_BIT_LAYOUT=compact`.

## Decision procedure

Whichever layout makes Cangaroo's byte match what firmware confirms it
reads for each signal gets written into `docs/OPEN_QUESTIONS.md` Q3 as
**CONFIRMED**, and `ELEVATOR_WRITE_BIT_LAYOUT` is set accordingly in
`run_can.sh`.

## Reference values (sanity-check the generator, big-endian)

- mirror `1C-4C/BUZ` sit at bits 24-28, so **mirror CALL_3** (bit 26) →
  `00 00 00 00 04 00 00 00`
- compact `1C-4C/BUZ` sit at bits 0-4, so **compact CALL_3** (bit 2) →
  `00 00 00 00 00 00 00 04`

Same `0x04` value, different byte - this is exactly what makes the bench
read-off trivial: whichever byte position lights up with `04` tells you
the layout immediately, no bit-level counting required.

## Expected-bytes table

"""


def _hex_bytes(value: int, fmt: str) -> str:
    packed = struct.pack(fmt, value & _REGISTER_MASK)
    return ' '.join(f'{b:02X}' for b in packed)


def main():
    lines = [HEADER]
    for layout_name, layout in _LAYOUTS:
        lines.append(f"### Layout: `{layout_name}`\n\n")
        for order_name, fmt in _BYTE_ORDERS:
            lines.append(
                f"**Byte order: `{order_name}`** "
                f"(`ELEVATOR_CAN_BYTE_ORDER={order_name}`)\n\n")
            lines.append("| Signal | Bit | Value | Bytes |\n")
            lines.append("|---|---:|---|---|\n")
            for signal in WriteSignal:
                name = WRITE_SIGNAL_NAMES[signal]
                bit = layout.get(signal)
                if bit is None:
                    lines.append(f"| {name} | -- | -- | no bit in this layout |\n")
                    continue
                value = 1 << bit
                hexb = _hex_bytes(value, fmt)
                lines.append(f"| {name} | {bit} | 0x{value:010X} | `{hexb}` |\n")
            lines.append("\n")

    out = REPO / 'docs' / 'write_bench.md'
    out.parent.mkdir(exist_ok=True)
    out.write_text(''.join(lines))
    print(f"wrote {out}")

    # Sanity-check the reference values quoted in the doc header - if
    # these ever fail, the doc header text above must be updated too.
    mirror_call3 = _hex_bytes(1 << WRITE_LAYOUT_MIRROR[WriteSignal.CALL_3], '>Q')
    compact_call3 = _hex_bytes(1 << WRITE_LAYOUT_COMPACT[WriteSignal.CALL_3], '>Q')
    assert mirror_call3 == "00 00 00 00 04 00 00 00", mirror_call3
    assert compact_call3 == "00 00 00 00 00 00 00 04", compact_call3


if __name__ == '__main__':
    main()
