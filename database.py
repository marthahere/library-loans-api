import sqlite3

DB = "library.db"

def get_connection():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")  # SQLite ignores foreign keys without this
    return conn

def create_tables():
    conn = get_connection()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        author TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS copies (
        id INTEGER PRIMARY KEY,
        book_id INTEGER NOT NULL REFERENCES books(id)
    );
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS loans (
        id INTEGER PRIMARY KEY,
        member_id INTEGER NOT NULL REFERENCES members(id),
        copy_id INTEGER NOT NULL REFERENCES copies(id),
        borrowed_at TEXT NOT NULL,
        due_date TEXT NOT NULL,
        returned_at TEXT
    );
    -- a copy can have only ONE loan where returned_at is NULL
    CREATE UNIQUE INDEX IF NOT EXISTS unique_active_loan
    ON loans(copy_id) WHERE returned_at IS NULL;
    """)
    conn.commit()
    conn.close()