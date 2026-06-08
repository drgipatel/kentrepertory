import sqlite3
import csv
import re

def parse_single_line_csv(filepath):
    """Parse a CSV file that's all on one line by splitting on record pattern"""
    with open(filepath, 'r') as f:
        content = f.read().strip()
    
    pattern = r'(?="https://qrickit\.com/api/qr\?d=\d+)'
    records = re.split(pattern, content)
    records = [r for r in records if r.strip()]
    
    parsed_data = []
    for i, record in enumerate(records):
        try:
            if not record.startswith('"'):
                record = '"' + record
            reader = csv.reader([record])
            row = next(reader)
            parsed_data.append(row)
        except Exception as e:
            continue
    
    return parsed_data

def create_database():
    """Create SQLite database for Kent Repertory"""
    conn = sqlite3.connect('kent_repertory.db')
    cursor = conn.cursor()
    
    # Create medicines table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medicines (
            mcode INTEGER PRIMARY KEY,
            abbreviation TEXT,
            full_name TEXT
        )
    ''')
    
    # Create symptoms table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS symptoms (
            rco INTEGER PRIMARY KEY,
            chapter TEXT,
            rubric TEXT,
            symptom_name TEXT,
            kp_code TEXT
        )
    ''')
    
    # Create medlist table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rco INTEGER,
            mcode INTEGER,
            grade INTEGER,
            medicine_abbrev TEXT,
            FOREIGN KEY (rco) REFERENCES symptoms(rco),
            FOREIGN KEY (mcode) REFERENCES medicines(mcode)
        )
    ''')
    
    # Create indexes for efficient querying
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_symptoms_chapter ON symptoms(chapter)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_medlist_rco ON medlist(rco)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_medlist_mcode ON medlist(mcode)')
    
    conn.commit()
    return conn

def import_medicines(conn):
    """Import medicine data from CSV"""
    cursor = conn.cursor()
    
    print("Importing medicines...")
    with open('medicine_ori.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 5:
                mcode = row[0]
                abbrev = row[4]
                full_name = row[7] if len(row) > 7 else ''
                
                cursor.execute('''
                    INSERT OR REPLACE INTO medicines (mcode, abbreviation, full_name)
                    VALUES (?, ?, ?)
                ''', (mcode, abbrev, full_name))
    
    conn.commit()
    print("Medicines imported successfully")

def import_symptoms(conn):
    """Import symptom data from CSV"""
    cursor = conn.cursor()
    
    print("Importing symptoms...")
    data = parse_single_line_csv('symptoms_ori.csv')
    
    for row in data:
        if len(row) >= 39:
            rco = row[2]
            chapter = row[38]
            rubric_full = row[22]
            symptom_name = row[19]
            
            # Extract KP code
            kp_match = re.search(r'KP-\d+', rubric_full)
            kp_code = kp_match.group(0) if kp_match else ''
            
            cursor.execute('''
                INSERT OR REPLACE INTO symptoms (rco, chapter, rubric, symptom_name, kp_code)
                VALUES (?, ?, ?, ?, ?)
            ''', (rco, chapter, rubric_full, symptom_name, kp_code))
    
    conn.commit()
    print(f"Symptoms imported successfully: {len(data)} records")

def import_medlist(conn):
    """Import medlist data from CSV"""
    cursor = conn.cursor()
    
    print("Importing medlist...")
    count = 0
    with open('medlist_ori.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 11:
                rco = row[1]
                mcode = row[6]
                grade = row[7]
                medicine_abbrev = row[10]
                
                cursor.execute('''
                    INSERT INTO medlist (rco, mcode, grade, medicine_abbrev)
                    VALUES (?, ?, ?, ?)
                ''', (rco, mcode, grade, medicine_abbrev))
                count += 1
                
                if count % 100000 == 0:
                    print(f"  Progress: {count} records...")
    
    conn.commit()
    print(f"Medlist imported successfully: {count} records")

def test_queries(conn):
    """Test database with some queries"""
    cursor = conn.cursor()
    
    print("\n=== Testing Database ===")
    
    # Test 1: Count records
    cursor.execute('SELECT COUNT(*) FROM symptoms')
    print(f"Total symptoms: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT COUNT(*) FROM medicines')
    print(f"Total medicines: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT COUNT(*) FROM medlist')
    print(f"Total medlist entries: {cursor.fetchone()[0]}")
    
    # Test 2: Get chapters
    cursor.execute('SELECT DISTINCT chapter FROM symptoms WHERE chapter != "" ORDER BY chapter')
    chapters = cursor.fetchall()
    print(f"\nTotal chapters: {len(chapters)}")
    print("First 5 chapters:", [c[0] for c in chapters[:5]])
    
    # Test 3: Get medicines for a specific symptom
    cursor.execute('''
        SELECT s.rubric, m.medicine_abbrev, m.grade 
        FROM symptoms s
        JOIN medlist m ON s.rco = m.rco
        WHERE s.rco = 46740
        LIMIT 10
    ''')
    results = cursor.fetchall()
    print(f"\nSample medicines for RCO 46740 (ABSENT-MINDED):")
    for row in results:
        print(f"  {row[1]} (grade {row[2]})")

if __name__ == "__main__":
    print("Creating Kent Repertory Database...")
    conn = create_database()
    
    import_medicines(conn)
    import_symptoms(conn)
    import_medlist(conn)
    
    test_queries(conn)
    
    conn.close()
    print("\nDatabase created successfully: kent_repertory.db")
