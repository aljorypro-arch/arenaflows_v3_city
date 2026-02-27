import os
import sys
import subprocess
import datetime
import re
from collections import deque

# ==============================================================================
# 🏛️⚔️ SOVEREIGN JUSTICE BLADE (السكينة السويدية السيادية)
# ==============================================================================
# الوصف: الأداة المتكاملة للتحليل، الحفظ، والرقابة الفورية على نظام ArenaFlows.
# الإصدار: V1.0 (The Swedish Edge)
# ==============================================================================

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOG_FILE = os.path.join(PROJECT_ROOT, "logs", "reign_flashback_bull_run_canvas_export.log")

def run_git_snapshot(message):
    """التقاط صورة سيادية للنظام عبر Git"""
    print(f"🏛️ [SNAPSHOT] Taking Sovereign Snapshot: '{message}'")
    script_path = os.path.join(PROJECT_ROOT, "scripts", "sovereign_snapshot.py")
    if os.path.exists(script_path):
        subprocess.run([sys.executable, script_path, message], capture_output=False)
    else:
        print("❌ Error: sovereign_snapshot.py not found.")

def show_last_snapshot():
    """عرض بيانات آخر لقطة تم حفظها في النظام"""
    print("� [HISTORY] Retrieving last Sovereign Snapshot...")
    try:
        # Use git log to get the last commit message and date
        result = subprocess.run(
            ["git", "log", "-1", "--pretty=format:%h | %ad | %s", "--date=short"],
            cwd=PROJECT_ROOT,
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

def forensic_search(pattern, lines=5):
    """البحث الجنائي في السجلات"""
    print(f"🔍 [FORENSIC] Searching for: '{pattern}'")
    if not os.path.exists(LOG_FILE):
        print(f"❌ Error: Log file not found at {LOG_FILE}")
        return
        
    try:
        # Using findstr for Windows compatibility
        cmd = f'findstr /C:"{pattern}" "{LOG_FILE}"'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
        output_lines = result.stdout.splitlines()
        
        for line in output_lines[-lines:]:
            print(f"   | {line}")
    except Exception as e:
        print(f"❌ Forensic Search Failed: {e}")

def audit_pnl():
    """مراجعة سريعة للأداء المالي في السجل"""
    print("💰 [AUDIT] Analyzing PnL from logs...")
    if not os.path.exists(LOG_FILE): return
    
    total_pnl = 0.0
    trades_count = 0
    
    with open(LOG_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            match = re.search(r"PNL: ([-+]?\d*\.\d+|\d+) USDT", line)
            if match:
                total_pnl += float(match.group(1))
                trades_count += 1
                
    print(f"   ✅ Total Trades Found: {trades_count}")
    print(f"   ✅ Cumulative PnL: {total_pnl:+.2f} USDT")

def failure_autopsy():
    """خنجر الغدر: تشريح صفقات الخسارة"""
    print("🗡️ [TRAITOR'S DAGGER] Analyzing Failure Points...")
    if not os.path.exists(LOG_FILE): return

    losing_trades = []
    context_buffer = deque(maxlen=30)
    
    with open(LOG_FILE, 'r', encoding='utf-8') as f:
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

def main():
    print("\n" + "⚔️ "*30)
    print("        🏛️  SOVEREIGN JUSTICE BLADE — THE SWEDISH EDGE V1.0")
    print("⚔️ "*30 + "\n")
    
    print("Available Modes:")
    print("1. 🔍 [SEARCH]  - Forensic hunt for specific events")
    print("2. 🏛️ [SNAPSHOT]- Take a sovereign git snapshot")
    print("3. 💰 [AUDIT]   - Quick PnL & Trade summary")
    print("4. 🗡️ [TRAITOR] - The Traitor's Dagger (Failure Autopsy)")
    print("5. ⚡ [BLADE]   - The Full Blade Sweep (Audit + Traitor + Snapshot)")
    print("6. 📜 [HISTORY] - View last Sovereign Snapshot seal")
    
    choice = input("\nSelect Mode (1-6) or press Enter to exit: ").strip()
    
    if choice == '1':
        query = input("Enter search query (default: 'EXIT Successful'): ") or "EXIT Successful"
        forensic_search(query)
    elif choice == '2':
        msg = input("Enter snapshot message: ") or "Sovereign Manual Sync"
        run_git_snapshot(msg)
    elif choice == '3':
        audit_pnl()
    elif choice == '4':
        failure_autopsy()
    elif choice == '5':
        audit_pnl()
        print("-" * 30)
        failure_autopsy()
        print("-" * 30)
        run_git_snapshot("Blade Sweep Automated Sync")
    elif choice == '6':
        show_last_snapshot()
    
    print("\n" + "="*60)
    print("✨ Stay Sovereign. The Blade is Sheathed.")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
