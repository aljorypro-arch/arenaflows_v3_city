
import sqlite3
import pd
import os

files = ["sovereign_court.db", "council_court.db"]
base_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live"

def analyze_exit_triggers():
    print("⚖️ [BRAIN PROBE] Searching for exit triggers and reversal logic...")
    
    for f in files:
        path = os.path.join(base_path, f)
        if not os.path.exists(path): continue
        
        try:
            conn = sqlite3.connect(path)
            print(f"\n📂 Database: {f}")
            
            query_sessions = "SELECT id, timestamp, final_action, consensus_details FROM sessions ORDER BY timestamp DESC LIMIT 3"
            df_sessions = pd.read_sql_query(query_sessions, conn)
            
            for _, sess in df_sessions.iterrows():
                print(f"\n📍 CASE: {sess['id']} ({sess['timestamp']}) -> ACTION: {sess['final_action']}")
                print(f"   Consensus: {sess['consensus_details']}")
                
                query_votes = "SELECT judge_name, direction, confidence, reason FROM votes WHERE session_id = ? ORDER BY confidence DESC"
                df_votes = pd.read_sql_query(query_votes, conn, params=(sess['id'],))
                
                for _, vote in df_votes.iterrows():
                    reason = str(vote['reason'])
                    if any(word in reason.lower() for word in ['exit', 'reverse', 'long', 'tp', 'sl', 'خروج', 'دخول', 'ارتداد', 'هدف']):
                        print(f"   🗣️ [{vote['judge_name']}] ({vote['direction']}): {reason}")
            
            conn.close()
        except Exception as e:
            print(f"❌ Error analyzing {f}: {e}")

if __name__ == "__main__": analyze_exit_triggers()
