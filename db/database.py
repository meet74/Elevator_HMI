import sqlite3
import hashlib
from datetime import datetime


class Database:
    def __init__(self, db_path="elevator.db"):
        self.db_path = db_path
        self._init_tables()
    
    def _init_tables(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS commands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                command_type TEXT,
                payload INTEGER,
                binary_data TEXT,
                processed INTEGER DEFAULT 0
            )
        ''')
        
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
    
    def send_command(self, command_type, payload=None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if command_type == "floor":
            cmd_bits, data_bits = 0b0000, payload & 0b1111
        elif command_type == "open":
            cmd_bits, data_bits = 0b0001, 0b0000
        elif command_type == "close":
            cmd_bits, data_bits = 0b0010, 0b0000
        elif command_type == "emergency":
            cmd_bits, data_bits = 0b0011, 0b0000
        else:
            return None
        
        binary_data = format((cmd_bits << 4) | data_bits, '08b')
        
        cursor.execute('''
            INSERT INTO commands (timestamp, command_type, payload, binary_data)
            VALUES (?, ?, ?, ?)
        ''', (datetime.now().isoformat(), command_type, payload, binary_data))
        
        conn.commit()
        conn.close()
        return binary_data
    
    def get_pending_commands(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, command_type, payload FROM commands WHERE processed = 0")
        result = cursor.fetchall()
        conn.close()
        return result
    
    def mark_command_processed(self, cmd_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE commands SET processed = 1 WHERE id = ?", (cmd_id,))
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