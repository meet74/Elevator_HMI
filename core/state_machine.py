# ============================================================================
# FILE: core/state_machine.py
# ============================================================================

from enum import Enum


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
    def __init__(self, db):
        self.db = db
        self.state = ElevatorState.DISCONNECTED
        self.floor = None
        self.target_floor = None
    
    def request_floor(self, floor):
        if self.state in [ElevatorState.IDLE, ElevatorState.DOOR_OPEN]:
            self.target_floor = floor
            self.db.send_command("floor", floor)
    
    def request_door_open(self):
        if self.state == ElevatorState.IDLE:
            self.db.send_command("open")
    
    def request_door_close(self):
        if self.state == ElevatorState.DOOR_OPEN:
            self.db.send_command("close")
    
    def request_emergency(self):
        self.db.send_command("emergency")
        self.state = ElevatorState.EMERGENCY
