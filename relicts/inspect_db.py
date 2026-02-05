
import sqlite3
import pandas as pd

try:
    conn = sqlite3.connect(r'd:\SovereignCanvas\arenaflows_v2_city\data\exchange_state.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("Tables:", tables)
    
    for table_name in tables:
        print(f"\n--- Content of {table_name[0]} ---")
        try:
            df = pd.read_sql_query(f"SELECT * FROM {table_name[0]}", conn)
            if not df.empty:
                print(df.to_string())
            else:
                print("(Empty)")
        except Exception as e:
            print(f"Error reading table {table_name[0]}: {e}")

    conn.close()

except Exception as e:
    print(f"Database connection error: {e}")
