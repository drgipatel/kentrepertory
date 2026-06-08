import sqlite3
import pymysql

# Connect to SQLite
sqlite_conn = sqlite3.connect('kent_repertory.db')
sqlite_cursor = sqlite_conn.cursor()

# Connect to MariaDB
mysql_conn = pymysql.connect(
    host='localhost',
    user='root',
    password='',
    database='kent_repertory',
    unix_socket='/var/lib/mysql/mysql.sock'
)
mysql_cursor = mysql_conn.cursor()

# Get all tables
sqlite_cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = sqlite_cursor.fetchall()

for table in tables:
    table_name = table[0]
    print(f"Processing table: {table_name}")
    
    # Get table structure
    sqlite_cursor.execute(f"PRAGMA table_info({table_name});")
    columns = sqlite_cursor.fetchall()
    
    # Create table in MariaDB
    create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ("
    col_defs = []
    for col in columns:
        col_name = col[1]
        col_type = col[2].upper()
        if 'INTEGER' in col_type:
            col_type = 'INT'
        elif 'TEXT' in col_type:
            col_type = 'TEXT'
        elif 'REAL' in col_type:
            col_type = 'FLOAT'
        col_defs.append(f"{col_name} {col_type}")
    create_sql += ", ".join(col_defs) + ")"
    
    try:
        mysql_cursor.execute(create_sql)
        mysql_conn.commit()
    except Exception as e:
        print(f"Error creating table {table_name}: {e}")
    
    # Copy data
    sqlite_cursor.execute(f"SELECT * FROM {table_name};")
    rows = sqlite_cursor.fetchall()
    
    if rows:
        placeholders = ", ".join(["%s"] * len(columns))
        insert_sql = f"INSERT INTO {table_name} VALUES ({placeholders})"
        
        try:
            mysql_cursor.executemany(insert_sql, rows)
            mysql_conn.commit()
            print(f"Inserted {len(rows)} rows into {table_name}")
        except Exception as e:
            print(f"Error inserting into {table_name}: {e}")

mysql_conn.close()
sqlite_conn.close()
print("Migration complete!")
