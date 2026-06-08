import sqlite3
import pandas as pd

# Connect to database
conn = sqlite3.connect('kent_repertory.db')
cursor = conn.cursor()

# Drop existing symptoms table
cursor.execute('DROP TABLE IF EXISTS symptoms_excel')

# Read Excel file
print('Reading symptoms_ex.xlsx...')
df = pd.read_excel('symptoms_ex.xlsx')
print(f'Total rows in Excel: {len(df)}')
print(f'Columns: {df.columns.tolist()}')

# Create new symptoms table with proper column names from Excel
columns_sql = ', '.join([f'"{col}" TEXT' for col in df.columns])
create_sql = f'''
    CREATE TABLE symptoms_excel (
        {columns_sql}
    )
'''
cursor.execute(create_sql)

# Import data
print('Importing data from Excel to database...')
df.to_sql('symptoms_excel', conn, if_exists='append', index=False)

# Verify
cursor.execute('SELECT COUNT(*) FROM symptoms_excel')
count = cursor.fetchone()[0]
print(f'Total records in symptoms_excel: {count}')

# Show sample
cursor.execute(f'SELECT * FROM symptoms_excel LIMIT 1')
sample = cursor.fetchone()
print('\nSample record:')
for i, col in enumerate(df.columns):
    print(f'{col}: {sample[i]}')

conn.close()
print('Import complete!')
