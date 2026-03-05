import os
import sys
import ccxt
from typing import Dict

# Add path to find config
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

try:
    from scripts.config_sovereign import API_KEY, API_SECRET
except ImportError:
    from config_sovereign import API_KEY, API_SECRET

def test_connection(testnet: bool) -> bool:
    try:
        exchange = ccxt.binanceusdm({
            'apiKey': API_KEY,
            'secret': API_SECRET,
            'timeout': 10000,
            'enableRateLimit': True
        })
        exchange.set_sandbox_mode(testnet)
        
        # Try a public endpoint first (check network)
        exchange.load_markets()
        
        # Try a private endpoint
        balance = exchange.fetch_balance()
        print(f"✅ SUCCESS: Keys work on {'TESTNET' if testnet else 'MAINNET'}")
        return True
    except Exception as e:
        print(f"❌ FAILED on {'TESTNET' if testnet else 'MAINNET'}: {str(e)}")
        return False

def run_forensic(context: Dict) -> Dict:
    mainnet_ok = False
    testnet_ok = False
    
    # Default to testing both networks
    for mode in [False, True]:
        if mode == context.get('mode', False):
            ok = test_connection(mode)
            if mode:
                testnet_ok = ok
            else:
                mainnet_ok = ok
    
    result = {
        "mainnet_ok": mainnet_ok,
        "testnet_ok": testnet_ok,
        "conclusion": f"Use MAINNET (Set Use_Testnet = False)" if mainnet_ok else (
            f"Use TESTNET (Set Use_Testnet = True)" if testnet_ok else
            "⚠️ CONCLUSION: Keys are invalid/expired for both."
        )
    }
    
    return result

# Example usage:
context = {"mode": False}
print(run_forensic(context))