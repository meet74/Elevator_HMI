"""
IO Map - 32-bit IO register definitions for Elevator Controller

Each bit in the 32-bit register maps to a specific IO signal.
Types: RD (read from field), WR (write from HMI), RD/WR (bidirectional)
"""
from enum import IntEnum


class IOBit(IntEnum):
    """Bit positions for all 32 IO signals (0-indexed)"""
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
    REF = 12       # Reference (RD)
    EL = 13        # Emergency Light (RD/WR)
    SPARE1 = 14    # Spare 1 (RD/WR)
    SPARE2 = 15    # Spare 2 (RD/WR)
    C1 = 16        # Car Call Floor 1 (WR)
    C2 = 17        # Car Call Floor 2 (WR)
    C3 = 18        # Car Call Floor 3 (WR)
    C4 = 19        # Car Call Floor 4 (WR)
    BZ = 20        # Buzzer (WR)
    DOB = 21       # Door Open Button (RD)
    TLC = 22       # Top Landing Circuit (RD)
    LT = 23        # Lower Terminal (RD)
    UT = 24        # Upper Terminal (RD)
    SPARE3 = 25    # Spare 3 (RD/WR)
    SPARE4 = 26    # Spare 4 (RD/WR)
    SPARE5 = 27    # Spare 5 (RD/WR)
    SPARE6 = 28    # Spare 6 (RD/WR)
    ALN_110V = 29  # Alarm Normal 110V (RD)
    ALI_110V = 30  # Alarm Indication 110V (RD)
    SPARE7 = 31    # Spare 7 (RD/WR)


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
    IOBit.REF:      ('REF',      IOType.RD,    'Reference'),
    IOBit.EL:       ('EL',       IOType.RD_WR, 'Emergency Light'),
    IOBit.SPARE1:   ('SPARE-1',  IOType.RD_WR, 'Spare 1'),
    IOBit.SPARE2:   ('SPARE-2',  IOType.RD_WR, 'Spare 2'),
    IOBit.C1:       ('1C',       IOType.WR,    'Car Call Floor 1'),
    IOBit.C2:       ('2C',       IOType.WR,    'Car Call Floor 2'),
    IOBit.C3:       ('3C',       IOType.WR,    'Car Call Floor 3'),
    IOBit.C4:       ('4C',       IOType.WR,    'Car Call Floor 4'),
    IOBit.BZ:       ('BZ',       IOType.WR,    'Buzzer'),
    IOBit.DOB:      ('DOB',      IOType.RD,    'Door Open Button'),
    IOBit.TLC:      ('TLC',      IOType.RD,    'Top Landing Circuit'),
    IOBit.LT:       ('LT',       IOType.RD,    'Lower Terminal'),
    IOBit.UT:       ('UT',       IOType.RD,    'Upper Terminal'),
    IOBit.SPARE3:   ('SPARE-3',  IOType.RD_WR, 'Spare 3'),
    IOBit.SPARE4:   ('SPARE-4',  IOType.RD_WR, 'Spare 4'),
    IOBit.SPARE5:   ('SPARE-5',  IOType.RD_WR, 'Spare 5'),
    IOBit.SPARE6:   ('SPARE-6',  IOType.RD_WR, 'Spare 6'),
    IOBit.ALN_110V: ('ALN(110V)',IOType.RD,    'Alarm Normal 110V'),
    IOBit.ALI_110V: ('ALI(110V)',IOType.RD,    'Alarm Indication 110V'),
    IOBit.SPARE7:   ('SPARE-7',  IOType.RD_WR, 'Spare 7'),
}

# Safety bits: ALL must be 1 for READY status
# IO 1(MSC1), 2(MSC), 3(GC1), 4(GC), 23(TLC), 24(LT), 25(UT)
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

# IO groups for UI display
IO_GROUPS = {
    'Safety': [IOBit.MSC1, IOBit.MSC, IOBit.GC1, IOBit.GC, IOBit.TLC, IOBit.LT, IOBit.UT],
    'Position': [IOBit.DZ, IOBit.P1, IOBit.P2, IOBit.P3, IOBit.P4],
    'Direction': [IOBit.UL, IOBit.DL],
    'Power': [IOBit.SUP_24V, IOBit.REF, IOBit.ALN_110V, IOBit.ALI_110V],
    'Control': [IOBit.EL, IOBit.DOB, IOBit.BZ],
    'Car Calls': [IOBit.C1, IOBit.C2, IOBit.C3, IOBit.C4],
}
