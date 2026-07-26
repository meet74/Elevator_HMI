"""
IO Manager - High-level API for the elevator IO register

Provides getData()/setData() API as specified, plus helper methods
for safety checks, floor detection, and direction reading.
"""
import time
from typing import Optional, Dict
from config import Config
from core.logging_config import get_logger
from hardware.io_map import (
    IOBit, SAFETY_BITS, FLOOR_BITS, RD_BITS, format_io_table,
    WriteSignal, CAR_CALL_SIGNALS,
)

logger = get_logger('io_manager')

# The register uses bits 0-35 (see hardware/io_map.py); it travels over CAN
# as the low 5 bytes (40 bits) of an 8-byte frame, so that's the mask width.
_REGISTER_MASK = 0xFFFFFFFFFF


class IOManager:
    """High-level IO manager for elevator controller communication"""

    def __init__(self, provider):
        self.provider = provider
        self._write_data: int = 0
        # Last register value that produced an "impossible pattern" error,
        # per check - used to log each distinct bad register once instead
        # of once per 200ms tick for as long as the fault persists.
        self._last_bad_floor_data: Optional[int] = None
        self._last_bad_dir_data: Optional[int] = None
        # When the currently-asserted DO/DC command was set (they are
        # mutually exclusive); None while neither is asserted. Drives the
        # tick() pulse backstop.
        self._door_cmd_since: Optional[float] = None
        # Signals with no bit in the active layout are logged once, not
        # once per call - see _resolve_bit.
        self._missing_signal_warned: set = set()
        logger.warning(
            "Write-bit layout '%s' UNCONFIRMED (fix-spec Q3) - car calls "
            "will land on the wrong wires if firmware disagrees; "
            "bench-verify with tools/write_console.py before any "
            "write-path testing (docs/OPEN_QUESTIONS.md)",
            Config.WRITE_BIT_LAYOUT)
        # When the write register last went out - drives the optional TX
        # heartbeat (Config.TX_HEARTBEAT > 0).
        self._last_tx: float = time.time()

    def getData(self) -> int:
        """
        Returns an unsigned integer representing the state of all IOs
        from the field (bits 0-35 are defined - see hardware/io_map.py).
        """
        return self.provider.read()

    def setData(self, x: int) -> None:
        """
        Passes an integer X to the lower level to set the state of the
        IO outputs from HMI.
        """
        self._write_data = x & _REGISTER_MASK
        self.provider.write(self._write_data)
        self._last_tx = time.time()

    # --- Bit-level helpers ---

    def get_bit(self, bit: IOBit) -> bool:
        """Read a single bit from the IO register"""
        return bool(self.getData() & (1 << bit))

    def set_bit(self, bit: int, value: bool) -> None:
        """Set a single bit in the write register (raw physical bit -
        tooling API, unaffected by the active write layout)"""
        if value:
            self._write_data |= (1 << bit)
        else:
            self._write_data &= ~(1 << bit)
        self.setData(self._write_data)

    def _set_bits(self, updates: Dict[int, bool]) -> None:
        """Set multiple write bits in a single CAN write instead of one
        frame per bit - used when two bits must change together (e.g. a
        mutually-exclusive door open/close command)."""
        data = self._write_data
        for bit, value in updates.items():
            if value:
                data |= (1 << bit)
            else:
                data &= ~(1 << bit)
        self.setData(data)

    # --- Business logic ---

    # The read helpers below all take an optional `data` snapshot. The RX
    # thread can swap the cached register between two provider reads, so a
    # caller making several decisions in one tick must read the register
    # once and pass that same value into every helper - otherwise a single
    # tick can mix bits from two different frames. With data=None each
    # helper does its own fresh read (backward compatible).

    def is_ready(self, data: Optional[int] = None) -> bool:
        """
        Check if elevator is READY.
        READY when MSC1, MSC, GC1, GC, TLC, LT, UT are all "1".
        """
        if data is None:
            data = self.getData()
        return all(data & (1 << bit) for bit in SAFETY_BITS)

    def get_floor(self, data: Optional[int] = None) -> Optional[int]:
        """
        Detect current floor from IO register.
        DZ must be "1", then check P1-P4:
          DZ=1 && P1=1 → Floor 1
          DZ=1 && P2=1 → Floor 2
          DZ=1 && P3=1 → Floor 3
          DZ=1 && P4=1 → Floor 4
        Returns None if not in door zone.
        """
        if data is None:
            data = self.getData()
        if not (data & (1 << IOBit.DZ)):
            return None  # Not in door zone

        floors = [floor for floor, bit in FLOOR_BITS.items() if data & (1 << bit)]
        if len(floors) > 1:
            # Physically impossible - the car cannot be at two floors at
            # once. Sensor/wiring fault: report no floor rather than
            # silently picking one. Logged once per distinct bad register,
            # not on every 200ms tick.
            if data != self._last_bad_floor_data:
                self._last_bad_floor_data = data
                logger.error(
                    "Impossible floor reading: DZ=1 with P%s all set "
                    "(raw=0x%010X) - sensor/wiring fault, ignoring floor",
                    '+P'.join(str(f) for f in floors), data)
                logger.debug("Bad register decode:\n%s", format_io_table(data))
            return None
        self._last_bad_floor_data = None
        return floors[0] if floors else None

    def get_floor_ready(self, data: Optional[int] = None) -> Optional[int]:
        """
        "Floor N Ready": safety circuit READY (see is_ready) AND the car is
        confirmed in the door zone at floor N (DZ + Pn). Returns the floor
        number, or None if not ready or not settled in a door zone.
        """
        if data is None:
            data = self.getData()
        if not self.is_ready(data):
            return None
        return self.get_floor(data)

    def get_direction(self, data: Optional[int] = None) -> Optional[str]:
        """
        Detect movement direction from IO register.
        UL = "1" → Going Up
        DL = "1" → Going Down
        Returns None if stationary.
        """
        if data is None:
            data = self.getData()
        up = bool(data & (1 << IOBit.UL))
        down = bool(data & (1 << IOBit.DL))
        if up and down:
            # Physically impossible - can't move both ways. Sensor/wiring
            # fault: report no direction rather than silently picking UP.
            # Logged once per distinct bad register (see get_floor).
            if data != self._last_bad_dir_data:
                self._last_bad_dir_data = data
                logger.error(
                    "Impossible direction reading: UL and DL both set "
                    "(raw=0x%010X) - sensor/wiring fault, ignoring direction",
                    data)
                logger.debug("Bad register decode:\n%s", format_io_table(data))
            return None
        self._last_bad_dir_data = None
        if up:
            return "UP"
        if down:
            return "DOWN"
        return None

    def get_gate_status(self, data: Optional[int] = None) -> Optional[str]:
        """
        Diagnose which part of the safety circuit is open while the car is
        settled at a floor (TLC, LT, UT, DZ all "1" and one of P1-P4 "1"):

          MSC1=1, MSC=1, GC1=1, GC=0  -> 'FRONT_GATE_OPEN'
          MSC1=1, MSC=1, GC1=0, GC=1  -> 'REAR_GATE_OPEN'
          MSC1=0, MSC=0, GC1=1, GC=1  -> 'MSC_OPEN'

        Returns None outside of these specific patterns (e.g. fully READY,
        not at a floor, or multiple circuits open at once) - this is a
        diagnostic readout, not part of the core elevator state.
        """
        if data is None:
            data = self.getData()

        def bit_set(b: IOBit) -> bool:
            return bool(data & (1 << b))

        base_ok = (
            bit_set(IOBit.TLC) and bit_set(IOBit.LT) and bit_set(IOBit.UT)
            and bit_set(IOBit.DZ)
        )
        at_floor = any(bit_set(b) for b in FLOOR_BITS.values())
        if not (base_ok and at_floor):
            return None

        msc1, msc, gc1, gc = (
            bit_set(IOBit.MSC1), bit_set(IOBit.MSC),
            bit_set(IOBit.GC1), bit_set(IOBit.GC),
        )

        if msc1 and msc and gc1 and not gc:
            return 'FRONT_GATE_OPEN'
        if msc1 and msc and not gc1 and gc:
            return 'REAR_GATE_OPEN'
        if not msc1 and not msc and gc1 and gc:
            return 'MSC_OPEN'
        return None

    def get_all_rd_status(self) -> Dict[IOBit, bool]:
        """
        Get status of all RD-type IOs.
        For display: True = Green light (1), False = Red light (0)
        """
        data = self.getData()
        return {bit: bool(data & (1 << bit)) for bit in RD_BITS}

    def get_write_bit(self, signal: WriteSignal) -> Optional[bool]:
        """Current commanded state of a logical write signal - the write-
        side mirror of get_bit(). None if the active layout has no bit
        for this signal (does not log - this is a passive status read,
        not a command attempt; see _resolve_bit for the logged path)."""
        bit = Config.WRITE_LAYOUT.get(signal)
        if bit is None:
            return None
        return bool(self._write_data & (1 << bit))

    def get_all_wr_status(self) -> Dict[WriteSignal, Optional[bool]]:
        """Status of every logical write signal - the write-side mirror
        of get_all_rd_status(). None for signals absent from the active
        layout."""
        return {signal: self.get_write_bit(signal) for signal in WriteSignal}

    @property
    def write_data(self) -> int:
        """Current write register value, for tooling (e.g. format_write_table)."""
        return self._write_data

    def _resolve_bit(self, signal: WriteSignal) -> Optional[int]:
        """Physical TX bit for a logical write signal under the active
        layout (Config.WRITE_LAYOUT, fix-spec Q3/W1), or None if the
        active layout has no position for it. A missing signal is logged
        once per signal, not once per call, since this is checked on
        every button press."""
        bit = Config.WRITE_LAYOUT.get(signal)
        if bit is None and signal not in self._missing_signal_warned:
            self._missing_signal_warned.add(signal)
            logger.warning(
                "%s has no write-bit in layout '%s' - command unavailable "
                "until firmware assigns a spare (Q3/OPEN_QUESTIONS)",
                signal.name, Config.WRITE_BIT_LAYOUT)
        return bit

    def request_car_call(self, floor: int) -> None:
        """Set car call bit for a specific floor (HMI → Controller)"""
        # TODO(Q3): car-call bits are cleared on arrival confirmation only.
        # Do NOT add a tick() pulse backstop here unless firmware confirms
        # the 1C-4C write bits are level-triggered (fix-spec question Q3).
        if floor not in CAR_CALL_SIGNALS:
            return
        bit = self._resolve_bit(CAR_CALL_SIGNALS[floor])
        if bit is None:
            return
        self.set_bit(bit, True)
        logger.info(f"Car call requested for floor {floor}")

    def clear_car_call(self, floor: int) -> None:
        """Clear car call bit for a specific floor"""
        if floor not in CAR_CALL_SIGNALS:
            return
        bit = self._resolve_bit(CAR_CALL_SIGNALS[floor])
        if bit is None:
            return
        self.set_bit(bit, False)

    def clear_all_car_calls(self) -> None:
        """Clear every car-call bit in one frame (fix-spec W2) - used when
        an emergency stop or reset must guarantee no stale floor request
        is left latched on the bus. No-op (no TX) if none are currently
        set. Does not warn for signals absent from the active layout -
        there is nothing to clear for them either way."""
        updates = {}
        for signal in CAR_CALL_SIGNALS.values():
            bit = Config.WRITE_LAYOUT.get(signal)
            if bit is not None and self._write_data & (1 << bit):
                updates[bit] = False
        if updates:
            self._set_bits(updates)

    def request_buzzer(self, on: bool) -> None:
        """Set/clear buzzer bit"""
        bit = self._resolve_bit(WriteSignal.BUZZER)
        if bit is None:
            return
        self.set_bit(bit, on)

    def request_emergency_light(self, on: bool) -> None:
        """Set/clear emergency light bit"""
        bit = self._resolve_bit(WriteSignal.EMERGENCY_LIGHT)
        if bit is None:
            return
        self.set_bit(bit, on)

    def is_door_open_pressed(self, data: Optional[int] = None) -> bool:
        """Check if door open button is pressed"""
        if data is None:
            data = self.getData()
        return bool(data & (1 << IOBit.DOB))

    def request_door_open(self) -> None:
        """Command the physical door to open (HMI -> Controller).

        DO/DC are mutually exclusive - requesting open clears any pending
        close command in the same write, so the controller never sees both
        asserted at once. No-op (logged once) if the active layout has no
        DOOR_OPEN bit.
        """
        do_bit = self._resolve_bit(WriteSignal.DOOR_OPEN)
        if do_bit is None:
            return
        dc_bit = Config.WRITE_LAYOUT.get(WriteSignal.DOOR_CLOSE)
        updates = {do_bit: True}
        if dc_bit is not None:
            updates[dc_bit] = False
        self._set_bits(updates)
        self._door_cmd_since = time.time()
        logger.info("Door open requested")

    def request_door_close(self) -> None:
        """Command the physical door to close (HMI -> Controller). See
        request_door_open() for why DO/DC are cleared together. No-op
        (logged once) if the active layout has no DOOR_CLOSE bit."""
        dc_bit = self._resolve_bit(WriteSignal.DOOR_CLOSE)
        if dc_bit is None:
            return
        do_bit = Config.WRITE_LAYOUT.get(WriteSignal.DOOR_OPEN)
        updates = {dc_bit: True}
        if do_bit is not None:
            updates[do_bit] = False
        self._set_bits(updates)
        self._door_cmd_since = time.time()
        logger.info("Door close requested")

    def clear_door_open_command(self) -> None:
        """Drop the door-open command once the door is confirmed open, so
        it doesn't stay latched indefinitely. No-op (no CAN write) if it's
        already clear or the active layout has no DOOR_OPEN bit."""
        do_bit = Config.WRITE_LAYOUT.get(WriteSignal.DOOR_OPEN)
        if do_bit is None:
            return
        if self._write_data & (1 << do_bit):
            logger.info("Door open confirmed by IO - clearing DO command bit")
            self.set_bit(do_bit, False)
            self._door_cmd_since = None

    def clear_door_close_command(self) -> None:
        """Drop the door-close command once the door is confirmed closed.
        No-op (no CAN write) if it's already clear or the active layout
        has no DOOR_CLOSE bit."""
        dc_bit = Config.WRITE_LAYOUT.get(WriteSignal.DOOR_CLOSE)
        if dc_bit is None:
            return
        if self._write_data & (1 << dc_bit):
            logger.info("Door close confirmed by IO - clearing DC command bit")
            self.set_bit(dc_bit, False)
            self._door_cmd_since = None

    def release_outputs(self) -> None:
        """Zero the write register and transmit it unconditionally - even
        if it was already 0, the point is the frame actually on the wire,
        not the in-memory value (fix-spec W3). Used at startup (after a
        crash+restart, the in-memory register re-initializes to 0 but the
        controller may still be holding whatever was commanded before the
        crash until a fresh frame arrives) and at shutdown (release
        outputs before the provider stops)."""
        self.setData(0)

    def retransmit(self) -> None:
        """Re-send the current write register as-is - one frame, no bit
        changes (fix-spec W4). Used after link recovery: the controller
        may have power-cycled during the outage and would otherwise never
        learn the HMI's current write register until a new command
        happens to be issued - a latched EL/BUZ from an emergency would
        silently drop on the controller side."""
        logger.info("Link recovered - retransmitting write register 0x%X",
                    self._write_data)
        self.setData(self._write_data)

    def tick(self) -> None:
        """Periodic IO housekeeping - called once per state-machine update
        cycle.

        DO/DC pulse backstop: the confirmation-based clears
        (clear_door_*_command) stay the primary path, but if confirmation
        never arrives the command must not sit asserted in every TX frame
        forever - a level-triggered controller would keep re-driving the
        door. After Config.DOOR_CMD_PULSE seconds any still-asserted DO/DC
        is dropped in one combined write. Writes nothing when there is
        nothing to clear.

        TX heartbeat: with Config.TX_HEARTBEAT > 0, the current write
        register is retransmitted every N seconds so the controller can
        distinguish "HMI quiet" from "HMI dead". Disabled by default.
        """
        now = time.time()

        if (self._door_cmd_since is not None
                and now - self._door_cmd_since > Config.DOOR_CMD_PULSE):
            door_bit_names = {
                Config.WRITE_LAYOUT.get(WriteSignal.DOOR_OPEN): 'DO',
                Config.WRITE_LAYOUT.get(WriteSignal.DOOR_CLOSE): 'DC',
            }
            door_bit_names.pop(None, None)
            updates = {
                bit: False
                for bit in door_bit_names
                if self._write_data & (1 << bit)
            }
            self._door_cmd_since = None
            if updates:
                logger.info("Door command pulse elapsed - clearing %s",
                            ', '.join(door_bit_names[b] for b in updates))
                self._set_bits(updates)

        if (Config.TX_HEARTBEAT > 0
                and now - self._last_tx >= Config.TX_HEARTBEAT):
            logger.debug("TX heartbeat - retransmitting write register")
            self.setData(self._write_data)

    def tx_healthy(self) -> bool:
        """Whether the provider's recent write() attempts have been
        succeeding (fix-spec W5). True if the provider doesn't track
        this at all (e.g. FakeProvider in tests) - no signal to distrust."""
        fn = getattr(self.provider, 'tx_healthy', None)
        if fn is None:
            return True
        return fn()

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
        """Get raw binary string of the register for debugging"""
        data = self.getData()
        return f"0b{data:036b}"
