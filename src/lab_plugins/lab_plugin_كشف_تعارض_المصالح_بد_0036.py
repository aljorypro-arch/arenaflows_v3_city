import os
import re
import json
import sqlite3
import pandas as pd

def run_forensic(context: dict) -> dict:
    """
    🏛️ تحليل المصالح المشتركة بين قاضي (Judge Direction) وحكم المحكمة (Sovereign Decree).
    
    يهدف هذا الكود إلى مقارنة اتجاه القاضي مع قرار المحكمة للكشف عن أي تعارضات أو فيوات.
    """
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    log_path = os.path.join(project_root, "logs/reign_v4_live_flashback.log")
    
    # Read the log file
    with open(log_path, 'r', encoding='utf-8') as file:
        logs = file.readlines()
    
    judge_directions = []
    sovereign_decrees = []
    
    # Define regex patterns for Judge Direction and Sovereign Decree
    judge_pattern = re.compile(r'Agent\.Judge_\w+ \| INFO \| \[.*\] اتجاه القاضي: (BUY|SELL)')
    decree_pattern = re.compile(r'Court.V2 \| INFO \| \[.*\] حكم المحكمة: (WAIT|BUY|SELL)')
    
    for log in logs:
        match_judge = judge_pattern.search(log)
        match_decree = decree_pattern.search(log)
        
        if match_judge and match_decree:
            judge_directions.append(match_judge.group(1))
            sovereign_decrees.append(match_decree.group(1))
    
    # Create a DataFrame for analysis
    df = pd.DataFrame({
        'Judge Direction': judge_directions,
        'Sovereign Decree': sovereign_decrees
    })
    
    # Convert int64 to string for JSON serialization
    df['Judge Direction'] = df['Judge Direction'].astype(str)
    df['Sovereign Decree'] = df['Sovereign Decree'].astype(str)
    
    # Calculate the number of conflicts and vetoes
    conflicts = (df['Judge Direction'] != df['Sovereign Decree']).sum()
    vetoes = (df[df['Judge Direction'] == 'SELL']['Sovereign Decree'] == 'BUY').sum()
    
    result = {
        "Conflicts": conflicts,
        "Vetoes": vetoes
    }
    
    return result

def print_results(results: dict):
    try:
        print(json.dumps(results, indent=4, ensure_ascii=False))
    except TypeError as e:
        logger.error(f"Error during JSON serialization: {e}", exc_info=True)

# Example usage
results = run_forensic({})
print_results(results)