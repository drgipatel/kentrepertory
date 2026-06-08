"""
Migration: rename chapter_symptom column to cha_sym in symptoms_excel.

Idempotent and safe:
  - ALTER TABLE RENAME COLUMN only if old column exists and new doesn't.
  - Always takes a timestamped backup of the database first.
"""

import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backups")
TABLE = "symptoms_excel"
OLD_COLUMN = "chapter_symptom"
NEW_COLUMN = "cha_sym"


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_rename_chapter_symptom.{ts}.db")
    shutil.copy2(DB_PATH, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # Check current columns
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        print(f"Current columns in {TABLE}: {len(cols)} total")

        # Rename column if old exists and new doesn't
        if OLD_COLUMN in cols and NEW_COLUMN not in cols:
            cur.execute(f'ALTER TABLE {TABLE} RENAME COLUMN "{OLD_COLUMN}" TO "{NEW_COLUMN}"')
            print(f"Renamed column {TABLE}.{OLD_COLUMN} to {NEW_COLUMN}")
        elif OLD_COLUMN not in cols:
            print(f"Column {TABLE}.{OLD_COLUMN} does not exist - skipping")
        elif NEW_COLUMN in cols:
            print(f"Column {TABLE}.{NEW_COLUMN} already exists - skipping")

        conn.commit()

        # Verify columns after rename
        new_cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        print(f"\nColumns after rename: {len(new_cols)} total")
        if OLD_COLUMN in cols and NEW_COLUMN in new_cols:
            print(f"Renamed: {OLD_COLUMN} → {NEW_COLUMN}")

    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
