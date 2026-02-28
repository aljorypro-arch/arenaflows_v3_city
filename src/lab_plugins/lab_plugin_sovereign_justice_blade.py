import os
import sys
from collections import deque
import subprocess
import datetime
import re

# Calculate project root path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))

# Add project root to sys.path for local imports
sys.path.append(project_root)

def run_forensic(context: dict) -> dict:
    mode = context.get('mode')
    
    if mode == 'SEARCH':
        pattern = context.get('query', "EXIT Successful")
        return forensic_search(pattern)
    elif mode == 'SNAPSHOT':
        msg = context.get('message', "Sovereign Manual Sync")
        return run_git_snapshot(msg)
    elif mode == 'AUDIT':
        return audit_pnl()
    elif mode == 'TRAITOR':
        return failure_autopsy()
    elif mode == 'BLADE':
        audit_pnl()
        print("-" * 30)
        failure_autopsy()
        print("-" * 30)
        run_git_snapshot("Blade Sweep Automated Sync")
        return {}
    elif mode == 'HISTORY':
        show_last_snapshot()
        return {}

def forensic_search(pattern, lines=5):
    """البحث الجنائي في السجلات"""
    if not os.path.exists(os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log")):
        print(f"❌ Error: Log file not found at {os.path.join(project_root, 'logs', 'reign_flashback_bull_run_canvas_export.log')}")
        return {}
    
    try:
        # Using findstr for Windows compatibility
        cmd = f'findstr /C:"{pattern}" "{os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log")}"'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
        output_lines = result.stdout.splitlines()
        
        response = {}
        for line in output_lines[-lines:]:
            print(f"   | {line}")
            response[line] = True
    except Exception as e:
        print(f"❌ Forensic Search Failed: {e}")
        return {}

def run_git_snapshot(message):
    """التقاط صورة سيادية للنظام عبر Git"""
    print(f"🏛️ [SNAPSHOT] Taking Sovereign Snapshot: '{message}'")
    script_path = os.path.join(project_root, "scripts", "sovereign_snapshot.py")
    if os.path.exists(script_path):
        subprocess.run([sys.executable, script_path, message], capture_output=False)
    else:
        print("❌ Error: sovereign_snapshot.py not found.")
        return {}

def show_last_snapshot():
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
            return {"last_snapshot": result.stdout}
        else:
            print("   ⚪ No snapshots found in current lineage.")
            return {}
    except Exception as e:
        print(f"   ❌ Git Error: {str(e)}")
        return {}

def audit_pnl():
    """مراجعة سريعة للأداء المالي في السجل"""
    total_pnl = 0.0
    trades_count = 0
    
    with open(os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log"), 'r', encoding='utf-8') as f:
        for line in f:
            match = re.search(r"PNL: ([-+]?\d*\.\d+|\d+) USDT", line)
            if match:
                total_pnl += float(match.group(1))
                trades_count += 1
                
    print(f"   ✅ Total Trades Found: {trades_count}")
    print(f"   ✅ Cumulative PnL: {total_pnl:+.2f} USDT")
    return {"trades_count": trades_count, "cumulative.pnl": total_pnl}

def failure_autopsy():
    """خنجر الغدر: تشريح صفقات الخسارة"""
    losing_trades = []
    context_buffer = deque(maxlen=30)
    
    with open(os.path.join(project_root, "logs", "reign_flashback_bull_run_canvas_export.log"), 'r', encoding='utf-8') as f:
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
        return {"no_losses_found": True}

    losing_trades.sort(key=lambda x: x["pnl"])
    response = {}
    for i, trade in enumerate(losing_trades[:3], 1):
        ctx = trade["autopsy"]["context"]
        print(f"   🔴 FAILURE #{i} ({trade['pnl']:.2f} USDT): {trade['autopsy']['reason'][:60]}...")
        print(f"      [Context] Trend: {ctx.get('Trend','?')}, State: {ctx.get('State','?')}, Strength: {ctx.get('Structure Strength','0')[:4]}")
        response[f"failure_{i}"] = {"pnl": trade["pnl"], "reason": trade['autopsy']['reason'], "context": ctx}
    return response

if __name__ == "__main__":
    context = {
        'mode': input("Select Mode (1-6) or press Enter to exit: ").strip(),
        'query': input("Enter search query (default: 'EXIT Successful'): ") or "EXIT Successful",
        'message': input("Enter snapshot message: ") or "Sovereign Manual Sync"
    }
    run_forensic(context)