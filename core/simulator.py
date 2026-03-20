import threading
import time
from typing import Optional
from core.state_machine import ElevatorState, ElevatorStateMachine
from core.logging_config import get_logger

logger = get_logger('simulator')


class ControllerSimulator(threading.Thread):
    """
    SIMPLIFIED DUMMY ELEVATOR SIMULATOR (NO DATABASE)
    Works directly with state machine
    """

    def __init__(self, sm: ElevatorStateMachine, db: Optional[object] = None) -> None:
        super().__init__(daemon=True)
        self.sm: ElevatorStateMachine = sm
        # self.db = db  # COMMENTED OUT
        self.simulated_floor: int = 1
        self.running: bool = True
        self.last_target: Optional[int] = None
        self.processing: bool = False  # Prevent multiple simultaneous movements

        logger.info("="*50)
        logger.info("SIMPLE ELEVATOR SIMULATOR STARTED")
        logger.info("="*50)
        logger.info("NO DATABASE - Direct state changes")
        logger.info("Simulating 4-floor elevator")
        logger.info("Click buttons to test UI")
        logger.info("="*50)

    def run(self) -> None:
        """Main simulation loop"""
        while self.running:
            try:
                # Check if there's a new target floor
                if (self.sm.target_floor is not None and
                    self.sm.target_floor != self.last_target and
                    not self.processing):

                    self.processing = True
                    self.last_target = self.sm.target_floor
                    self._simulate_movement(self.sm.target_floor)
                    self.processing = False

                # Handle door opening state
                if self.sm.state == ElevatorState.DOOR_OPENING and not self.processing:
                    logger.debug("Opening doors...")
                    time.sleep(1.5)
                    self.sm.state = ElevatorState.DOOR_OPEN
                    logger.info("Doors opened")

                # Handle door closing state
                elif self.sm.state == ElevatorState.DOOR_CLOSING and not self.processing:
                    logger.debug("Closing doors...")
                    time.sleep(1.5)
                    self.sm.state = ElevatorState.IDLE
                    logger.info("Doors closed")

                time.sleep(0.2)  # Check every 200ms
            except Exception as e:
                logger.exception(f"Simulator error: {e}")
                self.processing = False

    def _simulate_movement(self, target: int) -> None:
        """Simulate realistic elevator movement"""
        if self.simulated_floor == target:
            logger.info(f"Already at Floor {target}")
            self.sm.target_floor = None
            self.last_target = None
            return

        logger.info(f"Moving to Floor {target}")
        logger.debug(f"Current: Floor {self.simulated_floor}")

        # Close door if open
        if self.sm.state == ElevatorState.DOOR_OPEN:
            logger.debug("Closing doors first...")
            self.sm.state = ElevatorState.DOOR_CLOSING
            time.sleep(1.5)
            self.sm.state = ElevatorState.IDLE

        # Determine direction
        if target > self.simulated_floor:
            direction = ElevatorState.MOVING_UP
            logger.info("Moving UP")
        else:
            direction = ElevatorState.MOVING_DOWN
            logger.info("Moving DOWN")

        self.sm.state = direction

        # Move floor by floor
        while self.simulated_floor != target and self.sm.state not in [ElevatorState.EMERGENCY, ElevatorState.FAULT]:
            time.sleep(1.5)  # Time per floor

            if target > self.simulated_floor:
                self.simulated_floor += 1
            else:
                self.simulated_floor -= 1

            self.sm.floor = self.simulated_floor
            logger.debug(f"Passing Floor {self.simulated_floor}...")

        # Check if emergency or fault
        if self.sm.state in [ElevatorState.EMERGENCY, ElevatorState.FAULT]:
            logger.warning("Movement stopped by emergency/fault")
            self.last_target = None
            self.sm.target_floor = None
            return

        # Leveling
        logger.debug("Leveling...")
        self.sm.state = ElevatorState.LEVELING
        time.sleep(0.8)

        # Open door
        logger.debug("Opening doors...")
        self.sm.state = ElevatorState.DOOR_OPENING
        time.sleep(1.5)

        logger.info(f"Arrived at Floor {target}")
        self.sm.state = ElevatorState.DOOR_OPEN

        # Clear target floor
        self.sm.target_floor = None
        self.last_target = None

        # Auto-close after 3 seconds
        time.sleep(3)
        if self.sm.state == ElevatorState.DOOR_OPEN:
            logger.debug("Auto-closing...")
            self.sm.state = ElevatorState.DOOR_CLOSING
            time.sleep(1.5)
            self.sm.state = ElevatorState.IDLE
            logger.info("Ready for next command")

    def stop(self) -> None:
        """Stop the simulator"""
        self.running = False
        logger.info("Simulator stopped")
