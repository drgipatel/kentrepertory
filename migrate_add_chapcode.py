"""
Migration: add chapcode column to symptoms_excel.

chapcode = symptom number extracted from RCO_oldcode by removing CHPTNO prefix.
Then update chapter_symptom to use CHPTNO/chapcode format.

Idempotent and safe:
  - ALTER TABLE ADD COLUMN only if missing.
  - Always takes a timestamped backup of the database first.
  - Recomputes both chapcode and chapter_symptom on re-run.
"""

import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backups")
TABLE = "symptoms_excel"


def extract_chapcode(rco_oldcode, chptno):
    """Extract symptom number from RCO_oldcode by removing CHPTNO prefix.
    
    Example: RCO_oldcode=11204, CHPTNO=11 → remove "11" → "204"
    """
    try:
        rco_oldcode_str = str(rco_oldcode).strip()
        chptno_str = str(chptno).strip()
        
        if not rco_oldcode_str or not chptno_str:
            return None
        
        # Remove CHPTNO prefix from RCO_oldcode
        if rco_oldcode_str.startswith(chptno_str):
            chapcode = rco_oldcode_str[len(chptno_str):]
            return chapcode if chapcode else None
        return None
    except (ValueError, TypeError):
        return None


def build_chapter_symptom(chptno, chapcode):
    """Build chapter_symptom string in format CHPTNO/chapcode."""
    if chapcode is not None and chptno is not None:
        return f"{chptno}/{chapcode}"
    return None


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_chapcode.{ts}.db")
    shutil.copy2(DB_PATH, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # 1) Idempotent column add for chapcode
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        if "chapcode" not in cols:
            cur.execute(f"ALTER TABLE {TABLE} ADD COLUMN chapcode TEXT")
            print(f"Added column {TABLE}.chapcode")
        else:
            print(f"Column {TABLE}.chapcode already exists - will recompute")

        # 2) Backfill chapcode and recompute cha_sym
        cur.execute(f"SELECT rowid, CHPTNO, RCO_oldcode FROM {TABLE}")
        rows = cur.fetchall()
        print(f"Computing chapcode and cha_sym for {len(rows):,} rows...")

        updates = []
        for r in rows:
            rowid, chptno, rco_oldcode = r[0], r[1], r[2]
            chapcode = extract_chapcode(rco_oldcode, chptno)
            cha_sym = build_chapter_symptom(chptno, chapcode)
            updates.append((chapcode, cha_sym, rowid))
        
        cur.executemany(
            f"UPDATE {TABLE} SET chapcode = ?, cha_sym = ? WHERE rowid = ?",
            updates,
        )
        conn.commit()
        print(f"Updated {len(updates):,} rows.")

        # 3) Distribution summary
        non_empty_chapcode = sum(1 for c, _, _ in updates if c)
        non_empty_cha_sym = sum(1 for _, cs, _ in updates if cs)
        print(f"\nDistribution:")
        print(f"  chapcode (non-empty): {non_empty_chapcode:,}")
        print(f"  cha_sym (non-empty): {non_empty_cha_sym:,}")

        # 4) Sample rows
        print("\nSample rows:")
        for (cc, cs,) in cur.execute(
            f"SELECT chapcode, cha_sym FROM {TABLE} WHERE chapcode IS NOT NULL LIMIT 5"
        ).fetchall():
            print(f"  - chapcode: {cc}, cha_sym: {cs}")

    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
