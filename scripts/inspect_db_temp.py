import sqlite3
import pandas as pd
import os

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\audit_bull_run_canvas.db"

if not os.path.exists(db_path):
    print(f"Error: Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)

# List tables
tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table';", conn)
print("Tables in database:", tables['name'].tolist())

# Inspect the most relevant table (likely 'judgments' or similar)
for table in tables['name']:
    print(f"\n--- Table: {table} ---")
    df = pd.read_sql_query(f"SELECT * FROM {table} LIMIT 5", conn)
    print(df.to_string())

conn.close()
