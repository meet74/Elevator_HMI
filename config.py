"""
Configuration management for Elevator HMI
Uses environment variables with sensible defaults
"""
import os
import logging


class Config:
    """Application configuration from environment variables"""

    # Database configuration
    DATABASE_TYPE = os.getenv('ELEVATOR_DB_TYPE', 'null')  # 'null' or 'sqlite'
    DATABASE_PATH = os.getenv('ELEVATOR_DB_PATH', 'elevator.db')

    # Logging configuration
    LOG_LEVEL = os.getenv('ELEVATOR_LOG_LEVEL', 'INFO').upper()
    LOG_TO_FILE = os.getenv('ELEVATOR_LOG_TO_FILE', 'false').lower() == 'true'
    LOG_DIR = os.getenv('ELEVATOR_LOG_DIR', 'logs')

    # Simulator configuration
    SIMULATOR_ENABLED = os.getenv('ELEVATOR_SIMULATOR', 'true').lower() == 'true'
    SIMULATOR_FLOOR_TIME = float(os.getenv('ELEVATOR_FLOOR_TIME', '1.5'))
    SIMULATOR_DOOR_TIME = float(os.getenv('ELEVATOR_DOOR_TIME', '1.5'))
    IO_PROVIDER = os.getenv('ELEVATOR_IO_PROVIDER', 'dummy').lower()

    # UI configuration
    DEFAULT_THEME = os.getenv('ELEVATOR_THEME', 'roy')
    FULLSCREEN = os.getenv('ELEVATOR_FULLSCREEN', 'true').lower() == 'true'

    @classmethod
    def get_log_level(cls):
        """Convert log level string to logging constant"""
        levels = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        return levels.get(cls.LOG_LEVEL, logging.INFO)

    @classmethod
    def summary(cls):
        """Return configuration summary for logging"""
        return {
            'database_type': cls.DATABASE_TYPE,
            'simulator_enabled': cls.SIMULATOR_ENABLED,
            'io_provider': cls.IO_PROVIDER,
            'log_level': cls.LOG_LEVEL,
            'default_theme': cls.DEFAULT_THEME
        }
