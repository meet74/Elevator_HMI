import sqlite3
import hashlib


class Database:
    def __init__(self, db_path="elevator.db"):
        self.db_path = db_path
        self._init_tables()

    def _init_tables(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')

        cursor.execute("INSERT OR IGNORE INTO settings VALUES ('theme', 'dark')")
        cursor.execute("INSERT OR IGNORE INTO settings VALUES ('language', 'en')")
        cursor.execute("INSERT OR IGNORE INTO settings VALUES ('admin_password', ?)",
                      (hashlib.sha256('admin123'.encode()).hexdigest(),))

        conn.commit()
        conn.close()

    def get_setting(self, key):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    
    def set_setting(self, key, value):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (key, value))
        conn.commit()
        conn.close()
    
    def verify_password(self, password):
        stored = self.get_setting('admin_password')
        return stored == hashlib.sha256(password.encode()).hexdigest()