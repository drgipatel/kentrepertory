import csv
import sqlite3
import re

def import_corrected_symptoms():
    """Import corrected symptoms_ori.csv with progress bar"""
    
    conn = sqlite3.connect('kent_repertory.db')
    cursor = conn.cursor()
    
    # Delete old symptoms data
    print("Deleting old symptoms data...")
    cursor.execute('DELETE FROM symptoms')
    conn.commit()
    print("Old data deleted successfully")
    
    # Import corrected symptoms_ori.csv
    print("Importing corrected symptoms_ori.csv...")
    with open('symptoms_ori.csv', 'r') as f:
        reader = csv.reader(f)
        rows = list(reader)
        print(f"Total rows in CSV: {len(rows)}")
    
    imported_count = 0
    print("Importing with progress indicator...")
    total_rows = len(rows)
    
    for row in rows:
        if len(row) >= 31:
            rco = row[0]
            chapter = row[30]  # Last column is chapter
            rubric_full = row[12]  # Column 12 is rubric
            symptom_name = row[10]  # Column 10 is symptom name
            
            # Extract KP code
            kp_match = re.search(r'KP-\d+', rubric_full)
            kp_code = kp_match.group(0) if kp_match else ''
            
            cursor.execute('''
                INSERT INTO symptoms (rco, chapter, rubric, symptom_name, kp_code)
                VALUES (?, ?, ?, ?, ?)
            ''', (rco, chapter, rubric_full, symptom_name, kp_code))
            imported_count += 1
            
            # Show progress every 5000 records
            if imported_count % 5000 == 0:
                progress = (imported_count / total_rows) * 100
                print(f"Progress: {imported_count}/{total_rows} ({progress:.1f}%)")
    
    conn.commit()
    print(f"\nImported {imported_count} symptoms successfully")
    
    # Verify import
    cursor.execute('SELECT COUNT(*) FROM symptoms')
    count = cursor.fetchone()[0]
    print(f"Total symptoms in database: {count}")
    
    conn.close()

if __name__ == "__main__":
    import_corrected_symptoms()
