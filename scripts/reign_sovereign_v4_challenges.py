import subprocess
import sys
import os
import time

def run_challenge(round_num: int, csv_name: str, target_folder_name: str):
    print(f"\n🚀 STARTING CHALLENGE {round_num}: {csv_name}")
    
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # Setup Data Path
    data_path = os.path.join(
        project_root, "data", "data_csv_test_jude", "BTCUSDT", "15m", csv_name
    )
    
    # Setup Target Output Path
    target_dir = os.path.join(project_root, "data", "challenges", target_folder_name)
    os.makedirs(target_dir, exist_ok=True)
    
    
    prefix = os.path.splitext(csv_name)[0] + "_"
    log_file_path = os.path.join(target_dir, f"{prefix}orchestrator.log")
    
    cmd = [
        sys.executable,
        os.path.join(project_root, "scripts", "reign_sovereign_v4_transparency_event_canvas_export_all_event_challenges.py"),
        "--data_path", data_path,
        "--target_dir", target_dir
    ]
    
    print(f"   📂 Output will be strictly isolated in: {target_dir}")
    
    env = os.environ.copy()
    env["PYTHONPATH"] = project_root + os.pathsep + env.get("PYTHONPATH", "")

    with open(log_file_path, "w", encoding='utf-8') as f:
        process = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=project_root, env=env)
        
        # Wait and show spinner
        while process.poll() is None:
            time.sleep(2)
            print(".", end="", flush=True)
            
    if process.returncode == 0:
        print(f"\n✅ CHALLENGE {round_num} COMPLETED SUCCESSFULLY. Checkout: data/challenges/{target_folder_name}")
    else:
        print(f"\n❌ CHALLENGE {round_num} FAILED (Code {process.returncode}). Check log: {log_file_path}")

def main():
    print("==========================================================")
    print("⚔️🏆 SOVEREIGN CHALLENGE: SEQUENTIAL EXECUTION V4 🏆⚔️")
    print("==========================================================")
    
    # Challenge Mapping
    challenges = [
        {"round_num": 1, "csv_name": "BTCUSDT_15m_DOWNTREND.csv", "target_folder_name": "1"},
        {"round_num": 2, "csv_name": "BTCUSDT_15m_SIDEWAYS.csv",  "target_folder_name": "2"},
        {"round_num": 3, "csv_name": "BTCUSDT_15m_UPTREND.csv",   "target_folder_name": "3"},
    ]
    
    for ch in challenges:
        run_challenge(ch["round_num"], ch["csv_name"], ch["target_folder_name"])
        
    print("\n==========================================================")
    print("🏁 ALL CHALLENGE ROUNDS FINISHED. OUTPUTS ARE IN data/challenges/")
    print("==========================================================")

if __name__ == "__main__":
    main()
