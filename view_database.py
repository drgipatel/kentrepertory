import sqlite3

def view_database():
    """Simple database viewer for Kent Repertory"""
    
    conn = sqlite3.connect('kent_repertory.db')
    cursor = conn.cursor()
    
    print("=" * 80)
    print("KENT REPERTORY DATABASE VIEWER")
    print("=" * 80)
    print()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    for table in tables:
        table_name = table[0]
        if table_name == 'sqlite_sequence':
            continue
            
        print(f"\n{'=' * 80}")
        print(f"TABLE: {table_name}")
        print('=' * 80)
        
        # Get column info
        cursor.execute(f'PRAGMA table_info({table_name})')
        columns = cursor.fetchall()
        print("\nColumns:")
        for col in columns:
            print(f"  {col[1]:20} {col[2]:15}")
        
        # Get record count
        cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
        count = cursor.fetchone()[0]
        print(f"\nTotal records: {count}")
        
        # Show first 5 records
        print(f"\nFirst 5 records:")
        cursor.execute(f'SELECT * FROM {table_name} LIMIT 5')
        rows = cursor.fetchall()
        
        # Get column names for header
        col_names = [col[1] for col in columns]
        print("  " + " | ".join(f"{name:20}" for name in col_names))
        print("  " + "-" * (len(col_names) * 23 - 3))
        
        for row in rows:
            print("  " + " | ".join(f"{str(val)[:20]:20}" for val in row))
    
    print("\n" + "=" * 80)
    print("DATABASE STATISTICS")
    print("=" * 80)
    
    cursor.execute('SELECT COUNT(*) FROM symptoms')
    symptoms = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM medicines')
    medicines = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM medlist')
    medlist = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM symptoms WHERE chapter != ""')
    chapters_count = cursor.fetchone()[0]
    
    cursor.execute('SELECT DISTINCT chapter FROM symptoms WHERE chapter != ""')
    chapters = cursor.fetchall()
    
    print(f"Total symptoms: {symptoms}")
    print(f"Total medicines: {medicines}")
    print(f"Total medlist entries: {medlist}")
    print(f"Total chapters: {len(chapters)}")
    
    print("\nChapters:")
    for chapter in sorted(chapters):
        print(f"  - {chapter[0]}")
    
    conn.close()

if __name__ == "__main__":
    view_database()
