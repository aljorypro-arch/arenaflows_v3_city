import json
import os
from typing import Dict, List

def run_forensic(context: dict) -> Dict[str, any]:
    project_root = context.get('project_root', os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
    file_path = os.path.join(project_root, "src/web/pro-repo/public/live_launcher/BTCUSDT_15m_indicators.jsonl")
    
    if not os.path.exists(file_path):
        return {"error": f"File not found: {file_path}"}

    with open(file_path, 'r', encoding='utf-8') as file:
        lines = [json.loads(line) for line in file if line.strip()]
        
    discovered_gates = []
    
    for entry in lines:
        timestamp = entry.get("timestamp")
        events = entry.get("uranus_events", [])
        event_types = [e.get("type") for e in events]
        
        # البحث عن تجامع الأحداث (BOS + OB/FVG) مع زخم صاعد
        is_bullish_structure = any(et in ["BOS", "ORDER_BLOCK", "FVG"] for et in event_types)
        trend = entry.get("ctx_trend")
        
        if is_bullish_structure and trend == "BULLISH":
            discovered_gates.append({
                "timestamp": timestamp,
                "price": entry.get("close"),
                "events": event_types,
                "trend": trend,
                "strength": entry.get("ctx_strength"),
                "verdict": "🔥 LONG GATE OPENED",
                "reason": f"Detected {event_types} with Bullish Trend. Structural Reversal imminent."
            })
                    
    return {
        "target_date": "2026-03-04",
        "total_candles_analyzed": len(lines),
        "discovered_long_gates": discovered_gates
    }
