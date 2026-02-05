import sqlite3
import pandas as pd
from datetime import datetime, timedelta

# Connect to database
conn = sqlite3.connect('D:/SovereignCanvas/arenaflows_v2_city/data/court_live/sovereign_court.db')

# Get yesterday's date
yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
print(f"\n{'='*70}")
print(f"🔍 ANALYSIS: {yesterday} (Yesterday)")
print(f"{'='*70}\n")

# Get sessions data
query_sessions = f"""
SELECT *
FROM sessions
WHERE timestamp LIKE '{yesterday}%'
ORDER BY timestamp
"""

df_sessions = pd.read_sql_query (query_sessions, conn)

# Get votes data (linked to sessions)
query_votes = """
SELECT 
    v.*,
    s.timestamp as session_time,
    s.final_action,
    s.final_score
FROM votes v
LEFT JOIN sessions s ON v.session_id = s.id
WHERE s.timestamp LIKE ?
ORDER BY s.timestamp
"""

df_votes = pd.read_sql_query(query_votes, conn, params=(f'{yesterday}%',))

print(f"📊 Total Sessions: {len(df_sessions)}")
print(f"⚖️  Total Votes: {len(df_votes)}\n")

# Sessions summary
print(f"{'='*70}")
print("📈 SESSIONS SUMMARY")
print(f"{'='*70}")
print(df_sessions['final_action'].value_counts())
print(f"\nBUY Sessions: {len(df_sessions[df_sessions['final_action'] == 'BUY'])}")
print(f"WAIT Sessions: {len(df_sessions[df_sessions['final_action'] == 'WAIT'])}")

# Judge votes summary
print(f"\n{'='*70}")
print("⚖️  JUDGE VOTES BREAKDOWN")
print(f"{'='*70}")
print(df_votes['judge_name'].value_counts())

print(f"\n{'='*70}")
print("📊 JUDGE VOTES BY DIRECTION")
print(f"{'='*70}")
for judge in df_votes['judge_name'].unique():
    judge_votes = df_votes[df_votes['judge_name'] == judge]
    print(f"\n{judge}:")
    print(judge_votes['direction'].value_counts().to_string())

# Key insight: Judge_Sovereign_Math specifically
print(f"\n{'='*70}")
print("🎯 JUDGE_SOVEREIGN_MATH ANALYSIS")
print(f"{'='*70}")
math_votes = df_votes[df_votes['judge_name'] == 'Judge_Sovereign_Math']
print(f"Total votes: {len(math_votes)}")
if len(math_votes) > 0:
    print("\nVotes breakdown:")
    print(math_votes['direction'].value_counts())
    print(f"\nSample votes:")
    print(math_votes[['session_time', 'direction', 'confidence', 'reason']].head(10).to_string())

conn.close()

print(f"\n{'='*70}")
print("✅ Analysis Complete!")
print(f"{'='*70}\n")
