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

def create_postgresql_dump():
    """Create SQL dump file for PostgreSQL import"""
    
    # Parse all data
    medicines_data = []
    with open('medicine_ori.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 5:
                medicines_data.append(row)
    
    symptoms_data = parse_single_line_csv('symptoms_ori.csv')
    
    medlist_data = []
    with open('medlist_ori.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 11:
                medlist_data.append(row)
    
    # Create SQL dump file
    with open('kent_repertory_postgresql.sql', 'w') as f:
        f.write("-- Kent Repertory PostgreSQL Database Dump\n")
        f.write("-- Generated from SQLite database\n\n")
        
        # Create tables
        f.write("-- Create medicines table\n")
        f.write("CREATE TABLE IF NOT EXISTS medicines (\n")
        f.write("    mcode INTEGER PRIMARY KEY,\n")
        f.write("    abbreviation TEXT,\n")
        f.write("    full_name TEXT\n")
        f.write(");\n\n")
        
        f.write("-- Create symptoms table\n")
        f.write("CREATE TABLE IF NOT EXISTS symptoms (\n")
        f.write("    rco INTEGER PRIMARY KEY,\n")
        f.write("    chapter TEXT,\n")
        f.write("    rubric TEXT,\n")
        f.write("    symptom_name TEXT,\n")
        f.write("    kp_code TEXT\n")
        f.write(");\n\n")
        
        f.write("-- Create medlist table\n")
        f.write("CREATE TABLE IF NOT EXISTS medlist (\n")
        f.write("    id SERIAL PRIMARY KEY,\n")
        f.write("    rco INTEGER REFERENCES symptoms(rco),\n")
        f.write("    mcode INTEGER REFERENCES medicines(mcode),\n")
        f.write("    grade INTEGER,\n")
        f.write("    medicine_abbrev TEXT\n")
        f.write(");\n\n")
        
        # Create indexes
        f.write("-- Create indexes\n")
        f.write("CREATE INDEX IF NOT EXISTS idx_symptoms_chapter ON symptoms(chapter);\n")
        f.write("CREATE INDEX IF NOT EXISTS idx_medlist_rco ON medlist(rco);\n")
        f.write("CREATE INDEX IF NOT EXISTS idx_medlist_mcode ON medlist(mcode);\n\n")
        
        # Insert medicines
        f.write("-- Insert medicines\n")
        f.write("INSERT INTO medicines (mcode, abbreviation, full_name) VALUES\n")
        for i, row in enumerate(medicines_data):
            mcode = row[0]
            abbrev = row[4].replace("'", "''")
            full_name = row[7].replace("'", "''") if len(row) > 7 else ''
            if i < len(medicines_data) - 1:
                f.write(f"    ({mcode}, '{abbrev}', '{full_name}'),\n")
            else:
                f.write(f"    ({mcode}, '{abbrev}', '{full_name}');\n\n")
        
        # Insert symptoms
        f.write("-- Insert symptoms\n")
        f.write("INSERT INTO symptoms (rco, chapter, rubric, symptom_name, kp_code) VALUES\n")
        for i, row in enumerate(symptoms_data):
            if len(row) >= 39:
                rco = row[2]
                chapter = row[38].replace("'", "''")
                rubric_full = row[22].replace("'", "''")
                symptom_name = row[19].replace("'", "''")
                
                kp_match = re.search(r'KP-\d+', rubric_full)
                kp_code = kp_match.group(0) if kp_match else ''
                
                if i < len(symptoms_data) - 1:
                    f.write(f"    ({rco}, '{chapter}', '{rubric_full}', '{symptom_name}', '{kp_code}'),\n")
                else:
                    f.write(f"    ({rco}, '{chapter}', '{rubric_full}', '{symptom_name}', '{kp_code}');\n\n")
        
        # Insert medlist (batch insert for performance)
        f.write("-- Insert medlist\n")
        f.write("INSERT INTO medlist (rco, mcode, grade, medicine_abbrev) VALUES\n")
        for i, row in enumerate(medlist_data):
            rco = row[1]
            mcode = row[6]
            grade = row[7]
            medicine_abbrev = row[10].replace("'", "''")
            
            if i < len(medlist_data) - 1:
                f.write(f"    ({rco}, {mcode}, {grade}, '{medicine_abbrev}'),\n")
            else:
                f.write(f"    ({rco}, {mcode}, {grade}, '{medicine_abbrev}');\n\n")
    
    print("PostgreSQL SQL dump created: kent_repertory_postgresql.sql")
    print(f"Total records:")
    print(f"  Medicines: {len(medicines_data)}")
    print(f"  Symptoms: {len(symptoms_data)}")
    print(f"  Medlist: {len(medlist_data)}")

def create_python_import_script():
    """Create Python script for PostgreSQL import using psycopg2"""
    
    script_content = '''import psycopg2
from psycopg2 import sql

# PostgreSQL connection settings
DB_CONFIG = {
    'host': 'localhost',
    'database': 'kent_repertory',
    'user': 'postgres',
    'password': 'your_password'
}

def import_to_postgresql():
    """Import data into PostgreSQL using psycopg2"""
    
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Read and execute SQL dump
    with open('kent_repertory_postgresql.sql', 'r') as f:
        sql_content = f.read()
    
    # Execute SQL
    cursor.execute(sql_content)
    conn.commit()
    
    # Verify import
    cursor.execute('SELECT COUNT(*) FROM medicines')
    print(f"Medicines imported: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT COUNT(*) FROM symptoms')
    print(f"Symptoms imported: {cursor.fetchone()[0]}")
    
    cursor.execute('SELECT COUNT(*) FROM medlist')
    print(f"Medlist imported: {cursor.fetchone()[0]}")
    
    conn.close()
    print("Import completed successfully!")

if __name__ == "__main__":
    import_to_postgresql()
'''
    
    with open('import_postgresql.py', 'w') as f:
        f.write(script_content)
    
    print("Python import script created: import_postgresql.py")

if __name__ == "__main__":
    print("Creating PostgreSQL migration files...")
    create_postgresql_dump()
    create_python_import_script()
    print("\nMigration files created successfully!")
    print("\nNext steps:")
    print("1. Install PostgreSQL on your system")
    print("2. Create database: createdb kent_repertory")
    print("3. Update DB_CONFIG in import_postgresql.py with your credentials")
    print("4. Run: python3 import_postgresql.py")
