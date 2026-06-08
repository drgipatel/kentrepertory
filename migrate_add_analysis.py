"""
Migration: add `analysis` column to symptoms_excel.

Concatenates analysis columns in order: WIL, EMO, IU, MEM, DRE, RUP, COM, PG, PAR, PAP, PAG
Only includes non-empty values, separated by pipes.

Idempotent and safe:
  - ALTER TABLE ADD COLUMN only if missing.
  - Always takes a timestamped backup of the database first.
  - Re-running is fine; values are just recomputed.
"""

import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backups")
TABLE = "symptoms_excel"
COLUMN = "analysis"


def build_analysis(wil, emo, iu, mem, dre, rup, com, pg, par, pap, pag):
    """Build analysis string from individual columns in order."""
    fields = [wil, emo, iu, mem, dre, rup, com, pg, par, pap, pag]
    values = [str(f).strip() for f in fields if f and str(f).strip()]
    return '|'.join(values) if values else ''


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_analysis.{ts}.db")
    shutil.copy2(DB_PATH, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # 1) Idempotent column add
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        if COLUMN not in cols:
            cur.execute(f"ALTER TABLE {TABLE} ADD COLUMN {COLUMN} TEXT")
            print(f"Added column {TABLE}.{COLUMN}")
        else:
            print(f"Column {TABLE}.{COLUMN} already exists - will recompute")

        # 2) Backfill in a single transaction
        cur.execute(f"SELECT rowid, WIL, EMO, IU, MEM, DRE, RUP, COM, PG, PAR, PAP, PAG FROM {TABLE}")
        rows = cur.fetchall()
        print(f"Computing analysis for {len(rows):,} rows...")

        updates = []
        for r in rows:
            analysis = build_analysis(r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11])
            updates.append((analysis, r[0]))
        
        cur.executemany(
            f"UPDATE {TABLE} SET {COLUMN} = ? WHERE rowid = ?",
            updates,
        )
        conn.commit()
        print(f"Updated {len(updates):,} rows.")

        # 3) Distribution summary (count of non-empty vs empty)
        non_empty = sum(1 for a in updates if a[0])
        print(f"\nAnalysis distribution:")
        print(f"  Non-empty: {non_empty:,}")
        print(f"  Empty: {len(updates) - non_empty:,}")

        # 4) Sample rows
        print("\nSample rows with analysis:")
        for (analysis,) in cur.execute(
            f"SELECT {COLUMN} FROM {TABLE} WHERE {COLUMN} IS NOT NULL AND {COLUMN} != '' LIMIT 5"
        ).fetchall():
            print(f"  - {analysis}")

    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
