import os
import sqlite3

def database_path():
    return os.getenv("DATABASE_PATH", "transfers.db")

def open_connection():
    conn = sqlite3.connect(database_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def get_db():
    conn = open_connection()
    try:
        yield conn
    finally:
        conn.close()