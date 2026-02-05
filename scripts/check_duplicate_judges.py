import os
import re

strategies_path = r"d:\SovereignCanvas\arenaflows_v2_city\src\strategies"
class_names = {}

for filename in os.listdir(strategies_path):
    if filename.endswith('.py') and not filename.startswith('__'):
        filepath = os.path.join(strategies_path, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                # البحث عن class Judge_
                matches = re.findall(r'^class (Judge_\w+)\(', content, re.MULTILINE)
                for class_name in matches:
                    if class_name not in class_names:
                        class_names[class_name] = []
                    class_names[class_name].append(filename)
        except Exception as e:
            print(f"Error reading {filename}: {e}")

# طباعة التعارضات
print("=" * 60)
print("🔍 البحث عن تعارضات أسماء الكلاسات")
print("=" * 60)

duplicates_found = False
for class_name, files in sorted(class_names.items()):
    if len(files) > 1:
        duplicates_found = True
        print(f"\n❌ تعارض: {class_name}")
        for f in files:
            print(f"   - {f}")

if not duplicates_found:
    print("\n✅ لا توجد تعارضات! كل قاضٍ له ملف فريد.")
    print(f"\n📊 إجمالي القضاة: {len(class_names)}")
    print("\nالقضاة المتاحة:")
    for class_name in sorted(class_names.keys()):
        print(f"  ✓ {class_name}")
