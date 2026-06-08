"""
Migration: DROP symptoms_full table.

Idempotent and safe:
  - DROP TABLE only if table exists.
  - Always takes a timestamped backup of the database first.
"""

import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backups")
TABLE = "symptoms_full"


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_drop_symptoms_full.{ts}.db")
    shutil.copy2(DB_PATH, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # Check if table exists
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (TABLE,))
        exists = cur.fetchone()
        
        if exists:
            cur.execute(f'DROP TABLE "{TABLE}"')
            print(f"Dropped table {TABLE}")
        else:
            print(f"Table {TABLE} does not exist - skipping")

        conn.commit()

        # Verify table list after drop
        tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
        print(f"\nTables after drop: {len(tables)} total")
        if TABLE in tables:
            print(f"ERROR: {TABLE} still exists")
        else:
            print(f"Confirmed: {TABLE} removed")

    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
