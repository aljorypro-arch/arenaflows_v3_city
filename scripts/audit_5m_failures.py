
import json
import pandas as pd
from datetime import datetime

trades_log = r'D:\SovereignCanvas\arenaflows_v2_city\logs\flashback_trades_5m.log'
cog_log = r'D:\SovereignCanvas\arenaflows_v2_city\logs\flashback_cognition_5m.log'

# 1. Load Cognition map
cog_map = {}
with open(cog_log, 'r', encoding='utf-8') as f:
    for line in f:
        try:
            data = json.loads(line)
            cog_map[data['timestamp']] = data
        except: continue

# 2. Process Trades
results = []
with open(trades_log, 'r', encoding='utf-8') as f:
    for line in f:
        try:
            t = json.loads(line)
            # Format timestamp to match cog_log string format
            ts_str = datetime.fromtimestamp(t['timestamp']/1000).strftime('%Y-%m-%d %H:%M:%S')
            
            cog = cog_map.get(ts_str, {})
            judge_info = cog.get('judges', [{}])[0]
            
            results.append({
                "Time": ts_str,
                "Action": t['action'],
                "Price": t['price'],
                "Verdict": cog.get('verdict', 'N/A'),
                "Reason": judge_info.get('reason', 'N/A'),
                "Filter": judge_info.get('filter', 'N/A')
            })
        except: continue

# 3. Print Analysis of losing segment (Trades 27-40)
df = pd.DataFrame(results)
print(df.iloc[26:].to_markdown(index=False))
