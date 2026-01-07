import threading
import time
from core.state_machine import ElevatorState


class ControllerSimulator(threading.Thread):
    """
    SIMPLIFIED DUMMY ELEVATOR SIMULATOR (NO DATABASE)
    Works directly with state machine
    """
    
    def __init__(self, sm, db=None):
        super().__init__(daemon=True)
        self.sm = sm
        # self.db = db  # COMMENTED OUT
        self.simulated_floor = 1
        self.running = True
        self.last_target = None
        self.processing = False  # Prevent multiple simultaneous movements
        
        print("\n" + "="*50)
        print("🏢 SIMPLE ELEVATOR SIMULATOR STARTED")
        print("="*50)
        print("✓ NO DATABASE - Direct state changes")
        print("✓ Simulating 4-floor elevator")
        print("✓ Click buttons to test UI")
        print("="*50 + "\n")
    
    def run(self):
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
                    print("🚪 Opening doors...")
                    time.sleep(1.5)
                    self.sm.state = ElevatorState.DOOR_OPEN
                    print("✓ Doors opened\n")
                
                # Handle door closing state
                elif self.sm.state == ElevatorState.DOOR_CLOSING and not self.processing:
                    print("🚪 Closing doors...")
                    time.sleep(1.5)
                    self.sm.state = ElevatorState.IDLE
                    print("✓ Doors closed\n")
                
                time.sleep(0.2)  # Check every 200ms
            except Exception as e:
                print(f"❌ Simulator error: {e}")
                self.processing = False
    
    def _simulate_movement(self, target):
        """Simulate realistic elevator movement"""
        if self.simulated_floor == target:
            print(f"ℹ️  Already at Floor {target}")
            self.sm.target_floor = None
            self.last_target = None
            return
        
        print(f"\n🎯 Moving to Floor {target}")
        print(f"📍 Current: Floor {self.simulated_floor}")
        
        # Close door if open
        if self.sm.state == ElevatorState.DOOR_OPEN:
            print("🚪 Closing doors first...")
            self.sm.state = ElevatorState.DOOR_CLOSING
            time.sleep(1.5)
            self.sm.state = ElevatorState.IDLE
        
        # Determine direction
        if target > self.simulated_floor:
            direction = ElevatorState.MOVING_UP
            print("⬆️  Moving UP")
        else:
            direction = ElevatorState.MOVING_DOWN
            print("⬇️  Moving DOWN")
        
        self.sm.state = direction
        
        # Move floor by floor
        while self.simulated_floor != target and self.sm.state not in [ElevatorState.EMERGENCY, ElevatorState.FAULT]:
            time.sleep(1.5)  # Time per floor
            
            if target > self.simulated_floor:
                self.simulated_floor += 1
            else:
                self.simulated_floor -= 1
            
            self.sm.floor = self.simulated_floor
            print(f"📍 Passing Floor {self.simulated_floor}...")
        
        # Check if emergency or fault
        if self.sm.state in [ElevatorState.EMERGENCY, ElevatorState.FAULT]:
            print("⚠️  Movement stopped by emergency/fault")
            self.last_target = None
            self.sm.target_floor = None
            return
        
        # Leveling
        print("⚖️  Leveling...")
        self.sm.state = ElevatorState.LEVELING
        time.sleep(0.8)
        
        # Open door
        print("🚪 Opening doors...")
        self.sm.state = ElevatorState.DOOR_OPENING
        time.sleep(1.5)
        
        print(f"✅ Arrived at Floor {target}\n")
        self.sm.state = ElevatorState.DOOR_OPEN
        
        # Clear target floor
        self.sm.target_floor = None
        self.last_target = None
        
        # Auto-close after 3 seconds
        time.sleep(3)
        if self.sm.state == ElevatorState.DOOR_OPEN:
            print("🚪 Auto-closing...")
            self.sm.state = ElevatorState.DOOR_CLOSING
            time.sleep(1.5)
            self.sm.state = ElevatorState.IDLE
            print("✓ Ready for next command\n")
    
    def stop(self):
        """Stop the simulator"""
        self.running = False
        print("\n🛑 Simulator stopped\n")