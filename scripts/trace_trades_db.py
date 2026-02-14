import sqlite3
import pandas as pd

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_flashback\audit_bull_run_canvas.db"
conn = sqlite3.connect(db_path)

# Query for sessions where a final action was BUY or SELL
# To see the actual sequence of "Trade" decisions
trade_decisions = pd.read_sql_query("""
SELECT id, timestamp, symbol, final_action, final_score, consensus_details 
FROM sessions 
WHERE final_action IN ('BUY', 'SELL')
ORDER BY timestamp ASC
""", conn)

print("Decision History (BUY/SELL):")
if not trade_decisions.empty:
    # Print the first and last few decisions to see the 'Entry' and 'Exit'
    print(trade_decisions.head(5).to_string())
    print("\n...\n")
    print(trade_decisions.tail(5).to_string())
    
    # Let's count the 'Clusters' of signals
    # Usually, the system keeps signaling BUY while in position, but the simulator only fills the FIRST one.
    # The 'Trades Executed' counts actual FILLED orders.
else:
    print("No trade decisions found.")

conn.close()
