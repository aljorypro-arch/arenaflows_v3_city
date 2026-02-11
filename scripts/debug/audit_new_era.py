import sqlite3
import os

db_path = r"D:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

def audit_new_era():
    if not os.path.exists(db_path):
        print(f"❌ Database not found at: {db_path}")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check Total Votes and Sessions
        cursor.execute("SELECT COUNT(*) FROM votes")
        total_votes = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM sessions")
        total_sessions = cursor.fetchone()[0]
        
        print(f"📊 New Era Status: {total_sessions} Sessions | {total_votes} Votes")
        
        if total_votes == 0:
            if total_sessions > 0:
                print("📝 Sessions are being created, but no votes yet. Checking latest session...")
                cursor.execute("SELECT * FROM sessions ORDER BY id DESC LIMIT 1")
                print(f"   Latest Session: {cursor.fetchone()}")
            else:
                print("⏳ System is live but no data recorded yet. Waiting for market signals...")
            return

        # Fetch latest 10 votes with session timestamps and final verdict
        query = """
        SELECT s.timestamp, v.judge_name, v.direction, v.reason, s.final_action, s.final_score, s.symbol
        FROM sessions s 
        JOIN votes v ON s.id = v.session_id 
        ORDER BY s.id DESC, v.id ASC 
        LIMIT 30
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if not rows:
            print("⏳ No data in sessions/votes yet.")
            return

        print("\n⚖️ --- LATEST JUDICIAL VERDICTS (NEW ERA) --- ⚖️")
        print("-" * 100)
        
        current_session = None
        for row in rows:
            ts, name, direction, reason, s_verdict, s_score, s_symbol = row
            
            if ts != current_session:
                if current_session is not None: print("-" * 100)
                print(f"\n🏛️ SESSION: {ts} | SYMBOL: {s_symbol}")
                print(f"🎯 FINAL VERDICT: {s_verdict} | CONSENSUS SCORE: {s_score}%")
                print("-" * 100)
                current_session = ts
            
            # Spelling check for hallucinations
            check = "✅ CLEAN"
            if "Bearissh" in reason or "Divergennce" in reason or "Deteected" in reason:
                check = "🚨 HALLUCINATION DETECTED!"
            
            print(f"[{name:20}] | {direction:10} | {check}")
            print(f"   Reason: {reason}")
            
        conn.close()
            
        conn.close()
    except Exception as e:
        print(f"❌ Error during audit: {e}")

if __name__ == "__main__":
    audit_new_era()
