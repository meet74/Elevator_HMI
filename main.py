# ============================================================================
# FILE: main.py (Root directory)
# ============================================================================
import sys
from PySide6.QtWidgets import QApplication

from config import Config
from core.logging_config import setup_logging, get_logger
from db.database import Database
from db.null_database import NullDatabase
from core.state_machine import ElevatorStateMachine
from hardware.can_provider import CANProvider
from hardware.io_manager import IOManager
from ui.main_screen import MainScreen
from ui.settings import SettingsScreen
from ui.wifi_dialog import WiFiDialog
from ui.splash_screen import SplashScreen

# Setup logging first
setup_logging(
    level=Config.get_log_level(),
    log_to_file=Config.LOG_TO_FILE,
    log_dir=Config.LOG_DIR
)
logger = get_logger('main') 


class ElevatorApp(QApplication):
    def __init__(self):
        super().__init__(sys.argv)

        # Log configuration
        logger.info("="*60)
        logger.info("ELEVATOR HMI STARTING")
        logger.info("="*60)
        for key, value in Config.summary().items():
            logger.info(f"{key}: {value}")
        logger.info("="*60)

        # Show splash immediately
        self.splash = SplashScreen(duration_ms=3000)
        self.splash.finished.connect(self._on_splash_done)
        self.splash.start()
        self.processEvents()

        # Initialize database based on config
        if Config.DATABASE_TYPE == 'sqlite':
            logger.info(f"Using SQLite database: {Config.DATABASE_PATH}")
            self.db = Database(Config.DATABASE_PATH)
        else:
            logger.info("Using Null database (no persistence)")
            self.db = NullDatabase()

        # State machine
        self.sm = ElevatorStateMachine()

        # IO Manager — always uses CAN provider
        self.io_manager = IOManager(provider=self._create_can_provider())

        # Crash/restart hygiene (fix-spec W3): after a crash+systemd
        # restart, the in-memory write register re-initializes to 0 but
        # nothing has actually gone out on the wire yet - the controller
        # may still be holding whatever was commanded before the crash
        # until a fresh frame arrives. Must not prevent startup if the
        # bus is briefly unavailable.
        try:
            self.io_manager.release_outputs()
        except Exception:
            logger.exception("Failed to release outputs at startup")

        # Ensure clean shutdown for background threads/resources
        self.aboutToQuit.connect(self._shutdown)

        # Build main window (hidden until splash finishes)
        self.main_window = MainScreen(
            self.sm,
            self.db,
            self.show_settings,
            self.show_wifi,
            self.io_manager
        )

    def _on_splash_done(self):
        """Reveal main window once splash has finished."""
        if Config.FULLSCREEN:
            self.main_window.showFullScreen()
        else:
            self.main_window.show()

    def show_settings(self):
        """Show settings dialog"""
        settings = SettingsScreen(self.db, self.main_window,
                                  io_manager=self.io_manager, sm=self.sm)
        if settings.exec():
            self.main_window.refresh_settings()

    def show_wifi(self):
        """Show WiFi dialog"""
        wifi = WiFiDialog(self.main_window, self.db)
        wifi.exec()

    def _create_can_provider(self) -> CANProvider:
        logger.info(
            "Initializing CAN Provider (channel=%s bitrate=%d rx=0x%X tx=0x%X)",
            Config.CAN_CHANNEL, Config.CAN_BITRATE, Config.CAN_RX_ID, Config.CAN_TX_ID,
        )
        return CANProvider(
            channel=Config.CAN_CHANNEL,
            bitrate=Config.CAN_BITRATE,
            rx_id=Config.CAN_RX_ID,
            tx_id=Config.CAN_TX_ID,
        )

    def _shutdown(self):
        """Cleanly stop background workers before process exit."""
        logger.info("Application shutting down...")
        try:
            self.io_manager.release_outputs()
        except Exception:
            logger.exception("Failed to release outputs at shutdown")
        if hasattr(self.io_manager.provider, "stop"):
            self.io_manager.provider.stop()


if __name__ == '__main__':
    app = ElevatorApp()
    logger.info("Application started successfully")
    sys.exit(app.exec())