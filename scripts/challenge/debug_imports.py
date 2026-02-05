
import sys
import os
import traceback

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

print("🔍 Testing Imports for Council Judges...")

judges = [
    "src.strategies.Judge_Sovereign_Chop",
    "src.strategies.Judge_Sovereign_Elliott",
    "src.strategies.Judge_Sovereign_Trend",
    "src.strategies.Judge_Sovereign_Professor",
    "src.strategies.Judge_Sovereign_Sweep" # Control
]

for judge_module in judges:
    try:
        print(f"👉 Importing {judge_module}...")
        __import__(judge_module)
        print(f"✅ Success: {judge_module}")
    except Exception as e:
        print(f"❌ Failed: {judge_module}")
        traceback.print_exc()
    except SyntaxError as e:
        print(f"❌ Syntax Error in {judge_module}")
        traceback.print_exc()

print("🔍 Done.")
