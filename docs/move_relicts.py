import os, shutil

docs_dir = r'D:\SovereignCanvas\arenaflows_v2_city\docs'
relicts_dir = os.path.join(docs_dir, 'relicts')
os.makedirs(relicts_dir, exist_ok=True)

keep_list = [
    'ARCHITECTURE.md', 'ARENASCRIPT_DEV_GUIDE.md', 'EVENT_DRIVEN_CONSTITUT ION.md', 
    'JUDGE_CONSTITUTION.md', 'JUDGE_FIGHTER_V4_RANGE.md', 'PROTECTION_PROTOCOL.md', 
    'SOVEREIGN_DATA_DECREE.md', 'SOVEREIGN_V2_MANIFESTO.md', 'STRUCTURE_PROTOCOL.md', 
    'Sovereign_V14_Upgrade.md', 'AI_Layers.html', 'Layers.html', 'architecture', 
    'guides', 'judges', 'releases', 'systems', 'tools', 'تفعيل_الشفافية_الكاملة.md', 'relicts'
]

for item in os.listdir(docs_dir):
    if item not in keep_list:
        try:
            shutil.move(os.path.join(docs_dir, item), os.path.join(relicts_dir, item))
            print(f"Moved: {item}")
        except Exception as e:
            print(f"Failed to move {item}: {e}")
