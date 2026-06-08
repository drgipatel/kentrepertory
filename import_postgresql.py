import psycopg2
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
