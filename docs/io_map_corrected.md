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
| 0 | MSC1 | RD | Main Safety Circuit 1 |
| 1 | MSC | RD | Main Safety Circuit |
| 2 | GC1 | RD | Governor Circuit 1 |
| 3 | GC | RD | Governor Circuit |
| 4 | DZ | RD | Door Zone |
| 5 | UL | RD | Up Limit / Going Up |
| 6 | DL | RD | Down Limit / Going Down |
| 7 | P1 | RD | Position Floor 1 |
| 8 | P2 | RD | Position Floor 2 |
| 9 | P3 | RD | Position Floor 3 |
| 10 | P4 | RD | Position Floor 4 |
| 11 | SUP(24V) | RD | Supply 24V |
| 12 | TLC | RD | Top Landing Circuit |
| 13 | DOB | RD | Door Open Button |
| 14 | REF | RD | Reference |
| 15 | LT | RD | Lower Terminal Limit |
| 16 | UT | RD | Upper Terminal Limit |
| 17 | ALN | RD | Alarm Normal |
| 18 | AL1 | RD | Alarm 1 |
| 19 | EL | RD/WR | Emergency Light |
| 20 | DC | RD/WR | Door Close Command |
| 21 | DO | RD/WR | Door Open Command |
| 22 | SPARE-22 | RD/WR | Spare |
| 23 | SPARE-23 | RD/WR | Spare |
| 24 | 1C | WR | Car Call Floor 1 |
| 25 | 2C | WR | Car Call Floor 2 |
| 26 | 3C | WR | Car Call Floor 3 |
| 27 | 4C | WR | Car Call Floor 4 |
| 28 | BUZ | WR | Buzzer |
| 29 | SPARE-29 | RD/WR | Spare |
| 30 | SPARE-30 | RD/WR | Spare |
| 31 | SPARE-31 | RD/WR | Spare |
| 32 | SPARE-32 | RD/WR | Spare |
| 33 | SPARE-33 | RD/WR | Spare |
| 34 | SPARE-34 | RD/WR | Spare |
| 35 | SPARE-35 | RD/WR | Spare |

## Full decode table (`format_io_table`, register value 0)

```
  BIT  NAME       MASK       HEX                      BINARY                                       VALUE
    0  MSC1       (1<<0 )  0x00 0000 0001             0b0000 0000 0000 0000 0000 0000 0000 0000 0001 0
    1  MSC        (1<<1 )  0x00 0000 0002             0b0000 0000 0000 0000 0000 0000 0000 0000 0010 0
    2  GC1        (1<<2 )  0x00 0000 0004             0b0000 0000 0000 0000 0000 0000 0000 0000 0100 0
    3  GC         (1<<3 )  0x00 0000 0008             0b0000 0000 0000 0000 0000 0000 0000 0000 1000 0
    4  DZ         (1<<4 )  0x00 0000 0010             0b0000 0000 0000 0000 0000 0000 0000 0001 0000 0
    5  UL         (1<<5 )  0x00 0000 0020             0b0000 0000 0000 0000 0000 0000 0000 0010 0000 0
    6  DL         (1<<6 )  0x00 0000 0040             0b0000 0000 0000 0000 0000 0000 0000 0100 0000 0
    7  P1         (1<<7 )  0x00 0000 0080             0b0000 0000 0000 0000 0000 0000 0000 1000 0000 0
    8  P2         (1<<8 )  0x00 0000 0100             0b0000 0000 0000 0000 0000 0000 0001 0000 0000 0
    9  P3         (1<<9 )  0x00 0000 0200             0b0000 0000 0000 0000 0000 0000 0010 0000 0000 0
   10  P4         (1<<10)  0x00 0000 0400             0b0000 0000 0000 0000 0000 0000 0100 0000 0000 0
   11  SUP(24V)   (1<<11)  0x00 0000 0800             0b0000 0000 0000 0000 0000 0000 1000 0000 0000 0
   12  TLC        (1<<12)  0x00 0000 1000             0b0000 0000 0000 0000 0000 0001 0000 0000 0000 0
   13  DOB        (1<<13)  0x00 0000 2000             0b0000 0000 0000 0000 0000 0010 0000 0000 0000 0
   14  REF        (1<<14)  0x00 0000 4000             0b0000 0000 0000 0000 0000 0100 0000 0000 0000 0
   15  LT         (1<<15)  0x00 0000 8000             0b0000 0000 0000 0000 0000 1000 0000 0000 0000 0
   16  UT         (1<<16)  0x00 0001 0000             0b0000 0000 0000 0000 0001 0000 0000 0000 0000 0
   17  ALN        (1<<17)  0x00 0002 0000             0b0000 0000 0000 0000 0010 0000 0000 0000 0000 0
   18  AL1        (1<<18)  0x00 0004 0000             0b0000 0000 0000 0000 0100 0000 0000 0000 0000 0
   19  EL         (1<<19)  0x00 0008 0000             0b0000 0000 0000 0000 1000 0000 0000 0000 0000 0
   20  DC         (1<<20)  0x00 0010 0000             0b0000 0000 0000 0001 0000 0000 0000 0000 0000 0
   21  DO         (1<<21)  0x00 0020 0000             0b0000 0000 0000 0010 0000 0000 0000 0000 0000 0
   22  SPARE-22   (1<<22)  0x00 0040 0000             0b0000 0000 0000 0100 0000 0000 0000 0000 0000 0
   23  SPARE-23   (1<<23)  0x00 0080 0000             0b0000 0000 0000 1000 0000 0000 0000 0000 0000 0
   24  1C         (1<<24)  0x00 0100 0000             0b0000 0000 0001 0000 0000 0000 0000 0000 0000 0
   25  2C         (1<<25)  0x00 0200 0000             0b0000 0000 0010 0000 0000 0000 0000 0000 0000 0
   26  3C         (1<<26)  0x00 0400 0000             0b0000 0000 0100 0000 0000 0000 0000 0000 0000 0
   27  4C         (1<<27)  0x00 0800 0000             0b0000 0000 1000 0000 0000 0000 0000 0000 0000 0
   28  BUZ        (1<<28)  0x00 1000 0000             0b0000 0001 0000 0000 0000 0000 0000 0000 0000 0
   29  SPARE-29   (1<<29)  0x00 2000 0000             0b0000 0010 0000 0000 0000 0000 0000 0000 0000 0
   30  SPARE-30   (1<<30)  0x00 4000 0000             0b0000 0100 0000 0000 0000 0000 0000 0000 0000 0
   31  SPARE-31   (1<<31)  0x00 8000 0000             0b0000 1000 0000 0000 0000 0000 0000 0000 0000 0
   32  SPARE-32   (1<<32)  0x01 0000 0000             0b0001 0000 0000 0000 0000 0000 0000 0000 0000 0
   33  SPARE-33   (1<<33)  0x02 0000 0000             0b0010 0000 0000 0000 0000 0000 0000 0000 0000 0
   34  SPARE-34   (1<<34)  0x04 0000 0000             0b0100 0000 0000 0000 0000 0000 0000 0000 0000 0
   35  SPARE-35   (1<<35)  0x08 0000 0000             0b1000 0000 0000 0000 0000 0000 0000 0000 0000 0
```
