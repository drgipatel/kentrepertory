"""
Migration: Restore RCO column to symptoms_excel for medicine linking.

The RCO column is needed to link symptoms to medicines via the medlist table.
This script adds the column back if it was dropped.
"""

import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backups")
TABLE = "symptoms_excel"
COLUMN = "RCO"


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_restore_rco.{ts}.db")
    shutil.copy2(DB_PATH, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # Check current columns
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        print(f"Current columns in {TABLE}: {len(cols)} total")

        # Add RCO column if it doesn't exist
        if COLUMN not in cols:
            cur.execute(f"ALTER TABLE {TABLE} ADD COLUMN {COLUMN} INTEGER")
            print(f"Added column {TABLE}.{COLUMN}")
        else:
            print(f"Column {TABLE}.{COLUMN} already exists - skipping")

        conn.commit()

        # Verify columns after add
        new_cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        print(f"\nColumns after add: {len(new_cols)} total")

    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
