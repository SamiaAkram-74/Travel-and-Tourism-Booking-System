"""Check the bundled SQLite database without changing it."""
from pathlib import Path
import sqlite3
path=Path(__file__).resolve().parent/"database"/"travel.db"
with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as db:
    integrity=db.execute("PRAGMA integrity_check").fetchone()[0]
    violations=db.execute("PRAGMA foreign_key_check").fetchall()
    print("Integrity:",integrity,"| Foreign-key violations:",len(violations))
    for table in ("users","tours","hotels","flights","bookings"):
        print(table,db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
    assert integrity=="ok" and not violations
