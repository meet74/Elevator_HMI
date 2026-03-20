import struct


STX = 0x02
ETX = 0x03




def encode(cmd, val):
    body = struct.pack("BB", cmd, val)
    crc = (cmd + val) & 0xFF
    return struct.pack("B", STX) + body + struct.pack("BB", crc, ETX)