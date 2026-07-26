"""
Configuration management for Elevator HMI
Uses environment variables with sensible defaults
"""
import os
import logging
from typing import Dict

from hardware.io_map import WriteSignal, get_write_layout


class Config:
    """Application configuration from environment variables"""

    # Database configuration
    DATABASE_TYPE = os.getenv('ELEVATOR_DB_TYPE', 'null')  # 'null' or 'sqlite'
    DATABASE_PATH = os.getenv('ELEVATOR_DB_PATH', 'elevator.db')

    # Logging configuration
    LOG_LEVEL = os.getenv('ELEVATOR_LOG_LEVEL', 'INFO').upper()
    LOG_TO_FILE = os.getenv('ELEVATOR_LOG_TO_FILE', 'false').lower() == 'true'
    LOG_DIR = os.getenv('ELEVATOR_LOG_DIR', 'logs')

    # CAN bus configuration
    CAN_CHANNEL = os.getenv('ELEVATOR_CAN_CHANNEL', 'can0')
    CAN_BITRATE = int(os.getenv('ELEVATOR_CAN_BITRATE', '500000'))
    CAN_RX_ID = int(os.getenv('ELEVATOR_CAN_RX_ID', '0x100'), 16)
    CAN_TX_ID = int(os.getenv('ELEVATOR_CAN_TX_ID', '0x101'), 16)
    # Seconds without a fresh frame from the controller before the HMI stops
    # trusting its cached IO data and reports DISCONNECTED instead.
    CAN_LINK_TIMEOUT = float(os.getenv('ELEVATOR_CAN_LINK_TIMEOUT', '10.0'))

    # "Floor N Ready" with UL/DL still asserted for longer than this many
    # seconds is a leveling fault (IO list: "Floor 1..4 Ready + UL==1 or
    # DL==1 more than 15 sec -> Leveling fault").
    LEVELING_FAULT_TIMEOUT = float(os.getenv('ELEVATOR_LEVELING_FAULT_TIMEOUT', '15.0'))

    # A car that entered MOVING_UP/MOVING_DOWN this many seconds ago and
    # currently shows neither a direction bit nor a floor is considered
    # stalled mid-shaft (FAULT). Must exceed the longest single-run travel
    # time; 20s is a PLACEHOLDER - confirm the max 4-floor travel time with
    # the hardware team before relying on this default.
    MOTION_TIMEOUT = float(os.getenv('ELEVATOR_MOTION_TIMEOUT', '20.0'))

    # Door-position feedback bit. The IO list has NO door-position signal:
    # DOB is a passenger *button*, not door state, so by default DOOR_OPEN
    # is inferred from DOB being held. Once firmware allocates a spare bit
    # for real door position, set ELEVATOR_DOOR_POS_BIT to that bit index
    # to switch the DOOR_OPEN/IDLE resolution to it. Unset = DOB behavior.
    DOOR_POS_BIT = (int(os.getenv('ELEVATOR_DOOR_POS_BIT'))
                    if os.getenv('ELEVATOR_DOOR_POS_BIT') else None)

    # Seconds a DO/DC door command stays asserted on the bus before
    # IOManager.tick() clears it as a backstop (pulse semantics). The
    # confirmation-based clears remain the primary path; this stops a
    # command from latching forever when no confirmation ever arrives.
    DOOR_CMD_PULSE = float(os.getenv('ELEVATOR_DOOR_CMD_PULSE', '1.0'))

    # HMI-alive signal: when > 0, IOManager.tick() retransmits the current
    # write register every N seconds so the controller sees a fresh frame
    # at a known cadence and can run its own watchdog (a dead Pi with a
    # command bit latched is otherwise indistinguishable from a quiet one).
    # 0 disables. Ships disabled: coordinate the cadence and the
    # controller-side timeout with firmware before enabling.
    TX_HEARTBEAT = float(os.getenv('ELEVATOR_TX_HEARTBEAT', '0'))

    # STM32 wire byte order (fix-spec Q2): 'big' = current assumption,
    # MSC1 arrives in byte[7]; 'little' = firmware memcpy()s a
    # little-endian register, MSC1 arrives in byte[0] and every bit is
    # mirrored. UNCONFIRMED until the Q2 bench test in
    # docs/OPEN_QUESTIONS.md is run on first hardware contact.
    CAN_BYTE_ORDER = os.getenv('ELEVATOR_CAN_BYTE_ORDER', 'big').lower()

    # Write-bit layout (fix-spec Q3): 'mirror' (default - matches the
    # HMI's original hardcoded write positions) or 'compact' (bits 0-4,
    # the hardware notes' alternate "?" column). Anything else is a hard
    # startup error rather than a silent fallback - a typo'd layout name
    # would otherwise send car calls to the wrong wires with no warning.
    WRITE_BIT_LAYOUT = os.getenv('ELEVATOR_WRITE_BIT_LAYOUT', 'mirror').lower()
    if WRITE_BIT_LAYOUT not in ('mirror', 'compact'):
        raise RuntimeError(
            f"Invalid ELEVATOR_WRITE_BIT_LAYOUT={WRITE_BIT_LAYOUT!r} - "
            "must be 'mirror' or 'compact'")

    # The compact layout has no defined position for DOOR_CLOSE/DOOR_OPEN/
    # EMERGENCY_LIGHT (hardware/io_map.py WRITE_LAYOUT_COMPACT) until
    # firmware allocates a spare bit (5-11) for each - set these to add one.
    WR_BIT_DOOR_CLOSE = (int(os.getenv('ELEVATOR_WR_BIT_DOOR_CLOSE'))
                         if os.getenv('ELEVATOR_WR_BIT_DOOR_CLOSE') else None)
    WR_BIT_DOOR_OPEN = (int(os.getenv('ELEVATOR_WR_BIT_DOOR_OPEN'))
                        if os.getenv('ELEVATOR_WR_BIT_DOOR_OPEN') else None)
    WR_BIT_EL = (int(os.getenv('ELEVATOR_WR_BIT_EL'))
                if os.getenv('ELEVATOR_WR_BIT_EL') else None)

    # The layout actually in effect: the named layout plus any env-override
    # bits injected for signals it left undefined.
    WRITE_LAYOUT: Dict[WriteSignal, int] = get_write_layout(WRITE_BIT_LAYOUT)
    for _signal, _bit in (
        (WriteSignal.DOOR_CLOSE, WR_BIT_DOOR_CLOSE),
        (WriteSignal.DOOR_OPEN, WR_BIT_DOOR_OPEN),
        (WriteSignal.EMERGENCY_LIGHT, WR_BIT_EL),
    ):
        if _bit is not None:
            WRITE_LAYOUT[_signal] = _bit
    del _signal, _bit

    # UI configuration
    DEFAULT_THEME = os.getenv('ELEVATOR_THEME', 'roy')
    FULLSCREEN = os.getenv('ELEVATOR_FULLSCREEN', 'true').lower() == 'true'

    @classmethod
    def get_log_level(cls):
        """Convert log level string to logging constant"""
        levels = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        return levels.get(cls.LOG_LEVEL, logging.INFO)

    @classmethod
    def summary(cls):
        """Return configuration summary for logging"""
        return {
            'database_type': cls.DATABASE_TYPE,
            'can_channel': cls.CAN_CHANNEL,
            'can_bitrate': cls.CAN_BITRATE,
            'can_rx_id': hex(cls.CAN_RX_ID),
            'can_tx_id': hex(cls.CAN_TX_ID),
            'log_level': cls.LOG_LEVEL,
            'default_theme': cls.DEFAULT_THEME
        }
