import subprocess
import sys

def run_battle():
    print("Starting battle_v3.py via wrapper...")
    try:
        result = subprocess.run(
            [sys.executable, "battle_v3.py"],
            capture_output=True,
            text=True
        )
        with open("wrapper_log.txt", "w", encoding="utf-8") as f:
            f.write("STDOUT:\n")
            f.write(result.stdout)
            f.write("\nSTDERR:\n")
            f.write(result.stderr)
            f.write(f"\nReturn Code: {result.returncode}\n")
        print("Wrapper finished. Log written to wrapper_log.txt")
    except Exception as e:
        with open("wrapper_log.txt", "w") as f:
            f.write(f"Wrapper Exception: {str(e)}")
        print(f"Wrapper failed: {e}")

if __name__ == "__main__":
    run_battle()
