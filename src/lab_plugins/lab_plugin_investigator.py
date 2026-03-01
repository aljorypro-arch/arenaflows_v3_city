import os
import sys
import re
import json
import requests
from datetime import datetime

# ==============================================================================
# 🕵️ SOVEREIGN INVESTIGATOR PLUGIN — VERSION 1.4 (FINAL STABLE SYNC)
# ==============================================================================

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "arenaflows-code:latest"

def get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))

def read_logs_boundary(log_path, count=10):
    if not os.path.exists(log_path): return None, None
    try:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            if not lines: return [], []
            return lines[:count], lines[-count:]
    except: return [], []

def search_keywords(log_path, keywords):
    matches = []
    if not os.path.exists(log_path): return matches
    pattern = re.compile('|'.join(keywords), re.IGNORECASE)
    try:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if pattern.search(line): matches.append(line.strip())
    except: pass
    return matches

def ask_ollama_sync(logs_summary):
    prompt = f"""
[INST]
You are The Sovereign Analyst. Your mission is to provide a deep Price Action analysis in ARABIC based on the provided logs.

LOG DATA SUMMARY:
{logs_summary}

RULES:
1. Identify if the market was Ranging or Trending.
2. Explain the Judge's behavior (WAIT/HOLD/ERROR).
3. Mention the impact of any technical errors like 'float division by zero'.
4. Provide a FINAL VERDICT on the session's quality.
5. Tone must be professional, sovereign, and in Arabic.
6. Use the headers: 🧠 التحليل التقني، ⚖️ حكم القاضي، 🏁 الخلاصة.
[/INST]
"""
    try:
        payload = {"model": MODEL, "prompt": prompt, "stream": False, "options": {"temperature": 0.2}}
        resp = requests.post(OLLAMA_URL, json=payload, timeout=60)
        if resp.status_code == 200:
            return resp.json().get("response", "").strip()
    except Exception as e: return f"❌ كود الخطأ التقني في الاتصال: {e}"
    return "❌ فشل الحصول على استجابة سيادية من المحرك."

def run_forensic(context: dict) -> dict:
    # Use context root or fallback
    project_root = context.get('project_root', get_project_root())
    log_file = os.path.join(project_root, "logs", "reign_v4_live_flashback.log")
    
    print(f"🔍 [INVESTIGATOR] Autopsy initiated: {os.path.basename(log_file)}")
    if not os.path.exists(log_file): 
        return {"error": f"Log file not found at {log_file}."}

    head, tail = read_logs_boundary(log_file, 5)
    keywords = ['Trade Opened', 'BUY', 'SELL', 'HOLD', 'WAIT', 'RANGE', 'ERROR', 'division by zero']
    activities = search_keywords(log_file, keywords)
    
    # Take samples to stay within context limits
    summary = {
        "start": [l.strip() for l in head],
        "end": [l.strip() for l in tail],
        "total_significant_events": len(activities),
        "event_samples": activities[:15] + ["..."] + activities[-15:] if len(activities) > 30 else activities
    }
    
    print(f"🧬 [SFL] Extracted {len(activities)} significant events. Consulting AI...")
    
    analysis = ask_ollama_sync(json.dumps(summary, ensure_ascii=False))

    return {
        "investigation_target": os.path.basename(log_file),
        "session_span": {
            "launch": head[0] if head else "N/A",
            "halt": tail[-1] if tail else "N/A"
        },
        "sovereign_analysis": analysis
    }

if __name__ == "__main__":
    # Test
    res = run_forensic({"project_root": get_project_root()})
    print(json.dumps(res, indent=4, ensure_ascii=False))
