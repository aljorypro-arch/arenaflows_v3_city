import re
import os
from typing import Dict

import numpy as np
import pandas as pd
import polars as pl
import logging

# Set up logger
logger = logging.getLogger(__name__)

def run_forensic(context: dict) -> dict:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    
    # Define regex patterns for Judge Signal and Court Decree
    judge_signal_pattern = re.compile(r'Agent\.(Judge_\w+) \| INFO \| \[.*\] ⚖️ Mandatory Direction: (BUY|SELL|HOLD)')
    court_decree_pattern = re.compile(r'Court\.V2 \| INFO \| ⚪ Sovereign Decree: (WAIT|BUY|SELL)')
    
    # Load data from the file
    logs = []
    challenges_dir = os.path.join(project_root, "data", "challenges")
    for d in ["1", "2", "3"]:
        sub_dir = os.path.join(challenges_dir, d)
        if not os.path.exists(sub_dir):
            continue
        for file in os.listdir(sub_dir):
            if file.endswith("orchestrator.log"):
                with open(os.path.join(sub_dir, file), 'r', encoding='utf-8') as f:
                    logs.extend(f.readlines())
    
    # Parse Judge Signals and Court Decrees
    judge_signals = []
    court_decrees = []
    for line in logs:
        try:
            # Handle standard log lines and progress bar lines differently
            if "verdict judge:" in line or "Sovereign Decree:" in line:
                # Try to extract a proper timestamp with regex first
                time_match = re.search(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})', line)
                if time_match:
                    time_str = time_match.group(1)
                    timestamp = int(time_str.replace('-', '').replace(':', '').replace(' ', '').replace(',', ''))
                else:
                    # Fallback to simple split if standard format is not found
                    parts = line.split(' | ')
                    if len(parts) >= 4:
                        time_str = parts[0].strip()
                        # Only try to parse if it looks like a timestamp (not a progress bar)
                        if "Candles" not in time_str and "%" not in time_str:
                            timestamp = int(time_str.replace('-', '').replace(':', '').replace(' ', '').replace(',', ''))
                        else:
                            continue
                    else:
                        continue

                # Match for Judge signal
                if "Strategy_Judge_Sovereign_V4_Supreme" in line and "verdict judge:" in line:
                    signal_match = re.search(r"'direction':\s*'([^']+)'", line)
                    if signal_match:
                        judge_signals.append({
                            'timestamp': timestamp,
                            'signal': signal_match.group(1)
                        })
                
                # Match for Court decree
                elif "ArenaFlows.Court.V2" in line and "Sovereign Decree:" in line:
                    decree_match = re.search(r"Sovereign Decree:\s*([A-Z]+)", line)
                    if decree_match:
                        court_decrees.append({
                            'timestamp': timestamp,
                            'decree': decree_match.group(1)
                        })
        except Exception as e:
            logger.error(f"Error parsing log: {e}", exc_info=True)
    
    # Convert lists to DataFrames for easier manipulation
    judge_signals_df = pl.DataFrame(judge_signals, schema={'timestamp': pl.Int64, 'signal': pl.Utf8})
    court_decrees_df = pl.DataFrame(court_decrees, schema={'timestamp': pl.Int64, 'decree': pl.Utf8})
    
    # Merge signals and decrees based on timestamp
    merged_df = (
        judge_signals_df.join(
            court_decrees_df,
            how='inner',
            left_on='timestamp',
            right_on='timestamp'
        )
    ).with_columns([
        (pl.col('signal') == 'BUY').alias('is_buy_signal'),
        (pl.col('decree') == 'BUY').alias('is_buy_decree')
    ])
    
    # Analyze performance across scenarios
    analysis = {
        "Downtrend": 0,
        "Sideways": 0,
        "Uptrend": 0,
        "Improvement_Suggestions": []
    }
    
    for i in range(1, len(merged_df)):
        previous_signal = merged_df[i-1]['is_buy_signal'].to_list()[0]
        current_decree = merged_df[i]['is_buy_decree'].to_list()[0]
        
        if not previous_signal and current_decree:
            analysis["Downtrend"] += 1
            # Suggest RSI or VWAP for better entry in Downtrends
            analysis["Improvement_Suggestions"].append("Consider adding RSI or VWAP indicators to improve entries.")
        
        elif previous_signal and not current_decree:
            analysis["Sideways"] += 1
            # Suggest maintaining the current strategy but with tighter stop-losses
            analysis["Improvement_Suggestions"].append("Maintain current strategy but consider tightening stop-losses in Sideways markets.")
        
        elif previous_signal and current_decree:
            analysis["Uptrend"] += 1
    
    return analysis