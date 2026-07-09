"""
CAN Provider - SocketCAN backend for Raspberry Pi (MCP2515 HAT)

Replaces DummyProvider when running on real hardware.
The 32-bit IO register is packed into 4 bytes of a CAN frame.

CAN IDs (configurable via env vars):
  RX_ID (0x100): frames FROM the elevator controller → Pi reads status
  TX_ID (0x101): frames TO the elevator controller → Pi sends commands
"""
import struct
import threading
import time
from core.logging_config import get_logger
from hardware.io_map import IO_INFO

logger = get_logger('can_provider')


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
        self._rx_data: int = 0
        self._lock = threading.Lock()
        self._running = True
        self._last_rx = 0.0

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

                if msg.arbitration_id != self._rx_id or len(msg.data) < 4:
                    logger.info("CAN RX  UNKNOWN id=0x%03X  data=[%s]",
                                msg.arbitration_id, hex_bytes)
                    continue

                value = struct.unpack_from('>I', msg.data)[0]
                with self._lock:
                    self._rx_data = value
                    self._last_rx = time.time()

                if value != _prev_value:
                    _prev_value = value
                    active = [info[0] for bit, info in IO_INFO.items() if value & (1 << bit)]
                    logger.info("CAN RX  0x%03X  raw=0x%08X  bits=[%s]",
                                self._rx_id, value, ', '.join(active))

            except Exception as e:
                if self._running:
                    logger.error("CAN RX error: %s", e)

    def read(self) -> int:
        with self._lock:
            return self._rx_data

    def write(self, data: int) -> None:
        payload = struct.pack('>I', data & 0xFFFFFFFF)
        msg = self._can.Message(
            arbitration_id=self._tx_id,
            data=payload,
            is_extended_id=False,
        )
        try:
            self._bus.send(msg)
            hex_bytes = ' '.join(f'{b:02X}' for b in payload)
            active = [info[0] for bit, info in IO_INFO.items() if data & (1 << bit)]
            logger.info("CAN TX  0x%03X  raw=0x%08X  bits=[%s]",
                        self._tx_id, data & 0xFFFFFFFF, ', '.join(active))
        except Exception as e:
            logger.error("CAN TX error: %s", e)

    def last_rx_age(self) -> float:
        """Seconds since last frame received from controller. Used by watchdog."""
        with self._lock:
            if self._last_rx == 0.0:
                return float('inf')
            return time.time() - self._last_rx

    def stop(self):
        self._running = False
        self._bus.shutdown()
        logger.info("CAN bus closed")
