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

       ELEVATOR_WRITE_CONSOLE_ARMED=1 ELEVATOR_WRITE_BIT_LAYOUT=mirror \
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

### Layout: `mirror`

**Byte order: `big`** (`ELEVATOR_CAN_BYTE_ORDER=big`)

| Signal | Bit | Value | Bytes |
|---|---:|---|---|
| 1C | 24 | 0x0001000000 | `00 00 00 00 01 00 00 00` |
| 2C | 25 | 0x0002000000 | `00 00 00 00 02 00 00 00` |
| 3C | 26 | 0x0004000000 | `00 00 00 00 04 00 00 00` |
| 4C | 27 | 0x0008000000 | `00 00 00 00 08 00 00 00` |
| BUZ | 28 | 0x0010000000 | `00 00 00 00 10 00 00 00` |
| DC | 20 | 0x0000100000 | `00 00 00 00 00 10 00 00` |
| DO | 21 | 0x0000200000 | `00 00 00 00 00 20 00 00` |
| EL | 19 | 0x0000080000 | `00 00 00 00 00 08 00 00` |

**Byte order: `little`** (`ELEVATOR_CAN_BYTE_ORDER=little`)

| Signal | Bit | Value | Bytes |
|---|---:|---|---|
| 1C | 24 | 0x0001000000 | `00 00 00 01 00 00 00 00` |
| 2C | 25 | 0x0002000000 | `00 00 00 02 00 00 00 00` |
| 3C | 26 | 0x0004000000 | `00 00 00 04 00 00 00 00` |
| 4C | 27 | 0x0008000000 | `00 00 00 08 00 00 00 00` |
| BUZ | 28 | 0x0010000000 | `00 00 00 10 00 00 00 00` |
| DC | 20 | 0x0000100000 | `00 00 10 00 00 00 00 00` |
| DO | 21 | 0x0000200000 | `00 00 20 00 00 00 00 00` |
| EL | 19 | 0x0000080000 | `00 00 08 00 00 00 00 00` |

### Layout: `compact`

**Byte order: `big`** (`ELEVATOR_CAN_BYTE_ORDER=big`)

| Signal | Bit | Value | Bytes |
|---|---:|---|---|
| 1C | 0 | 0x0000000001 | `00 00 00 00 00 00 00 01` |
| 2C | 1 | 0x0000000002 | `00 00 00 00 00 00 00 02` |
| 3C | 2 | 0x0000000004 | `00 00 00 00 00 00 00 04` |
| 4C | 3 | 0x0000000008 | `00 00 00 00 00 00 00 08` |
| BUZ | 4 | 0x0000000010 | `00 00 00 00 00 00 00 10` |
| DC | -- | -- | no bit in this layout |
| DO | -- | -- | no bit in this layout |
| EL | -- | -- | no bit in this layout |

**Byte order: `little`** (`ELEVATOR_CAN_BYTE_ORDER=little`)

| Signal | Bit | Value | Bytes |
|---|---:|---|---|
| 1C | 0 | 0x0000000001 | `01 00 00 00 00 00 00 00` |
| 2C | 1 | 0x0000000002 | `02 00 00 00 00 00 00 00` |
| 3C | 2 | 0x0000000004 | `04 00 00 00 00 00 00 00` |
| 4C | 3 | 0x0000000008 | `08 00 00 00 00 00 00 00` |
| BUZ | 4 | 0x0000000010 | `10 00 00 00 00 00 00 00` |
| DC | -- | -- | no bit in this layout |
| DO | -- | -- | no bit in this layout |
| EL | -- | -- | no bit in this layout |

