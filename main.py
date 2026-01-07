# ============================================================================
# FILE: main.py (Root directory)
# ============================================================================
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from db.database import Database
from core.state_machine import ElevatorStateMachine
from core.simulator import ControllerSimulator
from ui.main_screen import MainScreen
from ui.settings import SettingsScreen
from ui.wifi_dialog import WiFiDialog
from ui.auth_dialog import AuthDialog


class ElevatorApp(QApplication):
    def __init__(self):
        super().__init__(sys.argv)
        
        # Core components
        self.db = Database()
        self.sm = ElevatorStateMachine(self.db)
        
        # Start simulator (DEV MODE - remove for production)
        self.simulator = ControllerSimulator(self.sm, self.db)
        self.simulator.start()
        
        # Main window
        self.main_window = MainScreen(
            self.sm, 
            self.db,
            self.show_settings,
            self.show_wifi
        )
        self.main_window.showFullScreen()
    
    def show_settings(self):
        """Show settings dialog after authentication"""
        settings = SettingsScreen(self.db, self.main_window)
        # auth = AuthDialog(self.db, self.main_window)
        # if auth.exec():
        #     settings = SettingsScreen(self.db, self.main_window)
        if settings.exec():
            self.main_window.refresh_theme()
    
    def show_wifi(self):
        """Show WiFi dialog"""
        wifi = WiFiDialog(self.main_window)
        wifi.exec()


if __name__ == '__main__':
    app = ElevatorApp()
    sys.exit(app.exec())
