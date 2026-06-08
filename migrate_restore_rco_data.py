"""
Migration: Restore RCO column data from backup.

This script restores the RCO column data from the backup taken before dropping the column.
"""

import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_PATH = os.path.join(os.path.dirname(__file__), "backups", "kent_repertory.before_drop_rco.20260522_100734.db")
TABLE = "symptoms_excel"
COLUMN = "RCO"


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")
    if not os.path.exists(BACKUP_PATH):
        raise SystemExit(f"Backup not found: {BACKUP_PATH}")

    conn = sqlite3.connect(DB_PATH)
    backup_conn = sqlite3.connect(BACKUP_PATH)
    cur = conn.cursor()
    backup_cur = backup_conn.cursor()
    try:
        # Get RCO data from backup
        backup_cur.execute(f"SELECT srno, {COLUMN} FROM {TABLE}")
        rco_data = {row[0]: row[1] for row in backup_cur.fetchall()}
        print(f"Found {len(rco_data):,} RCO values in backup")

        # Update current database
        cur.execute(f"SELECT srno FROM {TABLE}")
        rows = cur.fetchall()
        print(f"Updating {len(rows):,} rows in current database...")

        updates = 0
        for row in rows:
            srno = row[0]
            if srno in rco_data:
                cur.execute(f"UPDATE {TABLE} SET {COLUMN} = ? WHERE srno = ?", (rco_data[srno], srno))
                updates += 1

        conn.commit()
        print(f"Updated {updates:,} rows with RCO values")

        # Verify
        cur.execute(f"SELECT COUNT(*) FROM {TABLE} WHERE {COLUMN} IS NOT NULL")
        count = cur.fetchone()[0]
        print(f"Rows with RCO: {count:,}")

    finally:
        conn.close()
        backup_conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
