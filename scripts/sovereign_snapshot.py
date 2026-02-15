import subprocess
import datetime
import sys
import os

def run_command(command):
    """Effectively run a shell command and return status."""
    try:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            shell=True
        )
        stdout, stderr = process.communicate()
        return process.returncode, stdout, stderr
    except Exception as e:
        return 1, "", str(e)

def take_snapshot():
    print("\n" + "="*60)
    print("🏛️  SOVEREIGN SNAPSHOT ENGINE (Git Automation)")
    print("="*60)

    # 1. Check if git is initialized
    if not os.path.exists(".git"):
        print("❌ Error: Git repository not found in current directory.")
        return

    # 2. Get Custom Message if provided
    custom_msg = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    
    # 3. Git Add
    print("📂 Staging all changes (git add .)...")
    code, out, err = run_command("git add .")
    if code != 0:
        print(f"❌ Failed to stage changes: {err}")
        return

    # 4. Git Commit
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if custom_msg:
        message = f"🏛️ SOVEREIGN_SNAPSHOT: {custom_msg} [{timestamp}]"
    else:
        message = f"🏛️ SOVEREIGN_SNAPSHOT: Periodic Save [{timestamp}]"
    
    print(f"📝 Committing with message: {message}")
    # Use double quotes for the message and escape existing quotes if any
    safe_message = message.replace('"', '\\"')
    code, out, err = run_command(f'git commit -m "{safe_message}"')
    
    if code == 0:
        print("\n" + "✅"*10)
        print("✨ تم أخذ سناب شات للنظام بنجاح ✨")
        print(f"📦 Commit: {message}")
        print("✅"*10 + "\n")
    else:
        if "nothing to commit" in out or "nothing to commit" in err:
            print("\n⚪ No changes detected. System is already up to date.")
        else:
            print(f"❌ Git Commit Failed: {err or out}")

if __name__ == "__main__":
    take_snapshot()
