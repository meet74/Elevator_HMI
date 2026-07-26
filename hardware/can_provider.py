"""
CAN Provider - SocketCAN backend for Raspberry Pi (MCP2515 HAT)

Replaces DummyProvider when running on real hardware.
The IO register (bits 0-35, see hardware/io_map.py) is packed into the
low 5 bytes of an 8-byte CAN frame, big-endian: byte[3] holds bits 32-39
(top nibble unused), ... byte[7] holds bits 0-7 (LSB, contains MSC1).
Bytes 0-2 are always 0x00. Reading/writing the whole frame as one
big-endian 64-bit integer handles this in one step, since the unused
leading bytes just contribute zero.

CAN IDs (configurable via env vars):
  RX_ID (0x100): frames FROM the elevator controller → Pi reads status
  TX_ID (0x101): frames TO the elevator controller → Pi sends commands
"""
import struct
import threading
import time
from config import Config
from core.logging_config import get_logger
from hardware.io_map import IO_INFO, format_io_table

logger = get_logger('can_provider')

# Register uses bits 0-35, carried in the low 5 bytes (40 bits) of the frame.
_REGISTER_MASK = 0xFFFFFFFFFF


class CANProvider:
    def __init__(self, channel: str = 'can0', bitrate: int = 500000,
                 rx_id: int = 0x100, tx_id: int = 0x101):
        try:
            import can
            self._can = can
        except ImportError:
            raise RuntimeError(
                "python-can not installed. Run: pip install python-can"
            )

        self._rx_id = rx_id
        self._tx_id = tx_id
        # Q2 (fix-spec): the frame byte order is UNCONFIRMED against
        # firmware. 'big' keeps the historical assumption (MSC1 in
        # byte[7]); 'little' handles an STM32 memcpy of a little-endian
        # register (MSC1 in byte[0]). Applies to both RX decode and TX
        # pack so the two stay consistent.
        if Config.CAN_BYTE_ORDER not in ('big', 'little'):
            logger.error("Invalid ELEVATOR_CAN_BYTE_ORDER=%r - falling back to 'big'",
                         Config.CAN_BYTE_ORDER)
        self._byte_fmt = '<Q' if Config.CAN_BYTE_ORDER == 'little' else '>Q'
        logger.warning(
            "CAN byte order '%s' (ELEVATOR_CAN_BYTE_ORDER) is UNCONFIRMED "
            "against firmware - run the Q2 bench test in docs/OPEN_QUESTIONS.md "
            "on first hardware contact",
            'little' if self._byte_fmt == '<Q' else 'big')
        self._rx_data: int = 0
        self._lock = threading.Lock()
        self._running = True
        # TX health (fix-spec W5): consecutive write() failures (after
        # the one retry each) since the last success. tx_healthy() trips
        # at 3, so a single glitch never disconnects the HMI. _last_tx_ok
        # tracks only the most recent write, for tooling/logging.
        self._tx_fail_count = 0
        self._last_tx_ok = True
        # Seeded with the open time (not 0.0) so last_rx_age() ramps up from
        # here rather than reporting inf until the first frame ever arrives -
        # that gave CAN_LINK_TIMEOUT no chance to act as a startup grace
        # period, since inf > any finite timeout is true on the very first check.
        self._last_rx = time.time()

        self._bus = self._can.interface.Bus(
            channel=channel,
            interface='socketcan',
            bitrate=bitrate,
        )
        logger.info("CAN bus opened: channel=%s bitrate=%d rx_id=0x%X tx_id=0x%X",
                    channel, bitrate, rx_id, tx_id)

        self._rx_thread = threading.Thread(target=self._rx_loop, daemon=True, name='can-rx')
        self._rx_thread.start()

    def _rx_loop(self):
        _prev_value = None
        while self._running:
            try:
                msg = self._bus.recv(timeout=1.0)
                if msg is None:
                    continue

                hex_bytes = ' '.join(f'{b:02X}' for b in msg.data)
                logger.debug("CAN RX  id=0x%03X  dlc=%d  data=[%s]",
                             msg.arbitration_id, msg.dlc, hex_bytes)

                if msg.arbitration_id != self._rx_id or len(msg.data) < 8:
                    # DEBUG, not INFO: on a shared bus every unrelated
                    # node's traffic lands here and would flood the log.
                    logger.debug("CAN RX  UNKNOWN id=0x%03X  data=[%s]",
                                 msg.arbitration_id, hex_bytes)
                    continue

                value = struct.unpack_from(self._byte_fmt, msg.data)[0] & _REGISTER_MASK
                with self._lock:
                    self._rx_data = value
                    self._last_rx = time.time()

                if value != _prev_value:
                    _prev_value = value
                    active = [info[0] for bit, info in IO_INFO.items() if value & (1 << bit)]
                    logger.info("CAN RX  0x%03X  raw=0x%010X  bits=[%s]",
                                self._rx_id, value, ', '.join(active))
                    # Full bit-by-bit decode table - shows exactly how each
                    # named IO was read out of the raw register, not just
                    # which ones ended up active. DEBUG only: the register
                    # changes many times per second during travel, and a
                    # 36-row table per change at INFO floods the console
                    # and wears the Pi's SD card with file logging on.
                    logger.debug("CAN RX  0x%03X  decoded:\n%s",
                                 self._rx_id, format_io_table(value))

            except Exception as e:
                if self._running:
                    logger.error("CAN RX error: %s", e)

    def read(self) -> int:
        with self._lock:
            return self._rx_data

    def write(self, data: int) -> None:
        """Send the write register as one CAN frame. A failed send is
        retried once after a short delay (fix-spec W5) - a passenger's
        button press must not evaporate on a single bus glitch. If the
        retry also fails, the frame is dropped and _tx_fail_count is
        bumped so tx_healthy() can tell the state machine to stop
        trusting the link, instead of the UI silently showing the call
        as accepted while the controller never heard it."""
        masked = data & _REGISTER_MASK
        payload = struct.pack(self._byte_fmt, masked)
        msg = self._can.Message(
            arbitration_id=self._tx_id,
            data=payload,
            is_extended_id=False,
        )
        try:
            self._bus.send(msg)
        except Exception as e:
            logger.error("CAN TX error (retrying once): %s", e)
            time.sleep(0.05)
            try:
                self._bus.send(msg)
            except Exception as e2:
                self._tx_fail_count += 1
                self._last_tx_ok = False
                logger.error("CAN TX failed after retry (fail count=%d): %s",
                            self._tx_fail_count, e2)
                return

        self._tx_fail_count = 0
        self._last_tx_ok = True
        hex_bytes = ' '.join(f'{b:02X}' for b in payload)
        active = [info[0] for bit, info in IO_INFO.items() if data & (1 << bit)]
        logger.info("CAN TX  0x%03X  raw=0x%010X  bits=[%s]",
                    self._tx_id, masked, ', '.join(active))

    def tx_healthy(self) -> bool:
        """False once 3 consecutive writes have failed (each after its
        own retry) - fix-spec W5. Used by the state machine to treat
        persistent TX failure exactly like a dead link."""
        return self._tx_fail_count < 3

    def last_rx_age(self) -> float:
        """Seconds since last frame received from controller (or since the
        bus was opened, if none has arrived yet). Used by watchdog."""
        with self._lock:
            return time.time() - self._last_rx

    def stop(self):
        self._running = False
        self._bus.shutdown()
        logger.info("CAN bus closed")
