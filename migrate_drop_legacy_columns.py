"""
Migration: DROP legacy columns from symptoms_excel.

Drops columns: urlCalc Copy, urlCalc, symptoms_id, size, type, quality

Idempotent and safe:
  - ALTER TABLE DROP COLUMN only if column exists.
  - Always takes a timestamped backup of the database first.
"""

import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backups")
TABLE = "symptoms_excel"
COLUMNS = ["urlCalc Copy", "urlCalc", "symptoms_id", "size", "type", "quality"]


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_drop_legacy.{ts}.db")
    shutil.copy2(DB_PATH, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # Check current columns
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        print(f"Current columns in {TABLE}: {len(cols)} total")

        # Drop each column if it exists
        for col in COLUMNS:
            if col in cols:
                cur.execute(f'ALTER TABLE {TABLE} DROP COLUMN "{col}"')
                print(f"Dropped column {TABLE}.{col}")
            else:
                print(f"Column {TABLE}.{col} does not exist - skipping")

        conn.commit()

        # Verify columns after drop
        new_cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        print(f"\nColumns after drop: {len(new_cols)} total")
        print(f"Removed: {set(cols) - set(new_cols)}")

    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
