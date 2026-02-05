
import subprocess
import sys
import os
import time

def run_round(round_name, start, end, log_file):
    print(f"\n🚀 STARTING ROUND: {round_name} ({start} -> {end})")
    cmd = [
        sys.executable, 
        "scripts/challenge/sovereign_challenge.py",
        "--round", round_name,
        "--start", start,
        "--end", end
    ]
    
    with open(log_file, "w") as f:
        # We run efficiently waiting for completion
        process = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=os.getcwd())
        
        # Simple spinner or wait
        while process.poll() is None:
            time.sleep(1)
            print(".", end="", flush=True)
            
    if process.returncode == 0:
        print(f"\n✅ {round_name} COMPLETED. Log: {log_file}")
    else:
        print(f"\n❌ {round_name} FAILED (Code {process.returncode}). Check {log_file}")

def main():
    print("⚔️ SOVEREIGN CHALLENGE: SEQUENTIAL EXECUTION ⚔️")
    
    # 1. CRASH
    run_round("CRASH", "2020-03-07", "2020-03-23", "crash_log.txt")
    
    # 2. CHOP
    run_round("CHOP", "2024-04-01", "2024-06-30", "chop_log.txt")
    
    # 3. TREND
    run_round("TREND", "2020-10-01", "2021-02-15", "trend_log.txt")
    
    print("\n🏁 ALL ROUNDS FINISHED.")

if __name__ == "__main__":
    main()
