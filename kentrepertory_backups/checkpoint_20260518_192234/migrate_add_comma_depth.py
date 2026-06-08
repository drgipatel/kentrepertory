"""
Migration: add `comma_depth` column to symptoms_excel.

Rule for computing depth (per user spec):
  1. Strip any parenthetical content (cross-references like "(See ...)").
  2. Take only the portion before the first ':' (if any).
  3. Count commas, then subtract any '.,' patterns (abbreviation+comma like
     'amel.,', 'a.m.,').

Idempotent and safe:
  - ALTER TABLE ADD COLUMN only if missing.
  - Always takes a timestamped backup of the database first.
  - Re-running is fine; values are just recomputed.
"""

import os
import re
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backups")
TABLE = "symptoms_excel"
COLUMN = "comma_depth"


def comma_depth(rubric: str) -> int:
    if not rubric:
        return 0
    s = re.sub(r"\([^)]*\)", "", rubric)        # strip (cross-refs)
    s = s.split(":", 1)[0]                        # head before first ':'
    total = s.count(",")
    period_commas = len(re.findall(r"\.,", s))
    return total - period_commas


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_comma_depth.{ts}.db")
    shutil.copy2(DB_PATH, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # 1) Idempotent column add
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        if COLUMN not in cols:
            cur.execute(f"ALTER TABLE {TABLE} ADD COLUMN {COLUMN} INTEGER DEFAULT 0")
            print(f"Added column {TABLE}.{COLUMN}")
        else:
            print(f"Column {TABLE}.{COLUMN} already exists - will recompute")

        # 2) Backfill in a single transaction
        cur.execute(f"SELECT rowid, RUBRIC FROM {TABLE}")
        rows = cur.fetchall()
        print(f"Computing depth for {len(rows):,} rows...")

        updates = [(comma_depth(r[1] or ""), r[0]) for r in rows]
        cur.executemany(
            f"UPDATE {TABLE} SET {COLUMN} = ? WHERE rowid = ?",
            updates,
        )
        conn.commit()
        print(f"Updated {len(updates):,} rows.")

        # 3) Distribution summary
        dist = cur.execute(
            f"SELECT {COLUMN}, COUNT(*) FROM {TABLE} GROUP BY {COLUMN} ORDER BY {COLUMN}"
        ).fetchall()
        print("\nDepth distribution:")
        for d, n in dist:
            print(f"  depth {d:>2}: {n:>6,} rows")

        # 4) Sanity check - print 3 examples per depth (up to 6)
        print("\nSample rows per depth:")
        for d, _ in dist[:7]:
            print(f"\n  depth={d}")
            for (r,) in cur.execute(
                f"SELECT RUBRIC FROM {TABLE} WHERE {COLUMN} = ? AND RUBRIC IS NOT NULL LIMIT 2",
                (d,),
            ).fetchall():
                short = r if len(r) <= 100 else r[:97] + "..."
                print(f"    - {short}")
    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
