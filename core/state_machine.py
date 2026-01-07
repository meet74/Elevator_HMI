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
    """Core state machine for elevator HMI - NO DATABASE VERSION"""
    
    def __init__(self, db=None):
        # self.db = db  # COMMENTED OUT - No database
        self.state = ElevatorState.IDLE  # Start as IDLE for testing
        self.floor = 1  # Start at floor 1
        self.target_floor = None
        self.last_heartbeat = None
        
        print("\n✓ State Machine initialized (NO DATABASE)")
        print(f"✓ Current Floor: {self.floor}")
        print(f"✓ State: {self.state.value}\n")
    
    def request_floor(self, floor):
        """Request to go to specific floor - DIRECT STATE CHANGE"""
        print(f"\n🔵 UI Request: Go to Floor {floor}")
        
        # Check if we can request floor
        if self.state not in [ElevatorState.IDLE, ElevatorState.DOOR_OPEN]:
            print(f"❌ Cannot request floor - State: {self.state.value}")
            return
        
        # Check if already at target
        if self.floor == floor:
            print(f"ℹ️  Already at Floor {floor}")
            return
        
        # Set target (no database call)
        self.target_floor = floor
        # self.db.send_command("floor", floor)  # COMMENTED OUT
        print(f"✓ Target floor set: {floor}")
        print(f"ℹ️  Database command skipped (simplified mode)")
    
    def request_door_open(self):
        """Request door open - DIRECT STATE CHANGE"""
        print(f"\n🔵 UI Request: Open Door")
        
        if self.state == ElevatorState.IDLE:
            # Direct state change instead of database
            self.state = ElevatorState.DOOR_OPENING
            print(f"✓ State changed to: DOOR_OPENING")
            # self.db.send_command("open")  # COMMENTED OUT
        else:
            print(f"❌ Cannot open door - State: {self.state.value}")
    
    def request_door_close(self):
        """Request door close - DIRECT STATE CHANGE"""
        print(f"\n🔵 UI Request: Close Door")
        
        if self.state == ElevatorState.DOOR_OPEN:
            # Direct state change instead of database
            self.state = ElevatorState.DOOR_CLOSING
            print(f"✓ State changed to: DOOR_CLOSING")
            # self.db.send_command("close")  # COMMENTED OUT
        else:
            print(f"❌ Cannot close door - State: {self.state.value}")
    
    def request_emergency(self):
        """Emergency stop request - DIRECT STATE CHANGE"""
        print(f"\n🔴 EMERGENCY REQUEST")
        # self.db.send_command("emergency")  # COMMENTED OUT
        self.state = ElevatorState.EMERGENCY
        self.target_floor = None
        print(f"✓ Emergency activated - State: {self.state.value}")
    
    def update_from_controller(self, state, floor):
        """Update state from controller feedback"""
        self.state = state
        self.floor = floor