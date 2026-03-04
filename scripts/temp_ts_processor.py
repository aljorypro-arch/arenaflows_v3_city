import json
import os
from datetime import datetime

def convert_to_milliseconds():
    input_path = r"d:\SovereignCanvas\arenaflows_v2_city\src\web\pro-repo\public\live_launcher\BTCUSDT_15m_indicators.jsonl"
    output_path = r"d:\SovereignCanvas\arenaflows_v2_city\src\web\pro-repo\public\live_launcher\indicators.jsonl"
    
    if not os.path.exists(input_path):
        print(f"Error: Input file {input_path} not found.")
        return

    processed_lines = []
    
    with open(input_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            try:
                data = json.loads(line)
                # تحويل ISO timestamp إلى milliseconds
                ts_str = data.get("timestamp")
                if ts_str:
                    dt = datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
                    ms = int(dt.timestamp() * 1000)
                    data["timestamp_millisecond"] = ms
                
                processed_lines.append(json.dumps(data))
            except Exception as e:
                print(f"Skip line due to error: {e}")

    with open(output_path, 'w', encoding='utf-8') as f:
        for line in processed_lines:
            f.write(line + '\n')
            
    print(f"Successfully created: {output_path}")

if __name__ == "__main__":
    convert_to_milliseconds()
