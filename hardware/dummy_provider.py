"""
Dummy IO Provider - Simulates realistic elevator IO data for development

Generates realistic 32-bit IO patterns that mimic a real elevator controller.
In production, replace this with a hardware provider that reads from UART/TCP.
"""
import time
import threading
from typing import Optional
from core.logging_config import get_logger
from hardware.io_map import IOBit, CAR_CALL_BITS

logger = get_logger('dummy_provider')


class DummyProvider:
    """Simulates elevator IO data with realistic behavior"""

    def __init__(self):
        self._data: int = 0
        self._write_data: int = 0
        self._target_floor: Optional[int] = None
        self._current_floor: int = 1
        self._running: bool = True
        self._lock = threading.Lock()

        # Initialize with safe idle state at floor 1
        self._set_idle_state(floor=1)

        # Start simulation thread
        self._thread = threading.Thread(target=self._simulate, daemon=True)
        self._thread.start()

        logger.info("=" * 50)
        logger.info("DUMMY IO PROVIDER STARTED")
        logger.info("=" * 50)
        logger.info(f"Initial floor: {self._current_floor}")
        logger.info("Safety circuits: ALL OK")
        logger.info("=" * 50)

    def read(self) -> int:
        """Read current 32-bit IO register"""
        with self._lock:
            return self._data

    def write(self, data: int) -> None:
        """
        Process HMI write commands.
        Check car call bits (C1-C4) to detect floor requests.
        """
        with self._lock:
            self._write_data = data & 0xFFFFFFFF

        # Check for car call requests
        for floor, bit in CAR_CALL_BITS.items():
            if data & (1 << bit):
                if self._target_floor is None and floor != self._current_floor:
                    self._target_floor = floor
                    logger.info(f"Dummy: Car call received for floor {floor}")

    def stop(self):
        """Stop the simulation thread"""
        self._running = False

    # --- Internal simulation ---

    def _set_bit(self, bit: IOBit, value: bool) -> None:
        """Set a bit in the internal register (no lock - caller must hold lock)"""
        if value:
            self._data |= (1 << bit)
        else:
            self._data &= ~(1 << bit)

    def _set_idle_state(self, floor: int) -> None:
        """Set IO register to idle state at given floor"""
        with self._lock:
            self._data = 0

            # Safety circuits ON
            for bit in [IOBit.MSC1, IOBit.MSC, IOBit.GC1, IOBit.GC,
                        IOBit.TLC, IOBit.LT, IOBit.UT]:
                self._set_bit(bit, True)

            # Power OK
            self._set_bit(IOBit.SUP_24V, True)
            self._set_bit(IOBit.REF, True)
            self._set_bit(IOBit.ALN_110V, True)
            self._set_bit(IOBit.ALI_110V, True)

            # In door zone at current floor
            self._set_bit(IOBit.DZ, True)
            floor_bit = {1: IOBit.P1, 2: IOBit.P2, 3: IOBit.P3, 4: IOBit.P4}
            self._set_bit(floor_bit[floor], True)

            # Direction cleared
            self._set_bit(IOBit.UL, False)
            self._set_bit(IOBit.DL, False)

            self._current_floor = floor

    def _simulate(self) -> None:
        """Main simulation loop - generates realistic IO sequences"""
        while self._running:
            time.sleep(0.2)  # 200ms poll interval

            # Check for car call from HMI write data
            if self._target_floor is not None:
                target = self._target_floor
                self._target_floor = None
                self._simulate_movement(target)

    def _simulate_movement(self, target_floor: int) -> None:
        """Simulate a complete floor-to-floor movement sequence"""
        if target_floor == self._current_floor:
            return

        direction_up = target_floor > self._current_floor
        logger.info(f"Dummy: Moving {'UP' if direction_up else 'DOWN'} "
                    f"from floor {self._current_floor} to {target_floor}")

        # 1. Leave door zone - clear DZ and position bits
        with self._lock:
            self._set_bit(IOBit.DZ, False)
            for bit in [IOBit.P1, IOBit.P2, IOBit.P3, IOBit.P4]:
                self._set_bit(bit, False)

            # Set direction
            self._set_bit(IOBit.UL, direction_up)
            self._set_bit(IOBit.DL, not direction_up)

        time.sleep(0.5)  # Brief pause before movement

        # 2. Move floor by floor
        step = 1 if direction_up else -1
        current = self._current_floor

        while current != target_floor:
            if not self._running:
                return

            current += step
            time.sleep(1.5)  # 1.5s per floor

            logger.debug(f"Dummy: Passing floor {current}")

            # Briefly pass through door zone of intermediate floors
            if current != target_floor:
                with self._lock:
                    floor_bit = {1: IOBit.P1, 2: IOBit.P2, 3: IOBit.P3, 4: IOBit.P4}
                    self._set_bit(IOBit.DZ, True)
                    self._set_bit(floor_bit[current], True)

                time.sleep(0.3)  # Brief DZ pass

                with self._lock:
                    self._set_bit(IOBit.DZ, False)
                    self._set_bit(floor_bit[current], False)

        # 3. Arrive at target floor - enter door zone
        with self._lock:
            # Clear direction
            self._set_bit(IOBit.UL, False)
            self._set_bit(IOBit.DL, False)

            # Set position at target floor
            self._set_bit(IOBit.DZ, True)
            floor_bit = {1: IOBit.P1, 2: IOBit.P2, 3: IOBit.P3, 4: IOBit.P4}
            self._set_bit(floor_bit[target_floor], True)

        self._current_floor = target_floor
        logger.info(f"Dummy: Arrived at floor {target_floor}")

        # 4. Clear the car call bit for the arrived floor
        with self._lock:
            call_bit = CAR_CALL_BITS.get(target_floor)
            if call_bit:
                self._write_data &= ~(1 << call_bit)

        # 5. Door open sequence (DOB briefly set)
        with self._lock:
            self._set_bit(IOBit.DOB, True)
        time.sleep(3.0)  # Door open for 3 seconds
        with self._lock:
            self._set_bit(IOBit.DOB, False)

        logger.info(f"Dummy: Idle at floor {target_floor}")
