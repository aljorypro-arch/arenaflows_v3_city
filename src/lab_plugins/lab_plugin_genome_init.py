import os
import re
import sys
from datetime import datetime
import subprocess

# Calculate project root path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))

# Add project root to sys.path for local imports
sys.path.append(project_root)

from src.intelligence.genetic_memory import sequencer

def run_forensic(context: dict) -> dict:
    LOG_FILE = "logs/reign_v3_event.log"
    
    if not os.path.exists(LOG_FILE):
        print(f"❌ Log file {LOG_FILE} not found.")
        return {"status": "ERROR", "message": f"Log file {LOG_FILE} not found."}
    
    print("🧬 Starting Genome Reconstruction from logs...")
    
    with open(LOG_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in lines:
        if context.get('mode') == "FULL_RECONSTRUCTION":
            # Search for Sovereign V3 Starting
            if "👑 Sovereign V3 Starting" in line:
                ts = parse_ts(line)
                sequencer.sequence("BIRTH", {"msg": "Historical Birth from Logs", "recorded_at": ts})
                print(f"🐣 Birth sequenced: {ts}")
        
        # Search for Swing High or Low
        if context.get('mode') == "FULL_RECONSTRUCTION":
            if "Swing High formed @" in line or "Swing Low formed @" in line:
                ts = parse_ts(line)
                match = re.search(r"(Swing High|Swing Low) formed @ ([\d.]+)", line)
                if match:
                    s_type, s_price = match.groups()
                    sequencer.sequence("MUTATION", {
                        "type": s_type.replace(" ", "_").upper(),
                        "price": s_price,
                        "recorded_at": ts,
                        "source": "History_Log"
                    })
                    print(f"🧬 Mutation sequenced: {s_type} @ {s_price}")
        
        # Search for Council or ACT decisions
        if context.get('mode') == "FULL_RECONSTRUCTION":
            if "ACT:" in line or "Council:" in line or "⚖️" in line:
                ts = parse_ts(line)
                match = re.search(r"(ACT|Council): (?:🟢|🔴|⏸️|⚖️)?\s*([\w_]+) (?:(BUY|SELL|WAIT))?.*\(Score: ([\d.-]+)\)", line)
                if match:
                    prefix, _, action, score = match.groups()
                    action = action or "UNKNOWN"
                    sequencer.sequence("DECISION", {
                        "action": action,
                        "score": score,
                        "recorded_at": ts,
                        "source": "History_Log"
                    })
                    print(f"⚖️ Decision sequenced: {action} (Score: {score})")

    print("\n✅ Genome Reconstruction Complete. Check data/DNA/ for chromosomes.")
    return {"status": "SUCCESS", "message": "Genome Reconstruction Complete."}

def parse_ts(line):
    match = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", line)
    return match.group(1) if match else "Unknown"

if __name__ == "__main__":
    init_genome()