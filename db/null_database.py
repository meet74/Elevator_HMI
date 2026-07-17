import hashlib
import os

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
        """Dev-only password check - no hardcoded literal in source.

        A password set this session via set_setting('admin_password',
        sha256) wins; otherwise the expected password comes from the
        ELEVATOR_DEV_ADMIN_PASSWORD env var. With neither present, admin
        login is simply disabled in dev.
        """
        stored = self._settings.get('admin_password')
        if stored is not None:
            return stored == hashlib.sha256(password.encode()).hexdigest()
        expected = os.getenv('ELEVATOR_DEV_ADMIN_PASSWORD')
        return bool(expected) and password == expected
