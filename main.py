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
from core.simulator import ControllerSimulator
from hardware.io_manager import IOManager
from hardware.dummy_provider import DummyProvider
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
        self.sm = ElevatorStateMachine(self.db)

        # IO Manager with dummy provider (swap DummyProvider for real hardware in prod)
        io_provider = self._create_io_provider()
        self.io_manager = IOManager(provider=io_provider)

        # Start simulator if enabled (for UI-driven state changes)
        if Config.SIMULATOR_ENABLED:
            logger.info("Starting simulator")
            self.simulator = ControllerSimulator(self.sm, self.db)
            self.simulator.start()
        else:
            logger.info("Simulator disabled")
            self.simulator = None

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
        settings = SettingsScreen(self.db, self.main_window, io_manager=self.io_manager)
        if settings.exec():
            self.main_window.refresh_settings()

    def show_wifi(self):
        """Show WiFi dialog"""
        wifi = WiFiDialog(self.main_window, self.db)
        wifi.exec()

    def _create_io_provider(self):
        """Create IO provider from configuration with safe fallback."""
        provider_name = Config.IO_PROVIDER
        if provider_name == 'dummy':
            logger.info("Initializing IO Manager with Dummy Provider")
            return DummyProvider()

        if provider_name == 'can':
            try:
                from hardware.can_provider import CANProvider
                logger.info(
                    "Initializing IO Manager with CAN Provider (channel=%s bitrate=%d)",
                    Config.CAN_CHANNEL, Config.CAN_BITRATE,
                )
                return CANProvider(
                    channel=Config.CAN_CHANNEL,
                    bitrate=Config.CAN_BITRATE,
                    rx_id=Config.CAN_RX_ID,
                    tx_id=Config.CAN_TX_ID,
                )
            except Exception as e:
                logger.error("Failed to initialise CAN provider: %s. Falling back to DummyProvider.", e)
                return DummyProvider()

        logger.warning(
            "Unknown IO provider '%s'. Falling back to DummyProvider.",
            provider_name
        )
        return DummyProvider()

    def _shutdown(self):
        """Cleanly stop background workers before process exit."""
        logger.info("Application shutting down...")
        if self.simulator is not None:
            self.simulator.stop()
            self.simulator.join(timeout=2.0)

        provider = getattr(self.io_manager, "provider", None)
        if provider is not None and hasattr(provider, "stop"):
            provider.stop()


if __name__ == '__main__':
    app = ElevatorApp()
    logger.info("Application started successfully")
    sys.exit(app.exec())