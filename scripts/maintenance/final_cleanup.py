import os
import shutil

# 1. Final Root Cleanup
root = "d:/SovereignCanvas/arenaflows_v2_city"
relicts = os.path.join(root, "relicts")
os.makedirs(relicts, exist_ok=True)

for f in os.listdir(root):
    if "مؤشر" in f:
        src = os.path.join(root, f)
        dst = os.path.join(relicts, "moashir_al_fanan.txt")
        shutil.move(src, dst)
        print(f"✅ Moved {f} to relicts.")

# 2. Create Agents Archive Index
agents_arch = "d:/SovereignCanvas/arenaflows_v2_city/src/agents/archive"
index_content = """# 📚 Agents Archive Index

This directory contains agents and strategies that are either deprecated, compiled artifacts, or historical versions not currently active in the core V3 system.

## Inactive / Compiled Strategies
- `strategy_*.py`: Compiled logic for various strategy versions (Hunter, Titan, GoldenBeast, etc.).
- `strategy_thesontrustv2.py.bbac`: Backup of a compiled strategy.

## Deprecated Agents
- `chronos.py` & `chronos.py.bac`: Legacy time-locking logic (v1/v2).
- `replay_agent.py`: Initial version of the simulation replay agent.
- `wave_judge.py.bac`: Backup of the Wave Judge logic.

---
> [!NOTE]
> Active system agents remain in the parent `src/agents/` directory for operational clarity.
"""

with open(os.path.join(agents_arch, "ARCHIVE_INDEX.md"), "w", encoding="utf-8") as f:
    f.write(index_content)
    print("✅ Created agents/archive/ARCHIVE_INDEX.md")
