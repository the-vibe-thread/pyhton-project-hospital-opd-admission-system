import sqlite3
import os

# Define the base directory for data storage relative to this file
BASE_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data')

# Define the full path for the SQLite database file
DB_PATH = os.path.join(BASE_DIR, 'hospital_opd.db')

def connect():
    """
    Create data directory if it does not exist and
    return a connection to the SQLite database.
    """
    os.makedirs(BASE_DIR, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    """
    Initialize the database schema by creating 
    required tables if they don't exist.
    """
    with connect() as con:
        cur = con.cursor()

        # Patients table with date_registered
        cur.execute("""
            CREATE TABLE IF NOT EXISTS patients(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                dob TEXT,
                phone TEXT,
                address TEXT,
                date_registered TEXT
            )
        """)

        # Appointments table with additional fields
        cur.execute("""
            CREATE TABLE IF NOT EXISTS appointments(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER,
                name TEXT,
                date TEXT,
                phone TEXT,
                reason TEXT,
                registered INTEGER DEFAULT 0,
                doctor TEXT,
                slot TEXT,
                status TEXT DEFAULT 'QUEUED',
                FOREIGN KEY(patient_id) REFERENCES patients(id)
            )
        """)
        # Users table for authentication
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
        # Settings table for SMS and other config
        cur.execute("""
            CREATE TABLE IF NOT EXISTS settings(
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        # Ensure at least one (admin) user exists
        cur.execute("SELECT COUNT(*) FROM users")
        if cur.fetchone()[0] == 0:
            cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "opd123"))

        con.commit()

def get_sms_settings():
    """
    Returns all SMS-related settings as a dictionary.
    """
    with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT key, value FROM settings WHERE key LIKE 'sms_%'")
        result = dict(cur.fetchall())
        return result

def set_sms_settings(settings_dict):
    """
    Accepts a dict of SMS settings, stores each as key/value in the settings table.
    """
    with connect() as con:
        cur = con.cursor()
        for key, value in settings_dict.items():
            cur.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        con.commit()

def get_reminder_days():
    """
    Returns the reminder interval in days from settings, default 10.
    """
    with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT value FROM settings WHERE key='reminder_days'")
        row = cur.fetchone()
        try:
            return int(row[0])
        except Exception:
            return 10

def set_reminder_days(days):
    """
    Updates the reminder interval in days in settings.
    """
    with connect() as con:
        cur = con.cursor()
        cur.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", ('reminder_days', str(days)))
        con.commit()