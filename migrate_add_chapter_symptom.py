"""
Migration: add chapter_symptom column to symptoms_excel.

Extracts chapter/symptom code from CHPTNO and RCO_oldcode.
Format: "CHPTNO/symptom_number"

RCO_oldcode is CHPTNO concatenated with symptom number.
Example: RCO_oldcode=238, CHPTNO=2 → symptom=38 → "2/38"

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
COLUMN = "chapter_symptom"


def extract_symptom_number(rco_oldcode, chptno):
    """Extract symptom number from RCO_oldcode.
    
    RCO_oldcode = CHPTNO concatenated with symptom number.
    Example: RCO_oldcode=238, CHPTNO=2 → symptom=38
    Formula: symptom = RCO_oldcode - CHPTNO * (10^(len(RCO_oldcode)-1))
    """
    try:
        rco_oldcode_str = str(rco_oldcode).strip()
        chptno_int = int(chptno) if chptno else 0
        
        if not rco_oldcode_str or chptno_int == 0:
            return None
        
        rco_oldcode_int = int(rco_oldcode_str)
        length = len(rco_oldcode_str)
        
        # Extract symptom number
        symptom = rco_oldcode_int - chptno_int * (10 ** (length - 1))
        
        return symptom
    except (ValueError, TypeError):
        return None


def build_chapter_symptom(chptno, rco_oldcode):
    """Build chapter_symptom string in format CHPTNO/symptom_number."""
    symptom = extract_symptom_number(rco_oldcode, chptno)
    if symptom is not None:
        return f"{chptno}/{symptom}"
    return None


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_chapter_symptom.{ts}.db")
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
        cur.execute(f"SELECT rowid, CHPTNO, RCO_oldcode FROM {TABLE}")
        rows = cur.fetchall()
        print(f"Computing chapter_symptom for {len(rows):,} rows...")

        updates = []
        for r in rows:
            chapter_symptom = build_chapter_symptom(r[1], r[2])
            updates.append((chapter_symptom, r[0]))
        
        cur.executemany(
            f"UPDATE {TABLE} SET {COLUMN} = ? WHERE rowid = ?",
            updates,
        )
        conn.commit()
        print(f"Updated {len(updates):,} rows.")

        # 3) Distribution summary
        non_empty = sum(1 for cs in updates if cs[0])
        print(f"\nChapter_symptom distribution:")
        print(f"  Non-empty: {non_empty:,}")
        print(f"  Empty: {len(updates) - non_empty:,}")

        # 4) Sample rows
        print("\nSample rows with chapter_symptom:")
        for (cs,) in cur.execute(
            f"SELECT {COLUMN} FROM {TABLE} WHERE {COLUMN} IS NOT NULL AND {COLUMN} != '' LIMIT 5"
        ).fetchall():
            print(f"  - {cs}")

    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
