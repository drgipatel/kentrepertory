import sqlite3
import csv

# Connect to database
conn = sqlite3.connect('kent_repertory.db')
cursor = conn.cursor()

# Drop existing symptoms table
cursor.execute('DROP TABLE IF EXISTS symptoms_full')

# Create new symptoms table with 32 columns (to be safe)
cursor.execute('''
    CREATE TABLE symptoms_full (
        col0 TEXT,
        col1 TEXT,
        col2 TEXT,
        col3 TEXT,
        col4 TEXT,
        col5 TEXT,
        col6 TEXT,
        col7 TEXT,
        col8 TEXT,
        col9 TEXT,
        col10 TEXT,
        col11 TEXT,
        col12 TEXT,
        col13 TEXT,
        col14 TEXT,
        col15 TEXT,
        col16 TEXT,
        col17 TEXT,
        col18 TEXT,
        col19 TEXT,
        col20 TEXT,
        col21 TEXT,
        col22 TEXT,
        col23 TEXT,
        col24 TEXT,
        col25 TEXT,
        col26 TEXT,
        col27 TEXT,
        col28 TEXT,
        col29 TEXT,
        col30 TEXT,
        col31 TEXT
    )
''')

# Import from CSV
print('Importing symptoms_ori.csv with all columns...')
with open('symptoms_ori.csv', 'r') as f:
    reader = csv.reader(f)
    rows = list(reader)
    
    print(f'Total rows in CSV: {len(rows)}')
    print(f'Columns in first row: {len(rows[0])}')
    
    # Prepare insert statement for 32 columns
    placeholders = ', '.join(['?'] * 32)
    col_names = ', '.join([f'col{i}' for i in range(32)])
    insert_sql = f'INSERT INTO symptoms_full ({col_names}) VALUES ({placeholders})'
    
    # Insert data in batches
    batch_size = 1000
    imported = 0
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i+batch_size]
        
        # Pad each row to 32 columns
        padded_batch = []
        for row in batch:
            padded_row = row + [''] * (32 - len(row))
            padded_batch.append(padded_row[:32])
        
        cursor.executemany(insert_sql, padded_batch)
        imported += len(padded_batch)
        print(f'Imported {imported} rows...')
        conn.commit()

print(f'Total rows imported: {imported}')

# Verify
cursor.execute('SELECT COUNT(*) FROM symptoms_full')
count = cursor.fetchone()[0]
print(f'Total records in symptoms_full: {count}')

# Show sample
cursor.execute('SELECT * FROM symptoms_full LIMIT 1')
sample = cursor.fetchone()
print('\nSample record (32 columns):')
for i in range(32):
    print(f'col{i}: {sample[i] if i < len(sample) else "N/A"}')

conn.close()
print('Import complete!')
