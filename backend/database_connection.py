import sqlite3
import os

import sqlite3
import os

# Use a single canonical DB file located in the repo's `database/` folder.
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DB_NAME = os.path.join(BASE_DIR, 'database', 'internship.db')

# Public API
__all__ = [
    "get_db_connection",
    "create_tables",
    "execute",
    "execute_many",
    "execute_query",
]


def get_db_connection():
    """Creates a connection to the SQLite database (canonical path)."""
    conn = sqlite3.connect(_get_db_path())
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn


def create_tables():
    """Creates all required tables if they do not already exist."""
    conn = get_db_connection()
    cur = conn.cursor()

    # Users Table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Internships Table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS internships(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            stipend TEXT,
            duration TEXT,
            description TEXT
        )
    """)

    # Applications Table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS applications(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            internship_id INTEGER,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(internship_id) REFERENCES internships(id)
        )
    """)

    conn.commit()
    conn.close()


def _get_db_path():
    """Return the canonical DB path used by this module."""
    return (
        globals().get("DB_NAME")
        or globals().get("DB_PATH")
        or globals().get("DB_FILE")
        or os.path.join(BASE_DIR, 'database', 'internship.db')
    )


def _connect():
    conn = sqlite3.connect(_get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def execute(query, params=None, fetch=True):
    """
    Execute a single query.
    - fetch=True: returns list(sqlite3.Row)
    - fetch=False: commits and returns lastrowid
    """
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(query, params or ())
        if fetch:
            return cur.fetchall()
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def execute_many(query, seq_of_params, fetch=False):
    """
    Execute many (executemany). By default commits and returns None.
    """
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.executemany(query, seq_of_params)
        if fetch:
            return cur.fetchall()
        conn.commit()
    finally:
        conn.close()


def execute_query(query, params=None):
    """
    Execute a single query (INSERT/UPDATE/DELETE or anything that needs commit).
    Returns cursor.lastrowid for INSERTs, otherwise None.
    """
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(query, params or ())
        conn.commit()
        lastrowid = getattr(cur, "lastrowid", None)
        cur.close()
        return lastrowid
    finally:
        conn.close()


if __name__ == "__main__":
    print("📌 Creating database tables...")
    create_tables()
    print("✅ Database setup complete!")
