import os
import re

root_dir = r"d:\arenaflows_v3_city"

regex_replacements = [
    (re.compile(r"d:\\arenaflows_v3_city", re.IGNORECASE), r"d:\arenaflows_v3_city"),
    (re.compile(r"d:/arenaflows_v3_city", re.IGNORECASE), r"d:/arenaflows_v3_city"),
    (re.compile(r"d:\\\\sovereigncanvas\\\\arenaflows_v2_city", re.IGNORECASE), r"d:\\\\arenaflows_v3_city")
]

exclude_dirs = {'.git', 'file_unused', 'archive', 'relicts'}
exclude_files = {'.pyd', '.pyc', '.dll', '.exe', '.db', 'sovereign_court.db', 'council_court.db', '.sqlite'}

modified_count = 0

for root, dirs, files in os.walk(root_dir):
    dirs[:] = [d for d in dirs if d not in exclude_dirs]
    
    for file in files:
        if any(file.endswith(ext) for ext in exclude_files):
            continue
            
        filepath = os.path.join(root, file)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                
            new_content = content
            for pattern, repl in regex_replacements:
                new_content = pattern.sub(repl, new_content)
                
            if new_content != content:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                modified_count += 1
                print(f"Patched: {filepath.replace(root_dir, '')}")
        except Exception as e:
            pass

print(f"\n[DONE] Total files modified: {modified_count}")
