"""
IO Map - IO register definitions for Elevator Controller

Bit positions below (0-35) are the authoritative map handed down by the
hardware team / project owner, not the earlier placeholder guesses. The
register is carried over CAN as the low 5 bytes (40 bits) of an 8-byte
frame - see hardware/can_provider.py for the wire format.

Each bit in the register maps to a specific IO signal.
Types: RD (read from field), WR (write from HMI), RD/WR (bidirectional)
"""
from enum import IntEnum


class IOBit(IntEnum):
    """Bit positions for all IO signals (0-indexed)"""
    MSC1 = 0       # Main Safety Circuit 1 (RD)
    MSC = 1        # Main Safety Circuit (RD)
    GC1 = 2        # Governor Circuit 1 (RD)
    GC = 3         # Governor Circuit (RD)
    DZ = 4         # Door Zone (RD)
    UL = 5         # Up Limit / Going Up (RD)
    DL = 6         # Down Limit / Going Down (RD)
    P1 = 7         # Position Floor 1 (RD)
    P2 = 8         # Position Floor 2 (RD)
    P3 = 9         # Position Floor 3 (RD)
    P4 = 10        # Position Floor 4 (RD)
    SUP_24V = 11   # Supply 24V (RD)
    TLC = 12       # Top Landing Circuit (RD)
    DOB = 13       # Door Open Button (RD)
    REF = 14       # Reference (RD)
    LT = 15        # Lower Terminal Limit (RD)
    UT = 16        # Upper Terminal Limit (RD)
    ALN = 17       # Alarm Normal (RD)
    AL1 = 18       # Alarm 1 (RD)
    EL = 19        # Emergency Light (RD/WR)
    DC = 20        # Door Close command, HMI -> Controller (RD/WR) [not in hardware IO list - borrowed from SPARE-1, pending firmware confirmation]
    DO = 21        # Door Open command, HMI -> Controller (RD/WR) [not in hardware IO list - borrowed from SPARE-2, pending firmware confirmation]
    SPARE_22 = 22  # Spare (RD/WR)
    SPARE_23 = 23  # Spare (RD/WR)
    C1 = 24        # Car Call Floor 1 (WR)
    C2 = 25        # Car Call Floor 2 (WR)
    C3 = 26        # Car Call Floor 3 (WR)
    C4 = 27        # Car Call Floor 4 (WR)
    BZ = 28        # Buzzer (WR)
    SPARE_29 = 29  # Spare (RD/WR)
    SPARE_30 = 30  # Spare (RD/WR)
    SPARE_31 = 31  # Spare (RD/WR)
    SPARE_32 = 32  # Spare (RD/WR)
    SPARE_33 = 33  # Spare (RD/WR)
    SPARE_34 = 34  # Spare (RD/WR)
    SPARE_35 = 35  # Spare (RD/WR)


class IOType:
    """IO signal types"""
    RD = 'RD'
    WR = 'WR'
    RD_WR = 'RD/WR'


