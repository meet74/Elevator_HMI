from enum import Enum
import threading
import time
from typing import Optional
from config import Config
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


# Only these floors physically exist on the car call panel (matches
# hardware/io_map.py CAR_CALL_BITS / FLOOR_BITS).
MIN_FLOOR = 1
MAX_FLOOR = 4
VALID_FLOORS = frozenset(range(MIN_FLOOR, MAX_FLOOR + 1))

# States in which the car cannot safely accept a new call at all.
_BLOCKED_CALL_STATES = frozenset({
    ElevatorState.EMERGENCY,
    ElevatorState.FAULT,
    ElevatorState.DISCONNECTED,
})


class ElevatorStateMachine:
    """Core state machine for elevator HMI"""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._state: ElevatorState = ElevatorState.IDLE  # Start as IDLE for testing
        self._floor: int = 1  # Start at floor 1
        self._pending_calls: set[int] = set()  # All active car calls (multi-floor queue)
        self._last_heartbeat: Optional[float] = None
        self._safety_ready: bool = False  # Safety circuit status from IO
        # When the current leveling condition (floor ready + UL/DL held)
        # was first observed; None while the condition is absent.
        self._leveling_since: Optional[float] = None
        # When the state last entered MOVING_UP/MOVING_DOWN; None while
        # not moving. Used for the stalled-mid-shaft motion timeout.
        self._moving_since: Optional[float] = None
        # Gate diagnosis while FAULTed on the safety circuit
        # ('FRONT_GATE_OPEN' / 'REAR_GATE_OPEN' / 'MSC_OPEN' / None).
        self._fault_detail: Optional[str] = None
        # False from the moment an emergency is requested until
        # update_from_io has cleared the car-call bits on the bus for it
        # (fix-spec W2) - True the rest of the time, so the one-shot clear
        # fires exactly once per emergency, not every tick.
        self._emergency_calls_cleared: bool = True

        logger.info("State Machine initialized")
        logger.info(f"Current Floor: {self.floor}")
        logger.info(f"State: {self.state.value}")

        logger.warning(
            "UL/DL semantics UNCONFIRMED (fix-spec Q1): treated as continuous "
            "direction signals for the whole trip; if they only pulse in the "
            "leveling zone the display will show IDLE mid-travel - confirm "
            "with the hardware team (docs/OPEN_QUESTIONS.md)")

        if Config.DOOR_POS_BIT is None:
            logger.warning(
                "WARNING: no door-position feedback bit - door state is "
                "inferred from DOB (button), pending firmware door-position bit")
        else:
            logger.warning(
                "Door-position feedback enabled on IO bit %d "
                "(ELEVATOR_DOOR_POS_BIT) - position pending firmware confirmation",
                Config.DOOR_POS_BIT)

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
    def pending_calls(self) -> frozenset:
        """Snapshot of every floor currently requested (car calls not yet served)."""
        with self._lock:
            return frozenset(self._pending_calls)

    @property
    def target_floor(self) -> Optional[int]:
        """Read-only: nearest pending call to the current floor, for logging/back-compat.

        Kept for callers that only care about a single "next stop" — real
        dispatch order is decided by the external controller via the car
        call IO bits, not by this HMI.
        """
        with self._lock:
            if not self._pending_calls:
                return None
            return min(self._pending_calls, key=lambda f: (abs(f - self._floor), f))

    @property
    def last_heartbeat(self) -> Optional[float]:
        with self._lock:
            return self._last_heartbeat

    @last_heartbeat.setter
    def last_heartbeat(self, value: Optional[float]) -> None:
        with self._lock:
            self._last_heartbeat = value

    @property
    def fault_detail(self) -> Optional[str]:
        """Which part of the safety circuit is open while FAULTed
        ('FRONT_GATE_OPEN' / 'REAR_GATE_OPEN' / 'MSC_OPEN'), or None."""
        with self._lock:
            return self._fault_detail

    @property
    def safety_ready(self) -> bool:
        with self._lock:
            return self._safety_ready

    @safety_ready.setter
    def safety_ready(self, value: bool) -> None:
        with self._lock:
            self._safety_ready = value

    def request_floor(self, floor: int) -> bool:
        """Register a car call for a floor.

        Multiple floors can be pending at once (e.g. 3, then 2, then 4
        pressed in quick succession) and calls are accepted while the car
        is moving/leveling/cycling its doors — not just when idle — so a
        press made "mid-action" is never silently dropped. Calls are only
        refused in states where the car cannot act on them at all
        (EMERGENCY, FAULT, DISCONNECTED) or for input that isn't a real,
        in-range floor.

        Returns True only if this call actually got newly registered.
        Repeated presses of a floor that's already pending (or already the
        current floor) return False so the caller knows NOT to re-send
        anything to the hardware - otherwise mashing a button sends a fresh
        CAN write frame per click for no reason.
        """
        # bool is a subclass of int - reject it explicitly so True/False
        # can't sneak in as floor 1/0.
        if isinstance(floor, bool) or not isinstance(floor, int):
            logger.error(f"Ignoring floor request - not an integer floor: {floor!r}")
            return False

        if floor not in VALID_FLOORS:
            logger.error(f"Ignoring floor request - out of range: {floor}")
            return False

        logger.debug(f"UI Request: Go to Floor {floor}")

        with self._lock:
            if self._state in _BLOCKED_CALL_STATES:
                logger.warning(f"Cannot request floor {floor} - State: {self._state.value}")
                return False

            # Already stationary at that floor - nothing to do.
            if self._floor == floor and self._state in (ElevatorState.IDLE, ElevatorState.DOOR_OPEN):
                logger.info(f"Already at Floor {floor}")
                self._pending_calls.discard(floor)
                return False

            if floor in self._pending_calls:
                logger.debug(f"Floor {floor} already has a pending call - ignoring duplicate")
                return False

            self._pending_calls.add(floor)
            pending_snapshot = sorted(self._pending_calls)

        logger.info(f"Call registered for Floor {floor}. Pending calls: {pending_snapshot}")
        return True

    def request_door_open(self) -> bool:
        """Request door open - DIRECT STATE CHANGE.

        Only succeeds from IDLE, which the car can only be in while
        confirmed stationary at a known floor (see update_from_io) - so
        this inherently refuses the request while moving or between
        floors. Returns True only when newly accepted, so the caller
        knows whether to actually forward a command to the hardware
        (mashing the button while already DOOR_OPENING must not re-send).
        """
        logger.debug("UI Request: Open Door")

        with self._lock:
            if self._state == ElevatorState.IDLE:
                self._state = ElevatorState.DOOR_OPENING
                logger.info("State changed to: DOOR_OPENING")
                return True
            logger.warning(f"Cannot open door - State: {self._state.value}")
            return False

    def request_door_close(self) -> bool:
        """Request door close - DIRECT STATE CHANGE. Only succeeds from
        DOOR_OPEN, which likewise implies stationary at a known floor.
        Returns True only when newly accepted (see request_door_open)."""
        logger.debug("UI Request: Close Door")

        with self._lock:
            if self._state == ElevatorState.DOOR_OPEN:
                self._state = ElevatorState.DOOR_CLOSING
                logger.info("State changed to: DOOR_CLOSING")
                return True
            logger.warning(f"Cannot close door - State: {self._state.value}")
            return False

    def request_emergency(self) -> None:
        """Emergency stop request - DIRECT STATE CHANGE"""
        logger.error("EMERGENCY REQUEST")
        with self._lock:
            self._state = ElevatorState.EMERGENCY
            self._pending_calls.clear()
            self._emergency_calls_cleared = False
            logger.error(f"Emergency activated - State: {self._state.value}")

    def reset_emergency(self) -> bool:
        """Clear the sticky EMERGENCY alarm - administrator action only
        (wired behind the settings admin login, never on the main screen).

        Returns True only if the alarm was actually cleared, so the caller
        knows whether to also drop the buzzer/emergency-light bits. After
        the reset the next update_from_io tick re-derives the true state
        (floor, direction, faults) from live IO - that is correct and
        needs no extra re-sync code here.
        """
        with self._lock:
            if self._state != ElevatorState.EMERGENCY:
                return False
            self._state = ElevatorState.IDLE
            self._pending_calls.clear()
            logger.error("Emergency reset by administrator")
            return True

    def update_from_controller(self, state: ElevatorState, floor: int) -> None:
        """Update state from controller feedback"""
        with self._lock:
            self._state = state
            self._floor = floor

    def update_from_io(self, io_manager) -> None:
        """
        Update state machine from IO register data.
        Reads floor position, direction, and safety status from IO manager.

        This runs on a UI timer tick while someone may be riding the car, so
        it must never let a hardware-layer surprise (a raised exception, a
        stale/disconnected link, a dropped safety circuit) go unnoticed or
        crash the refresh loop - any of those is treated as "stop trusting
        this data" rather than silently carrying on with whatever was last
        read.
        """
        try:
            self._update_from_io_unsafe(io_manager)
        except Exception:
            logger.exception("IO update failed - treating link as down")
            with self._lock:
                self._state = ElevatorState.DISCONNECTED

    def _update_from_io_unsafe(self, io_manager) -> None:
        # IO-manager housekeeping (door-command pulse backstop, TX
        # heartbeat) - must run every cycle, even while disconnected, so
        # latched command bits still time out. Guarded for callers/tests
        # using a minimal IO stub.
        if hasattr(io_manager, 'tick'):
            io_manager.tick()

        # Emergency car-call clear (fix-spec W2): a call latched on the
        # bus before the emergency (e.g. C3 mid-travel) must not stay
        # asserted through the stop - the controller must not see a live
        # floor request during an emergency. One-shot per emergency: the
        # flag is set False by request_emergency() and back to True the
        # first time this fires, so a sticky EMERGENCY doesn't retransmit
        # the clear frame every tick.
        with self._lock:
            need_emergency_clear = (
                self._state == ElevatorState.EMERGENCY
                and not self._emergency_calls_cleared
            )
            if need_emergency_clear:
                self._emergency_calls_cleared = True
        if need_emergency_clear and hasattr(io_manager, 'clear_all_car_calls'):
            io_manager.clear_all_car_calls()

        # --- Connection watchdog --------------------------------------
        # A dead CAN link means getData() just keeps returning the last
        # cached register forever. Detect staleness before trusting any
        # of it, so we never show a confident-looking floor/state while
        # actually blind to what the car is doing.
        link_age = io_manager.last_rx_age() if hasattr(io_manager, 'last_rx_age') else 0.0
        # Persistent TX failure (fix-spec W5) is treated exactly like a
        # dead RX link - reuses this same DISCONNECTED branch, so the UI
        # already renders it and blocks new calls. Recovery (tx_healthy()
        # true again) flows through the ordinary link-recovery path below,
        # which means it also triggers W4's retransmit once the link is
        # considered restored.
        tx_ok = io_manager.tx_healthy() if hasattr(io_manager, 'tx_healthy') else True
        if link_age > Config.CAN_LINK_TIMEOUT or not tx_ok:
            with self._lock:
                if self._state != ElevatorState.DISCONNECTED:
                    if not tx_ok:
                        logger.error("Persistent CAN TX failure - treating link as down")
                    elif link_age == float('inf'):
                        logger.error("Lost link to elevator controller - no frame ever received")
                    else:
                        logger.error(f"Lost link to elevator controller - no data for {link_age:.1f}s")
                self._state = ElevatorState.DISCONNECTED
            return

        # One register snapshot per tick. The CAN RX thread can swap the
        # cached register between two provider reads, so every helper call
        # below must interpret this same value - otherwise a single tick
        # could mix bits from two different frames (torn read).
        snapshot = io_manager.getData()

        # Update floor from IO (DZ + P1-P4) - always reflect this, even
        # during a fault, so a rider can still see where the car actually is.
        floor = io_manager.get_floor(snapshot)
        if floor is not None:
            with self._lock:
                self._floor = floor

        # --- Safety circuit ---------------------------------------------
        safety_ready = io_manager.is_ready(snapshot)

        # Leveling condition (IO list: "Floor 1..4 Ready + UL==1 or DL==1
        # more than 15 sec -> Leveling fault"): the car is confirmed ready
        # at a floor while a direction sensor is still asserted, i.e. it is
        # still creeping into the landing.
        direction = io_manager.get_direction(snapshot)
        leveling_floor = io_manager.get_floor_ready(snapshot)
        leveling = leveling_floor is not None and direction is not None

        with self._lock:
            self._safety_ready = safety_ready

            # The alarm is a sticky, explicitly user-triggered condition.
            # Without this guard, the very next tick's IO-driven direction/
            # floor logic below would silently flip _state back to
            # MOVING_UP/IDLE/etc - erasing the alarm from the display a
            # fraction of a second after someone pressed it. It can only be
            # cleared by an explicit maintenance action, never by routine
            # IO feedback.
            if self._state == ElevatorState.EMERGENCY:
                return

            if not safety_ready:
                if self._state != ElevatorState.FAULT:
                    logger.error("Safety circuit not ready - blocking calls (FAULT)")
                self._state = ElevatorState.FAULT
                # Diagnose which circuit is open so the UI can show more
                # than a bare OUT OF SERVICE. Refreshed every tick while
                # the fault holds (may be None outside the known patterns).
                self._fault_detail = io_manager.get_gate_status(snapshot)
                return

            if leveling:
                now = time.time()
                if self._leveling_since is None:
                    self._leveling_since = now
                if self._state == ElevatorState.FAULT:
                    # A fault must not auto-recover while UL/DL is still
                    # held at a floor - the recovery below is gated on the
                    # leveling condition being absent.
                    return
                held = now - self._leveling_since
                if held > Config.LEVELING_FAULT_TIMEOUT:
                    logger.error("Leveling fault: UL/DL held %.1fs at floor %d",
                                 held, leveling_floor)
                    self._state = ElevatorState.FAULT
                    self._fault_detail = None  # not a gate fault
                    return
                if self._state != ElevatorState.LEVELING:
                    logger.info(f"IO: floor {leveling_floor} ready with UL/DL held - "
                                f"State changed to: LEVELING")
                self._state = ElevatorState.LEVELING
                # Keep the motion clock running through LEVELING: if every
                # signal vanishes from here (no floor, no direction), the
                # stall branch below must still be able to time out -
                # otherwise the display sticks on LEVELING forever, the
                # same stuck-label bug the motion timeout fixed for
                # MOVING_UP/MOVING_DOWN.
                if self._moving_since is None:
                    self._moving_since = now
                return

            self._leveling_since = None

            # Coming back from a dead link or a safety/leveling fault -
            # resume normal operation instead of staying stuck in
            # FAULT/DISCONNECTED. Only reachable with the leveling
            # condition absent (see above), so a leveling fault cannot
            # clear while UL/DL is still held.
            was_disconnected = self._state == ElevatorState.DISCONNECTED
            if self._state in (ElevatorState.DISCONNECTED, ElevatorState.FAULT):
                logger.info("Link/safety restored - returning to service")
                self._state = ElevatorState.IDLE
                self._fault_detail = None

        # Link recovery retransmit (fix-spec W4): the controller may have
        # power-cycled during the outage and needs to be told the HMI's
        # current write register again - a new command may not come for a
        # while, and a latched EL/BUZ must not silently drop on the
        # controller side. Link-only (not the FAULT recovery above, which
        # never lost the write side).
        if was_disconnected and hasattr(io_manager, 'retransmit'):
            io_manager.retransmit()

        # Update direction/state from IO
        _MOVING = (ElevatorState.MOVING_UP, ElevatorState.MOVING_DOWN)
        if direction == "UP":
            with self._lock:
                if self._state != ElevatorState.MOVING_UP:
                    logger.info(f"IO: UL=1 - State changed to: MOVING_UP (Floor {self._floor})")
                if self._state not in _MOVING:
                    self._moving_since = time.time()
                self._state = ElevatorState.MOVING_UP
        elif direction == "DOWN":
            with self._lock:
                if self._state != ElevatorState.MOVING_DOWN:
                    logger.info(f"IO: DL=1 - State changed to: MOVING_DOWN (Floor {self._floor})")
                if self._state not in _MOVING:
                    self._moving_since = time.time()
                self._state = ElevatorState.MOVING_DOWN
        elif floor is not None:
            # In door zone, not moving. A floor's call is served the moment
            # we're confirmed stationary there - this deliberately does NOT
            # require having first observed a MOVING_UP/MOVING_DOWN reading,
            # since that's a transient condition a 200ms poll can miss
            # (e.g. a very short hop, or the UI thread getting delayed).
            # Any other still-pending floors are untouched.
            # Door state resolution. The register has no door-position bit,
            # so with ELEVATOR_DOOR_POS_BIT unset, DOOR_OPEN really means
            # "door-open button (DOB) currently held" - an honest but weak
            # proxy, pending a firmware-confirmed door-position bit on a
            # spare. Once that bit is configured it takes over and DOB no
            # longer influences the displayed door state.
            if Config.DOOR_POS_BIT is not None:
                door_open = bool(snapshot & (1 << Config.DOOR_POS_BIT))
            else:
                door_open = io_manager.is_door_open_pressed(snapshot)
            with self._lock:
                self._moving_since = None
                new_state = ElevatorState.DOOR_OPEN if door_open else ElevatorState.IDLE
                if self._state != new_state:
                    logger.info(f"IO: DZ+P{floor}=1 DOB={int(door_open)} - "
                                f"State changed to: {new_state.value} (Floor {floor})")
                self._state = new_state
                served = floor in self._pending_calls
                if served:
                    self._pending_calls.discard(floor)

            if served:
                logger.info(f"Floor {floor} served - clearing car call")
                io_manager.clear_car_call(floor)

            # The door command is a request, not a held-down button - once
            # the physical door state matches what was asked for, drop the
            # command bit rather than leaving it latched forever. Guarded
            # for callers/tests using a minimal IO stub without these.
            if door_open:
                if hasattr(io_manager, 'clear_door_open_command'):
                    io_manager.clear_door_open_command()
            else:
                if hasattr(io_manager, 'clear_door_close_command'):
                    io_manager.clear_door_close_command()
        else:
            # No direction bit and no floor: mid-shaft with nothing to go
            # on. Direction bits dropping for a tick or two is normal
            # sensor noise, NOT an instant fault - but a car that entered
            # a moving state MOTION_TIMEOUT seconds ago and still shows
            # neither an arrival nor a direction signal is stalled.
            with self._lock:
                if (self._state in (*_MOVING, ElevatorState.LEVELING)
                        and self._moving_since is not None
                        and time.time() - self._moving_since > Config.MOTION_TIMEOUT):
                    logger.error("Motion timeout: no arrival and no direction signal")
                    self._state = ElevatorState.FAULT
                    self._moving_since = None
