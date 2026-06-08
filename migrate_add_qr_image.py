"""
Migration: Add qr_image column to symptoms_excel for pre-generated QR codes.

This script:
1. Adds a TEXT column to store base64-encoded QR code images
2. Generates QR codes for all records using cha_sym values
3. Stores QR codes at 100x100 pixels for good print quality
4. Can be scaled down in CSS for display (e.g., 7mm x 7mm)
"""

import os
import shutil
import sqlite3
from datetime import datetime
import qrcode
from io import BytesIO
import base64

DB_PATH = os.path.join(os.path.dirname(__file__), "kent_repertory.db")
BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backups")
TABLE = "symptoms_excel"
COLUMN = "qr_image"
QR_SIZE = 100  # Standard size for good print quality


def generate_qr_base64(text, size=100):
    """Generate QR code as base64-encoded PNG string."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=2,
    )
    qr.add_data(text)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img = img.resize((size, size))
    
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    return img_str


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise SystemExit(f"DB not found: {DB_PATH}")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(BACKUP_DIR, f"kent_repertory.before_add_qr_image.{ts}.db")
    shutil.copy2(DB_PATH, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # Check current columns
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({TABLE})").fetchall()]
        print(f"Current columns in {TABLE}: {len(cols)} total")

        # Add qr_image column if it doesn't exist
        if COLUMN not in cols:
            cur.execute(f"ALTER TABLE {TABLE} ADD COLUMN {COLUMN} TEXT")
            print(f"Added column {TABLE}.{COLUMN}")
        else:
            print(f"Column {TABLE}.{COLUMN} already exists - will regenerate")

        # Generate QR codes for all records with cha_sym
        cur.execute(f"SELECT rowid, cha_sym FROM {TABLE} WHERE cha_sym IS NOT NULL")
        rows = cur.fetchall()
        print(f"Generating QR codes for {len(rows):,} records...")

        updates = 0
        for rowid, cha_sym in rows:
            if cha_sym:
                qr_base64 = generate_qr_base64(cha_sym, QR_SIZE)
                cur.execute(f"UPDATE {TABLE} SET {COLUMN} = ? WHERE rowid = ?", (qr_base64, rowid))
                updates += 1
                if updates % 1000 == 0:
                    print(f"  Progress: {updates:,}/{len(rows):,}")
                    conn.commit()

        conn.commit()
        print(f"Generated QR codes for {updates:,} records")

        # Verify
        cur.execute(f"SELECT COUNT(*) FROM {TABLE} WHERE {COLUMN} IS NOT NULL")
        count = cur.fetchone()[0]
        print(f"Rows with QR images: {count:,}")

    finally:
        conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
