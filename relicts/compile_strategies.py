from src.compiler.transpiler import ArenascriptTranspiler
import os

t = ArenascriptTranspiler()
strategies = {
    "WhaleHunter": r'D:\SovereignCanvas\arenaflows_v2_city\src\strategies\WhaleHunterV2.arena',
    "SonTrust": r'D:\SovereignCanvas\arenaflows_v2_city\src\strategies\TheSonTrustV2.arena'
}

for name, path in strategies.items():
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            code = f.read()
            py_code = t.transpile(name, code)
            target = f'D:\\SovereignCanvas\\arenaflows_v2_city\\src\\agents\\strategy_{name.lower()}.py'
            with open(target, 'w', encoding='utf-8') as tf:
                tf.write(py_code)
            print(f"✅ Transpiled {name} -> {target}")
    else:
        print(f"❌ Missing: {path}")
