# Open questions for the hardware / firmware team

These three questions block final integration. The HMI implements both
possible answers behind config flags where feasible and logs a prominent
startup warning for each until it is confirmed. Take this document to
the hardware team, run the bench tests, and record the answers here.

---

## Q1. UL/DL semantics: continuous during travel, or leveling-zone pulses?

**Why it matters.** The IO list implies UL/DL are leveling sensors that
pulse near floors ("Floor 1..4 Ready + UL==1 or DL==1 more than 15 sec →
Leveling fault"), while direction during travel is implied by "Floor
Ready + 1C…4C → going up or down". The HMI currently treats UL=1 as
continuous MOVING_UP. If UL/DL only assert near landings, the screen
will show IDLE during most of travel.

**Question for the hardware team.** Are UL/DL asserted continuously for
the whole trip, or only in the leveling zone?

**Bench test.**
1. Put the car at floor 1, request floor 4 from the HMI.
2. While the car travels, watch the raw 0x100 frames (cangaroo or
   `candump can0`) — specifically bit 5 (UL).
3. If UL stays 1 from departure until the floor-4 door zone: continuous
   → current HMI behavior is correct.
4. If UL only asserts in the last part of the approach: pulse semantics
   → the HMI must derive "moving" from pending car calls instead;
   report back so that change can be scheduled.

**Affects.** Direction display during travel; leveling-fault detection
(Issue 1) and motion timeout (Issue 2) already work under either answer.

**Status: UNCONFIRMED** — startup warning logged by the state machine.

---

## Q2. STM32 byte order on the wire

**Why it matters.** The HMI decodes frames big-endian
(`struct.unpack('>Q')`, MSC1 expected in byte[7]). If firmware does
`memcpy(frame.data, &reg, 8)` on a little-endian Cortex-M, MSC1 arrives
in byte[0] and every bit the HMI reads is mirrored.

**Bench test (run on FIRST hardware contact, before anything else).**
1. Have the controller send a frame on 0x100 with ONLY MSC1 set in its
   register.
2. Watch the HMI log (`ELEVATOR_LOG_LEVEL=INFO`). It must print
   `bits=[MSC1]`.
3. If it prints `bits=[SPARE-35]` or nothing: the wire is little-endian
   → set `ELEVATOR_CAN_BYTE_ORDER=little` (in run_can.sh) and repeat;
   it must then print `bits=[MSC1]`.

**Config.** `ELEVATOR_CAN_BYTE_ORDER` = `big` (default) or `little`.
Applies to RX decode and TX pack together.

**Status: UNCONFIRMED** — startup warning logged by the CAN provider.

---

## Q3. Write-frame bit positions for 1C-4C, BUZ — and the invented DC/DO

**Why it matters.** The IO list write table shows two candidate
positions for the car-call and buzzer bits: bits 24-28 per the shift
column, bits 0-4 per the "?" column. The HMI sends at **24-28**. If
firmware expects 0-4, every car call lands on MSC1/MSC/GC1/GC/DZ
instead. Additionally, DC (bit 20) and DO (bit 21) are HMI inventions
borrowed from spares and appear in no firmware document.

**Questions for the firmware team.**
1. Which bit positions does firmware read for 1C, 2C, 3C, 4C, BUZ —
   24-28 or 0-4?
2. Are the car-call bits edge- or level-triggered? (Determines whether
   the HMI may add a pulse backstop to car calls like it has for DO/DC —
   see the TODO(Q3) in `hardware/io_manager.py`.)
3. Will firmware accept DC/DO door commands on bits 20/21, or allocate
   different spares?
4. Can firmware allocate a spare (e.g. SPARE_22) as a real
   door-position feedback bit? The HMI is ready via
   `ELEVATOR_DOOR_POS_BIT` (Issue 6).

**Bench test.**
1. Press floor-2 call on the HMI; capture the 0x101 frame.
2. Firmware confirms which byte/bit it saw change and whether its
   car-call input for floor 2 registered.
3. Repeat for BUZ via the emergency button.

**As of fix-spec W1-W8, both candidate positions are implemented behind
`ELEVATOR_WRITE_BIT_LAYOUT` (`mirror` = 24-28/20-21/19, matching the
above; `compact` = 0-4, with DC/DO/EL left unassigned pending firmware
spares - see `hardware/io_map.py` `WriteSignal` /
`WRITE_LAYOUT_MIRROR` / `WRITE_LAYOUT_COMPACT`) instead of the HMI
guessing one.** The dedicated bench instrument for this question is
`tools/write_console.py` (mirror of `tools/read_console.py`, opposite
direction - the HMI transmits one signal at a time, Cangaroo watches
0x101) plus the generated expected-bytes reference in
`docs/write_bench.md` (`scripts/gen_write_bench_doc.py`, both layouts,
both byte orders). Run the bench procedure there, then:

**Decision procedure.** Whichever layout makes Cangaroo's byte match
what firmware confirms it reads gets recorded here as CONFIRMED, and
`ELEVATOR_WRITE_BIT_LAYOUT` is set accordingly in `run_can.sh`.

**Status: UNCONFIRMED** — startup warning logged by the IO manager; do
not run write-path testing against a live car until answered.

---

## Also flagged (no question, just awareness)

- `docs/io_map_corrected.md` is the corrected, code-generated IO map;
  the original IO list txt has clerical errors (duplicate index 22,
  IO-num column off by one from 1C, `(1<<32)` labeled IO 31).
- `Config.MOTION_TIMEOUT` defaults to a 20s placeholder — confirm the
  real max single-run travel time for the 4-floor car (Issue 2).
- The old hardcoded admin credentials remain in git history; the
  password has been moved to the database/env (Issue 16). Rotating the
  password is the mitigation; a history rewrite is optional.
