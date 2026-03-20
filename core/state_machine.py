from enum import Enum
import threading
from typing import Optional
from core.logging_config import get_logger

logger = get_logger('state_machine')


class ElevatorState(Enum):
    DISCONNECTED = "DISCONNECTED"
    IDLE = "IDLE"
    MOVING_UP = "MOVING_UP"
    MOVING_DOWN = "MOVING_DOWN"
    LEVELING = "LEVELING"
    DOOR_OPENING = "DOOR_OPENING"
    DOOR_OPEN = "DOOR_OPEN"
    DOOR_CLOSING = "DOOR_CLOSING"
    EMERGENCY = "EMERGENCY"
    FAULT = "FAULT"


class ElevatorStateMachine:
    """Core state machine for elevator HMI"""

    def __init__(self, db: Optional[object] = None) -> None:
        # self.db = db  # COMMENTED OUT - No database
        self._lock = threading.RLock()
        self._state: ElevatorState = ElevatorState.IDLE  # Start as IDLE for testing
        self._floor: int = 1  # Start at floor 1
        self._target_floor: Optional[int] = None
        self._last_heartbeat: Optional[float] = None
        self._safety_ready: bool = False  # Safety circuit status from IO

        logger.info("State Machine initialized (NO DATABASE)")
        logger.info(f"Current Floor: {self.floor}")
        logger.info(f"State: {self.state.value}")

    @property
    def state(self) -> ElevatorState:
        with self._lock:
            return self._state

    @state.setter
    def state(self, value: ElevatorState) -> None:
        with self._lock:
            self._state = value

    @property
    def floor(self) -> int:
        with self._lock:
            return self._floor

    @floor.setter
    def floor(self, value: int) -> None:
        with self._lock:
            self._floor = value

    @property
    def target_floor(self) -> Optional[int]:
        with self._lock:
            return self._target_floor

    @target_floor.setter
    def target_floor(self, value: Optional[int]) -> None:
        with self._lock:
            self._target_floor = value

    @property
    def last_heartbeat(self) -> Optional[float]:
        with self._lock:
            return self._last_heartbeat

    @last_heartbeat.setter
    def last_heartbeat(self, value: Optional[float]) -> None:
        with self._lock:
            self._last_heartbeat = value

    @property
    def safety_ready(self) -> bool:
        with self._lock:
            return self._safety_ready

    @safety_ready.setter
    def safety_ready(self, value: bool) -> None:
        with self._lock:
            self._safety_ready = value

    def request_floor(self, floor: int) -> None:
        """Request to go to specific floor - DIRECT STATE CHANGE"""
        logger.debug(f"UI Request: Go to Floor {floor}")

        with self._lock:
            # Check if we can request floor
            if self._state not in [ElevatorState.IDLE, ElevatorState.DOOR_OPEN]:
                logger.warning(f"Cannot request floor - State: {self._state.value}")
                return

            # Check if already at target
            if self._floor == floor:
                logger.info(f"Already at Floor {floor}")
                return

            # Set target (no database call)
            self._target_floor = floor
        # self.db.send_command("floor", floor)  # COMMENTED OUT
        logger.info(f"Target floor set: {floor}")
        logger.debug("Database command skipped (simplified mode)")

    def request_door_open(self) -> None:
        """Request door open - DIRECT STATE CHANGE"""
        logger.debug("UI Request: Open Door")

        with self._lock:
            if self._state == ElevatorState.IDLE:
                # Direct state change instead of database
                self._state = ElevatorState.DOOR_OPENING
                logger.info("State changed to: DOOR_OPENING")
                # self.db.send_command("open")  # COMMENTED OUT
            else:
                logger.warning(f"Cannot open door - State: {self._state.value}")

    def request_door_close(self) -> None:
        """Request door close - DIRECT STATE CHANGE"""
        logger.debug("UI Request: Close Door")

        with self._lock:
            if self._state == ElevatorState.DOOR_OPEN:
                # Direct state change instead of database
                self._state = ElevatorState.DOOR_CLOSING
                logger.info("State changed to: DOOR_CLOSING")
                # self.db.send_command("close")  # COMMENTED OUT
            else:
                logger.warning(f"Cannot close door - State: {self._state.value}")

    def request_emergency(self) -> None:
        """Emergency stop request - DIRECT STATE CHANGE"""
        logger.error("EMERGENCY REQUEST")
        # self.db.send_command("emergency")  # COMMENTED OUT
        with self._lock:
            self._state = ElevatorState.EMERGENCY
            self._target_floor = None
            logger.error(f"Emergency activated - State: {self._state.value}")

    def update_from_controller(self, state: ElevatorState, floor: int) -> None:
        """Update state from controller feedback"""
        with self._lock:
            self._state = state
            self._floor = floor

    def update_from_io(self, io_manager) -> None:
        """
        Update state machine from 32-bit IO register data.
        Reads floor position, direction, and safety status from IO manager.
        """
        # Update safety status
        with self._lock:
            self._safety_ready = io_manager.is_ready()

        # Update floor from IO (DZ + P1-P4)
        floor = io_manager.get_floor()
        if floor is not None:
            with self._lock:
                self._floor = floor

        # Update direction/state from IO
        direction = io_manager.get_direction()
        if direction == "UP":
            with self._lock:
                self._state = ElevatorState.MOVING_UP
        elif direction == "DOWN":
            with self._lock:
                self._state = ElevatorState.MOVING_DOWN
        elif floor is not None:
            # In door zone, not moving
            if io_manager.is_door_open_pressed():
                with self._lock:
                    self._state = ElevatorState.DOOR_OPEN
            else:
                with self._lock:
                    if self._state in (ElevatorState.MOVING_UP, ElevatorState.MOVING_DOWN):
                        # Just arrived
                        self._state = ElevatorState.IDLE
                        self._target_floor = None
