import sqlite3
import sys
from pathlib import Path

DB_DIR = Path(__file__).parent

def init_db(path="transfers.db", with_seed=True):
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((DB_DIR / "schema.sql").read_text())
    if with_seed:
        conn.executescript((DB_DIR / "seed.sql").read_text())
    conn.commit()
    return conn

if __name__ == "__main__":
    init_db(sys.argv[1] if len(sys.argv) > 1 else "transfers.db")