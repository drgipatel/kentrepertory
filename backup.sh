#!/bin/bash

# Kent Repertory Backup Script
# Creates a backup of essential project files including session context

BACKUP_DIR="backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

echo "Creating backup in $BACKUP_DIR..."

# Copy essential files
cp README.md "$BACKUP_DIR/"
cp SESSION_SUMMARY.md "$BACKUP_DIR/" 2>/dev/null || echo "No session summary found"
cp kent_repertory.db "$BACKUP_DIR/"
cp kent_repertory_postgresql.sql "$BACKUP_DIR/"
cp import_postgresql.py "$BACKUP_DIR/"
cp import_corrected_symptoms.py "$BACKUP_DIR/" 2>/dev/null || echo "No import script found"
cp view_database.py "$BACKUP_DIR/" 2>/dev/null || echo "No database viewer found"
cp backup.sh "$BACKUP_DIR/"

# Copy backend files
cp -r backend "$BACKUP_DIR/"

# Copy frontend files
cp -r frontend "$BACKUP_DIR/"

# Copy original CSV data
cp symptoms_ori.csv "$BACKUP_DIR/"
cp medicine_ori.csv "$BACKUP_DIR/"
cp medlist_ori.csv "$BACKUP_DIR/"

# Create compressed archive
tar -czf "${BACKUP_DIR}.tar.gz" "$BACKUP_DIR"
rm -rf "$BACKUP_DIR"

echo "Backup created: ${BACKUP_DIR}.tar.gz"
echo "Backup includes:"
echo "  - README.md"
echo "  - SESSION_SUMMARY.md (Chat session context)"
echo "  - kent_repertory.db (SQLite database)"
echo "  - kent_repertory_postgresql.sql (PostgreSQL migration)"
echo "  - import_postgresql.py (Import script)"
echo "  - backend/ (FastAPI application)"
echo "  - frontend/ (Web interface with preferences)"
echo "  - symptoms_ori.csv, medicine_ori.csv, medlist_ori.csv (Original data)"
echo "  - backup.sh (Backup script)"
