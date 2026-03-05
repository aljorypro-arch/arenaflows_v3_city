import sqlite3
import json

def analyze_db():
    db_path = 'd:/SovereignCanvas/arenaflows_v2_city/data/court_live/sovereign_court.db'
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    analysis = {}
    
    # Get tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    analysis['tables'] = tables
    
    for table in tables:
        cursor.execute(f"SELECT * FROM {table} ORDER BY rowid DESC LIMIT 5;")
        rows = [dict(row) for row in cursor.fetchall()]
        analysis[table] = rows
        
    conn.close()
    print(json.dumps(analysis, indent=4))

if __name__ == "__main__":
    analyze_db()
