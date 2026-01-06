import threading
import time
from core.state_machine import ElevatorState


class ControllerSimulator(threading.Thread):
    def __init__(self, sm, db):
        super().__init__(daemon=True)
        self.sm = sm
        self.db = db
        self.simulated_floor = 1
    
    def run(self):
        time.sleep(1)
        self.sm.state = ElevatorState.IDLE
        self.sm.floor = 1
        
        while True:
            commands = self.db.get_pending_commands()
            for cmd_id, cmd_type, payload in commands:
                if cmd_type == "floor":
                    self._simulate_movement(payload)
                elif cmd_type == "open":
                    self.sm.state = ElevatorState.DOOR_OPENING
                    time.sleep(1)
                    self.sm.state = ElevatorState.DOOR_OPEN
                elif cmd_type == "close":
                    self.sm.state = ElevatorState.DOOR_CLOSING
                    time.sleep(1)
                    self.sm.state = ElevatorState.IDLE
                
                self.db.mark_command_processed(cmd_id)
            time.sleep(0.5)
    
    def _simulate_movement(self, target):
        if self.simulated_floor == target:
            return
        
        self.sm.state = ElevatorState.DOOR_CLOSING
        time.sleep(1)
        
        direction = ElevatorState.MOVING_UP if target > self.simulated_floor else ElevatorState.MOVING_DOWN
        self.sm.state = direction
        
        while self.simulated_floor != target:
            time.sleep(1.5)
            self.simulated_floor += 1 if target > self.simulated_floor else -1
            self.sm.floor = self.simulated_floor
        
        self.sm.state = ElevatorState.LEVELING
        time.sleep(0.5)
        self.sm.state = ElevatorState.DOOR_OPENING
        time.sleep(1)
        self.sm.state = ElevatorState.DOOR_OPEN