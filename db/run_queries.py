import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent.parent

conn = sqlite3.connect(ROOT / "transfers.db")
conn.row_factory = sqlite3.Row
statements = (ROOT / "db" / "queries.sql").read_text().split(";")
number = 0
for statement in statements:
    if statement.strip():
        number += 1
        print(f"Query {number}")
        for row in conn.execute(statement).fetchall():
            print(dict(row))
        print()