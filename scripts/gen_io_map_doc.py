#!/usr/bin/env python3
"""Generate docs/io_map_corrected.md from hardware/io_map.py.

The original IO list txt has clerical errors (see the doc header this
script emits). hardware/io_map.py follows the document's bit-shift
column, which is self-consistent - this script renders that one
authoritative map so firmware and HMI share a single artifact.

Usage:  python3 scripts/gen_io_map_doc.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from hardware.io_map import IO_INFO, format_io_table  # noqa: E402

HEADER = """\
# Elevator IO Register Map — corrected authoritative copy

Generated from `hardware/io_map.py` by `scripts/gen_io_map_doc.py`.
Do **not** edit by hand — regenerate with:

    python3 scripts/gen_io_map_doc.py

## Known errors in the original IO list document

The HMI code follows the **bit-shift column** of the original IO list,
which is self-consistent. The other columns of that document contain
clerical errors, corrected by this file:

1. Index 22 is listed twice (once as SPARE-3 and once as SPARE-4),
   shifting every subsequent row's numbering.
2. The IO-num column is off by one from `1C` onward: `1C` is shown as
   IO num 23 but is defined as `1<<24`.
3. `(1<<32)` is labeled as IO 31.

Additionally, `DC` (bit 20) and `DO` (bit 21) are HMI additions borrowed
from spares and are **pending firmware confirmation** (fix-spec Q3), as
are the write positions of `1C`-`4C`/`BUZ` (bits 24-28).

## Register layout

- Bits 0-35 of the register travel in the low 5 bytes (40 bits) of an
  8-byte CAN frame — see `hardware/can_provider.py` for the wire format
  and byte order.
- RX id 0x100 (controller → HMI status), TX id 0x101 (HMI → controller
  commands); both configurable via `ELEVATOR_CAN_RX_ID`/`_TX_ID`.

## Bit assignments

| Bit | Name | Type | Description |
|----:|------|------|-------------|
"""


def main():
    lines = [HEADER]
    for bit in sorted(IO_INFO):
        name, iotype, desc = IO_INFO[bit]
        lines.append(f"| {int(bit)} | {name} | {iotype} | {desc} |\n")

    lines.append(
        "\n## Full decode table (`format_io_table`, register value 0)\n\n"
        "```\n" + format_io_table(0) + "\n```\n"
    )

    out = REPO / 'docs' / 'io_map_corrected.md'
    out.parent.mkdir(exist_ok=True)
    out.write_text(''.join(lines))
    print(f"wrote {out}")


if __name__ == '__main__':
    main()
