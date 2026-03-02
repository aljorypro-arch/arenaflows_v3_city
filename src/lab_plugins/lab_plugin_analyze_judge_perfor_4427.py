import os
import re
from datetime import datetime
from typing import Dict, List

def run_forensic(context: dict) -> dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    # Load data from the files
    judge_logs = []
    court_logs = []
    challenges_dir = os.path.join(project_root, "data", "challenges")
    
    for d in ["1", "2", "3"]:
        sub_dir = os.path.join(challenges_dir, d)
        if not os.path.exists(sub_dir):
            continue
            
        # Read Judge verdicts from reign_all_events
        reign_log = os.path.join(sub_dir, [f for f in os.listdir(sub_dir) if f.endswith("reign_all_events.log")][0])
        if os.path.exists(reign_log):
            with open(reign_log, 'r', encoding='utf-8') as f:
                judge_logs.extend(f.readlines())
                
        # Read Court Decrees from orchestrator.log
        orch_log = os.path.join(sub_dir, [f for f in os.listdir(sub_dir) if f.endswith("orchestrator.log")][0])
        if os.path.exists(orch_log):
            with open(orch_log, 'r', encoding='utf-8') as f:
                court_logs.extend(f.readlines())
    
    judge_signal_pattern = r'verdict (.*?): \{\'direction\': \'([A-Z]+)\''
    court_decree_pattern = r'Sovereign Decree: ([A-Z]+)'
    
    judge_signals: List[Dict[str, str]] = []
    court_decrees: List[Dict[str, str]] = []
    
    for line in judge_logs:
        if "verdict" in line:
            match = re.search(judge_signal_pattern, line)
            if match:
                judge_signals.append({
                    "agent": match.group(1).strip(),
                    "direction": match.group(2)
                })
                
    for line in court_logs:
        if "Sovereign Decree" in line:
            match = re.search(court_decree_pattern, line)
            if match:
                court_decrees.append({
                    "decree": match.group(1)
                })
                
    print(f"DEBUG: Found {len(judge_signals)} Judge Signals and {len(court_decrees)} Court Decrees")
    
    # DEBUG: print first 5 comparisons to understand why the counts are zero
    for i in range(min(5, len(judge_signals), len(court_decrees))):
        print(f"DEBUG {i}: Judge '{judge_signals[i]['agent']}' signaled {judge_signals[i]['direction']} | Court Decree {court_decrees[i]['decree']}")

    # Build timestamps from the logs for sequential comparison
    # We'll use a simplified method since court and judge logs might not perfectly align line-by-line
    # This aligns the lists by index assuming they progressed in the same order
    
    analysis = {
        "Downtrend": 0,
        "Sideways": 0,
        "Uptrend": 0,
        "Losing_Trades_Prevented": 0,
        "Improvement_Suggestions": []
    }
    
    for i in range(1, len(judge_signals)):
        if i >= len(court_decrees):
            break
            
        judge_dir = judge_signals[i-1]['direction']
        court_dir = court_decrees[i]['decree']
        
        # Consider a "signal" from Judge as BUY, SELL, or EXIT
        # Consider an "action" from Court as BUY or SELL
        
        judge_signaled = judge_dir in ['BUY', 'SELL']
        court_acted = court_dir in ['BUY', 'SELL']
        
        # We need a proper comparison: if judge says act, but court says WAIT
        # or if court says act, but judge said WAIT/opposing
        
        if not judge_signaled and court_acted:
            analysis["Downtrend"] += 1
            if "Consider adding RSI or VWAP to improve entries during Downtrends." not in analysis["Improvement_Suggestions"]:
                analysis["Improvement_Suggestions"].append("Consider adding RSI or VWAP to improve entries during Downtrends.")
        
        elif judge_signaled and not court_acted:
            analysis["Sideways"] += 1
            if "Consider tightening stop-losses in Sideways markets." not in analysis["Improvement_Suggestions"]:
                analysis["Improvement_Suggestions"].append("Consider tightening stop-losses in Sideways markets.")
        
        elif judge_signaled and court_acted:
            analysis["Uptrend"] += 1

    return analysis