# IO metadata: bit -> (name, type, description)
IO_INFO = {
    IOBit.MSC1:     ('MSC1',     IOType.RD,    'Main Safety Circuit 1'),
    IOBit.MSC:      ('MSC',      IOType.RD,    'Main Safety Circuit'),
    IOBit.GC1:      ('GC1',      IOType.RD,    'Governor Circuit 1'),
    IOBit.GC:       ('GC',       IOType.RD,    'Governor Circuit'),
    IOBit.DZ:       ('DZ',       IOType.RD,    'Door Zone'),
    IOBit.UL:       ('UL',       IOType.RD,    'Up Limit / Going Up'),
    IOBit.DL:       ('DL',       IOType.RD,    'Down Limit / Going Down'),
    IOBit.P1:       ('P1',       IOType.RD,    'Position Floor 1'),
    IOBit.P2:       ('P2',       IOType.RD,    'Position Floor 2'),
    IOBit.P3:       ('P3',       IOType.RD,    'Position Floor 3'),
    IOBit.P4:       ('P4',       IOType.RD,    'Position Floor 4'),
    IOBit.SUP_24V:  ('SUP(24V)', IOType.RD,    'Supply 24V'),
    IOBit.TLC:      ('TLC',      IOType.RD,    'Top Landing Circuit'),
    IOBit.DOB:      ('DOB',      IOType.RD,    'Door Open Button'),
    IOBit.REF:      ('REF',      IOType.RD,    'Reference'),
    IOBit.LT:       ('LT',       IOType.RD,    'Lower Terminal Limit'),
    IOBit.UT:       ('UT',       IOType.RD,    'Upper Terminal Limit'),
    IOBit.ALN:      ('ALN',      IOType.RD,    'Alarm Normal'),
    IOBit.AL1:      ('AL1',      IOType.RD,    'Alarm 1'),
    IOBit.EL:       ('EL',       IOType.RD_WR, 'Emergency Light'),
    IOBit.DC:       ('DC',       IOType.RD_WR, 'Door Close Command'),
    IOBit.DO:       ('DO',       IOType.RD_WR, 'Door Open Command'),
    IOBit.SPARE_22: ('SPARE-22', IOType.RD_WR, 'Spare'),
    IOBit.SPARE_23: ('SPARE-23', IOType.RD_WR, 'Spare'),
    IOBit.C1:       ('1C',       IOType.WR,    'Car Call Floor 1'),
    IOBit.C2:       ('2C',       IOType.WR,    'Car Call Floor 2'),
    IOBit.C3:       ('3C',       IOType.WR,    'Car Call Floor 3'),
    IOBit.C4:       ('4C',       IOType.WR,    'Car Call Floor 4'),
    IOBit.BZ:       ('BUZ',      IOType.WR,    'Buzzer'),
    IOBit.SPARE_29: ('SPARE-29', IOType.RD_WR, 'Spare'),
    IOBit.SPARE_30: ('SPARE-30', IOType.RD_WR, 'Spare'),
    IOBit.SPARE_31: ('SPARE-31', IOType.RD_WR, 'Spare'),
    IOBit.SPARE_32: ('SPARE-32', IOType.RD_WR, 'Spare'),
    IOBit.SPARE_33: ('SPARE-33', IOType.RD_WR, 'Spare'),
    IOBit.SPARE_34: ('SPARE-34', IOType.RD_WR, 'Spare'),
    IOBit.SPARE_35: ('SPARE-35', IOType.RD_WR, 'Spare'),
}

# Safety bits: ALL must be 1 for READY status
# MSC1, MSC, GC1, GC, TLC, LT, UT
SAFETY_BITS = [IOBit.MSC1, IOBit.MSC, IOBit.GC1, IOBit.GC, IOBit.TLC, IOBit.LT, IOBit.UT]

# Floor position bits: DZ must be 1, then check P1-P4
FLOOR_BITS = {
    1: IOBit.P1,
    2: IOBit.P2,
    3: IOBit.P3,
    4: IOBit.P4,
}

# Car call write bits (HMI → Controller)
CAR_CALL_BITS = {
    1: IOBit.C1,
    2: IOBit.C2,
    3: IOBit.C3,
    4: IOBit.C4,
}

# All RD-type bits (for green/red light display)
RD_BITS = [bit for bit, info in IO_INFO.items() if info[1] in (IOType.RD, IOType.RD_WR)]

def _grouped(digits: str, group: int) -> str:
    """Insert a space every `group` characters, right-aligned (e.g. hex/binary nibble grouping)."""
    rev = digits[::-1]
    return ' '.join(rev[i:i + group] for i in range(0, len(rev), group))[::-1]


def format_io_table(value: int) -> str:
    """Render the full 36-bit IO register as one row per bit: index, name,
    shift expression, mask in hex/binary, and the live 0/1 value read out of
    `value` - e.g. for logging exactly what a CAN frame decoded to, bit by
    bit, in the same style as the hardware team's cangaroo bit-map reference.
    """
    header = f"  {'BIT':>3}  {'NAME':<10} {'MASK':<9}  {'HEX':<24} {'BINARY':<44} VALUE"
    rows = [header]
    for bit in sorted(IO_INFO):
        name, iotype, _desc = IO_INFO[bit]
        mask = 1 << bit
        bit_value = (value >> bit) & 1
        hex_str = _grouped(f'{mask:010X}', 4)
        bin_str = _grouped(f'{mask:036b}', 4)
        rows.append(
            f"  {bit:>3}  {name:<10} (1<<{bit:<2})  0x{hex_str:<24} 0b{bin_str:<44} {bit_value}"
        )
    return '\n'.join(rows)


# IO groups for UI display
IO_GROUPS = {
    'Safety': [IOBit.MSC1, IOBit.MSC, IOBit.GC1, IOBit.GC, IOBit.TLC, IOBit.LT, IOBit.UT],
    'Position': [IOBit.DZ, IOBit.P1, IOBit.P2, IOBit.P3, IOBit.P4],
    'Direction': [IOBit.UL, IOBit.DL],
    'Power': [IOBit.SUP_24V, IOBit.REF, IOBit.ALN, IOBit.AL1],
    'Control': [IOBit.EL, IOBit.DOB, IOBit.BZ, IOBit.DC, IOBit.DO],
    'Car Calls': [IOBit.C1, IOBit.C2, IOBit.C3, IOBit.C4],
}
