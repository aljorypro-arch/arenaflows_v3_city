import os
import sys
import subprocess
import datetime
import re
import json
from collections import deque

def run_git_snapshot(message, project_root):
    """التقاط صورة سيادية للنظام عبر Git"""
    print(f"🏛️ [SNAPSHOT] Taking Sovereign Snapshot: '{message}'")
    script_path = os.path.join(project_root, "scripts", "sovereign_snapshot.py")
    if os.path.exists(script_path):
        subprocess.run([sys.executable, script_path, message], capture_output=False)
    else:
        print("❌ Error: sovereign_snapshot.py not found.")

def show_last_snapshot(project_root):
    """عرض بيانات آخر لقطة تم حفظها في النظام"""
    print("� [HISTORY] Retrieving last Sovereign Snapshot...")
    try:
        # Use git log to get the last commit message and date
        result = subprocess.run(
            ["git", "log", "-1", "--pretty=format:%h | %ad | %s", "--date=short"],
            cwd=project_root,
            capture_output=True,
            text=True,
            check=True
        )
        if result.stdout:
            print(f"\n   🚩 Last Seal: {result.stdout}")
        else:
            print("   ⚪ No snapshots found in current lineage.")
    except Exception as e:
        print(f"   ❌ Git Error: {str(e)}")

def forensic_search(pattern, lines=5, log_file=None):
    """البحث الجنائي في السجلات"""
    if not log_file:
        log_file = os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log")
    
    print(f"🔍 [FORENSIC] Searching for: '{pattern}'")
    if not os.path.exists(log_file):
        print(f"❌ Error: Log file not found at {log_file}")
        return
    
    try:
        # Using findstr for Windows compatibility
        cmd = f'findstr /C:"{pattern}" "{log_file}"'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
        output_lines = result.stdout.splitlines()
        
        for line in output_lines[-lines:]:
            print(f"   | {line}")
    except Exception as e:
        print(f"❌ Forensic Search Failed: {e}")

def audit_pnl(log_file=None):
    """مراجعة سريعة للأداء المالي في السجل"""
    if not log_file:
        log_file = os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log")
    
    print("💰 [AUDIT] Analyzing PnL from logs...")
    total_pnl = 0.0
    trades_count = 0
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            match = re.search(r"PNL: ([-+]?\d*\.\d+|\d+) USDT", line)
            if match:
                total_pnl += float(match.group(1))
                trades_count += 1
                
    print(f"   ✅ Total Trades Found: {trades_count}")
    print(f"   ✅ Cumulative PnL: {total_pnl:+.2f} USDT")

def failure_autopsy(log_file=None):
    """خنجر الغدر: تشريح صفقات الخسارة"""
    if not log_file:
        log_file = os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log")
    
    print("🗡️ [TRAITOR'S DAGGER] Analyzing Failure Points...")
    losing_trades = []
    context_buffer = deque(maxlen=30)
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            context_buffer.append(line)
            if "EXIT Successful" in line and "PNL: -" in line:
                pnl_match = re.search(r"PNL: ([-]\d*\.\d+|\d+) USDT", line)
                if pnl_match:
                    pnl_val = float(pnl_match.group(1))
                    verdict_data = {"reason": "Unknown", "context": {}}
                    for b_line in reversed(context_buffer):
                        if "verdict judge:" in b_line:
                            reason_match = re.search(r"'comment': '(.*?)'", b_line)
                            if reason_match: verdict_data["reason"] = reason_match.group(1)
                        for key in ["Trend", "State", "Fatigue", "Structure Strength", "Volume Spike"]:
                            if f"| {key}:" in b_line:
                                val = b_line.split(f"| {key}:")[-1].strip()
                                verdict_data["context"][key] = val
                    losing_trades.append({"pnl": pnl_val, "autopsy": verdict_data})

    if not losing_trades:
        print("   ✅ No losses found. The Judge is clean.")
        return

    losing_trades.sort(key=lambda x: x["pnl"])
    for i, trade in enumerate(losing_trades[:3], 1):
        ctx = trade["autopsy"]["context"]
        print(f"   🔴 FAILURE #{i} ({trade['pnl']:.2f} USDT): {trade['autopsy']['reason'][:60]}...")
        print(f"      [Context] Trend: {ctx.get('Trend','?')}, State: {ctx.get('State','?')}, Strength: {ctx.get('Structure Strength','0')[:4]}")

def causation_review(file_path):
    """مراجعة أسباب الصفقات بتنسيق JSON منسق"""
    print(f"🛡️ [REVIEW] Formatting Causation Data: {os.path.basename(file_path)}")
    if not os.path.exists(file_path):
        print(f"❌ Error: File not found at {file_path}")
        return
    
    try:
        trades = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    trades.append(json.loads(line))
        
        print(json.dumps(trades, indent=2, ensure_ascii=False))
        print(f"\n✅ Total Trades Reviewed: {len(trades)}")
    except Exception as e:
        print(f"❌ Review Failed: {e}")

def run_forensic(context: dict) -> dict:
    project_root = context.get('project_root')
    
    mode = context.get('mode')
    if not mode:
        return {"error": "Mode not specified"}

    log_file = os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log")

    if mode == 'SEARCH':
        query = context.get('query', "EXIT Successful")
        forensic_search(query, log_file=log_file)
    elif mode == 'SNAPSHOT':
        msg = context.get('message', "Sovereign Manual Sync")
        run_git_snapshot(msg, project_root=project_root)
    elif mode == 'AUDIT':
        audit_pnl(log_file=log_file)
    elif mode == 'TRAITOR':
        failure_autopsy(log_file=log_file)
    elif mode == 'BLADE':
        audit_pnl(log_file=log_file)
        print("-" * 30)
        failure_autopsy(log_file=log_file)
        print("-" * 30)
        run_git_snapshot("Blade Sweep Automated Sync", project_root=project_root)
    elif mode == 'HISTORY':
        show_last_snapshot(project_root=project_root)
    elif mode == 'REVIEW':
        causation_path = os.path.join(project_root, "data", "court_flashback", "3", "flashback_trade_causation.jsonl")
        causation_review(causation_path)

    return {"status": "success"}

if __name__ == "__main__":
    context = {
        'mode': input("Select Mode (SEARCH, SNAPSHOT, AUDIT, TRAITOR, BLADE, HISTORY, REVIEW) or press Enter to exit: ").strip().upper(),
        'query': "" if context['mode'] != 'SEARCH' else input("Enter search query (default: 'EXIT Successful'): ") or "EXIT Successful",
        'message': "" if context['mode'] != 'SNAPSHOT' else input("Enter snapshot message: ") or "Sovereign Manual Sync"
    }
    
    run_forensic(context)