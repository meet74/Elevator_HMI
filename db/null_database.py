from core.logging_config import get_logger

logger = get_logger('database')


class NullDatabase:
    """
    Null object pattern for database.
    Prevents need for commented-out code everywhere.
    """

    _DEFAULTS = {
        'theme': 'roy',
        'language': 'en',
        'admin_password': 'admin123',
    }

    def __init__(self):
        logger.info("="*50)
        logger.info("NULL DATABASE MODE")
        logger.info("="*50)
        logger.info("No SQLite dependency")
        logger.info("Settings stored in-memory")
        logger.info("Commands logged only")
        logger.info("="*50)
        self._settings: dict = {}

    def send_command(self, command_type, payload=None):
        """Log command instead of saving to database"""
        logger.debug(f"[DB] Command: {command_type} | Payload: {payload}")
        return None

    def get_setting(self, key):
        """Return in-memory setting, falling back to defaults"""
        if key in self._settings:
            return self._settings[key]
        return self._DEFAULTS.get(key, None)

    def set_setting(self, key, value):
        """Store setting in memory for this session"""
        self._settings[key] = value
        logger.debug(f"[DB] Setting: {key} = {value}")

    def verify_password(self, password):
        """Simple password check for dev"""
        return password == "admin123"
