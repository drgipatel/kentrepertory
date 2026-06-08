"""
Migration: add a dedicated KP column to symptoms_excel.

- Adds column `KP` (TEXT) if it doesn't exist.
- Extracts "KP-N" from RUBRIC (regex) and stores the matched value in KP.
- Strips the trailing " : KP-N" from RUBRIC so the rubric text is clean.
- Idempotent: safe to run multiple times.

Run:
    python migrate_add_kp_column.py
"""
import sqlite3
import re

DB_PATH = "kent_repertory.db"
KP_PATTERN = re.compile(r"\s*:\s*(KP-\d+)\s*$")  # match trailing " : KP-N"


def column_exists(cursor: sqlite3.Cursor, table: str, column: str) -> bool:
    cursor.execute(f'PRAGMA table_info("{table}")')
    return any(row[1] == column for row in cursor.fetchall())


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    table = "symptoms_excel"
    print(f"Working on table: {table}")

    # 1) Add column if missing
    if not column_exists(cursor, table, "KP"):
        print("Adding column KP TEXT ...")
        cursor.execute(f'ALTER TABLE "{table}" ADD COLUMN KP TEXT')
        conn.commit()
    else:
        print("Column KP already exists - skipping ALTER")

    # 2) Backfill KP and clean RUBRIC
    cursor.execute(f'SELECT symptoms_id, RUBRIC FROM "{table}"')
    rows = cursor.fetchall()
    print(f"Scanning {len(rows)} rows ...")

    updates = []
    matched = 0
    already_clean = 0
    for sid, rubric in rows:
        if not rubric:
            continue
        m = KP_PATTERN.search(rubric)
        if m:
            kp = m.group(1)
            cleaned = KP_PATTERN.sub("", rubric).rstrip()
            updates.append((kp, cleaned, sid))
            matched += 1
        else:
            already_clean += 1

    print(f"  found KP suffix: {matched}")
    print(f"  already clean / no KP: {already_clean}")

    if updates:
        cursor.executemany(
            f'UPDATE "{table}" SET KP = ?, RUBRIC = ? WHERE symptoms_id = ?',
            updates,
        )
        conn.commit()
        print(f"Updated {len(updates)} rows")

    # 3) Verify with a sample
    cursor.execute(
        f'SELECT symptoms_id, RUBRIC, KP FROM "{table}" '
        f'WHERE CHAPTER = "MIND" ORDER BY srno LIMIT 3'
    )
    print("\nSample after migration:")
    for r in cursor.fetchall():
        print(" ", r)

    conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
