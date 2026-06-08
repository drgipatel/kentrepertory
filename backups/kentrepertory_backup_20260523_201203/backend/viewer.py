from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import sqlite3

app = FastAPI()

def get_database_info():
    """Get database structure and sample data"""
    conn = sqlite3.connect('../kent_repertory.db')
    cursor = conn.cursor()
    
    tables_info = []
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    for table in tables:
        table_name = table[0]
        if table_name == 'sqlite_sequence':
            continue
            
        # Get column info
        cursor.execute(f'PRAGMA table_info({table_name})')
        columns = cursor.fetchall()
        
        # Get record count
        cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
        count = cursor.fetchone()[0]
        
        # Get sample data
        cursor.execute(f'SELECT * FROM {table_name} LIMIT 10')
        rows = cursor.fetchall()
        col_names = [col[1] for col in columns]
        
        tables_info.append({
            'name': table_name,
            'columns': col_names,
            'count': count,
            'sample_data': rows
        })
    
    conn.close()
    return tables_info

@app.get("/", response_class=HTMLResponse)
async def viewer():
    tables_info = get_database_info()
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Kent Repertory Database Viewer</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            h1 { color: #333; }
            .table-container { background: white; padding: 20px; margin: 20px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            table { width: 100%; border-collapse: collapse; margin: 10px 0; }
            th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background: #667eea; color: white; }
            tr:hover { background: #f9f9f9; }
            .stats { display: flex; gap: 20px; margin: 20px 0; }
            .stat-box { background: white; padding: 15px; border-radius: 8px; flex: 1; text-align: center; }
            .stat-number { font-size: 24px; font-weight: bold; color: #667eea; }
        </style>
    </head>
    <body>
        <h1>Kent Repertory Database Viewer</h1>
        
        <div class="stats">
    """
    
    # Add statistics
    total_symptoms = next((t['count'] for t in tables_info if t['name'] == 'symptoms'), 0)
    total_medicines = next((t['count'] for t in tables_info if t['name'] == 'medicines'), 0)
    total_medlist = next((t['count'] for t in tables_info if t['name'] == 'medlist'), 0)
    
    html += f"""
            <div class="stat-box">
                <div class="stat-number">{total_symptoms}</div>
                <div>Symptoms</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">{total_medicines}</div>
                <div>Medicines</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">{total_medlist}</div>
                <div>Medlist Entries</div>
            </div>
        </div>
    """
    
    # Add table information
    for table in tables_info:
        html += f"""
        <div class="table-container">
            <h2>{table['name']} ({table['count']} records)</h2>
            <table>
                <tr>
        """
        for col in table['columns']:
            html += f"<th>{col}</th>"
        html += "</tr>"
        
        for row in table['sample_data']:
            html += "<tr>"
            for val in row:
                html += f"<td>{str(val)[:50]}</td>"
            html += "</tr>"
        
        html += """
            </table>
        </div>
        """
    
    html += """
    </body>
    </html>
    """
    
    return html

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3001)
