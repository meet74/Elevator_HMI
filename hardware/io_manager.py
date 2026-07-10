"""
IO Manager - High-level API for 32-bit IO register

Provides getData()/setData() API as specified, plus helper methods
for safety checks, floor detection, and direction reading.
"""
from typing import Optional, Dict
from core.logging_config import get_logger
from hardware.io_map import IOBit, SAFETY_BITS, FLOOR_BITS, CAR_CALL_BITS, RD_BITS

logger = get_logger('io_manager')


class IOManager:
    """High-level IO manager for elevator controller communication"""

    def __init__(self, provider):
        self.provider = provider
        self._write_data: int = 0

    def getData(self) -> int:
        """
        Returns a 32-bit unsigned integer representing the state of 32 IOs
        from the field.
        """
        return self.provider.read()

    def setData(self, x: int) -> None:
        """
        Passes a 32-bit integer X to the lower level to set the state of
        32 IO inputs from HMI.
        """
        self._write_data = x & 0xFFFFFFFF
        self.provider.write(self._write_data)

    # --- Bit-level helpers ---

    def get_bit(self, bit: IOBit) -> bool:
        """Read a single bit from the IO register"""
        return bool(self.getData() & (1 << bit))

    def set_bit(self, bit: IOBit, value: bool) -> None:
        """Set a single bit in the write register"""
        if value:
            self._write_data |= (1 << bit)
        else:
            self._write_data &= ~(1 << bit)
        self.setData(self._write_data)

    # --- Business logic ---

    def is_ready(self) -> bool:
        """
        Check if elevator is READY.
        READY when IO 1(MSC1), 2(MSC), 3(GC1), 4(GC), 23(TLC), 24(LT), 25(UT)
        are all "1".
        """
        data = self.getData()
        return all(data & (1 << bit) for bit in SAFETY_BITS)

    def get_floor(self) -> Optional[int]:
        """
        Detect current floor from IO register.
        DZ(5) must be "1", then check P1-P4:
          DZ=1 && P1=1 → Floor 1
          DZ=1 && P2=1 → Floor 2
          DZ=1 && P3=1 → Floor 3
          DZ=1 && P4=1 → Floor 4
        Returns None if not in door zone.
        """
        data = self.getData()
        if not (data & (1 << IOBit.DZ)):
            return None  # Not in door zone

        for floor, bit in FLOOR_BITS.items():
            if data & (1 << bit):
                return floor
        return None

    def get_direction(self) -> Optional[str]:
        """
        Detect movement direction from IO register.
        UL(6) = "1" → Going Up
        DL(7) = "1" → Going Down
        Returns None if stationary.
        """
        data = self.getData()
        if data & (1 << IOBit.UL):
            return "UP"
        if data & (1 << IOBit.DL):
            return "DOWN"
        return None

    def get_all_rd_status(self) -> Dict[IOBit, bool]:
        """
        Get status of all RD-type IOs.
        For display: True = Green light (1), False = Red light (0)
        """
        data = self.getData()
        return {bit: bool(data & (1 << bit)) for bit in RD_BITS}

    def request_car_call(self, floor: int) -> None:
        """Set car call bit for a specific floor (HMI → Controller)"""
        if floor in CAR_CALL_BITS:
            self.set_bit(CAR_CALL_BITS[floor], True)
            logger.info(f"Car call requested for floor {floor}")

    def clear_car_call(self, floor: int) -> None:
        """Clear car call bit for a specific floor"""
        if floor in CAR_CALL_BITS:
            self.set_bit(CAR_CALL_BITS[floor], False)

    def request_buzzer(self, on: bool) -> None:
        """Set/clear buzzer bit"""
        self.set_bit(IOBit.BZ, on)

    def request_emergency_light(self, on: bool) -> None:
        """Set/clear emergency light bit"""
        self.set_bit(IOBit.EL, on)

    def is_door_open_pressed(self) -> bool:
        """Check if door open button is pressed"""
        return self.get_bit(IOBit.DOB)

    def last_rx_age(self) -> float:
        """
        Seconds since the last frame was received from the controller.
        Returns 0.0 (assume fresh) if the provider doesn't track this at all,
        so a link watchdog only trips when there's real staleness to report.
        """
        provider_age = getattr(self.provider, 'last_rx_age', None)
        if provider_age is None:
            return 0.0
        try:
            return provider_age()
        except Exception:
            logger.exception("Failed to read link age from provider")
            return float('inf')

    def get_raw_binary(self) -> str:
        """Get raw 32-bit binary string for debugging"""
        data = self.getData()
        return f"0b{data:032b}"
