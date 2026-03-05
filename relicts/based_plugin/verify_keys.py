
import ccxt
import sys
import os

# Add path to find config
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

try:
    try:
        from scripts.config_sovereign import API_KEY, API_SECRET
    except ImportError:
        from config_sovereign import API_KEY, API_SECRET
except ImportError:
    print("❌ Critical: Could not import config_sovereign")
    sys.exit(1)

print(f"🔑 Testing Keys: {API_KEY[:4]}...{API_KEY[-4:]}")

def test_connection(testnet: bool):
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

print("\n--- Testing MAINNET ---")
mainnet_ok = test_connection(False)

print("\n--- Testing TESTNET ---")
testnet_ok = test_connection(True)

if not mainnet_ok and not testnet_ok:
    print("\n⚠️ CONCLUSION: Keys are invalid/expired for both.")
elif mainnet_ok:
    print("\n✅ CONCLUSION: Use MAINNET (Set Use_Testnet = False)")
elif testnet_ok:
    print("\n✅ CONCLUSION: Use TESTNET (Set Use_Testnet = True)")
