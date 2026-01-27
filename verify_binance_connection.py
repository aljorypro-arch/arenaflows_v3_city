
import asyncio
import sys
import os

# Adds project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

try:
    import ccxt.async_support as ccxt
except ImportError:
    print("❌ Critical: 'ccxt' library not found. Please install it: pip install ccxt")
    sys.exit(1)

async def verify_connection():
    print("🌉 Sovereign Bridge: Connectivity Protocol Initiated (Standard v2025)...")
    
    # 1. Load Keys
    try:
        from config_sovereign import API_KEY, API_SECRET, Use_Testnet, SYSTEM_MODE
        print(f"🔑 Configuration Loaded: Mode={SYSTEM_MODE} | Testnet={Use_Testnet}")
    except ImportError:
        print("❌ Error: config_sovereign.py not found or invalid.")
        return

    # 2. Check for Default Keys
    if "YOUR_" in API_KEY or "YOUR_" in API_SECRET:
        print("⚠️  WARNING: It seems you haven't replaced the placeholder keys yet.")
        print(r"   Please edit 'd:\SovereignCanvas\arenaflows_v2_city\config_sovereign.py'")
        return

    # 3. Connect to Binance USDM (The correct class for Futures)
    try:
        exchange_config = {
            'apiKey': API_KEY,
            'secret': API_SECRET,
            'enableRateLimit': True,
        }
        
        # Using binanceusdm instead of binance to avoid Spot/Delivery/SAPI lookup errors
        exchange = ccxt.binanceusdm(exchange_config)
        
        if Use_Testnet:
            # The NEW way for 2025 (Demo Trading / Mock Trading)
            # This replaces set_sandbox_mode(True) which is deprecated for Binance
            try:
                exchange.enable_demo_trading(True)
                print("🧪 Demo Trading Mode (Binance Mock): ACTIVATED")
            except AttributeError:
                # If the user has an older CCXT version
                print("⚠️  Warning: enable_demo_trading not found. Trying fallback to sandbox mode...")
                exchange.set_sandbox_mode(True)
        
        # 4. Ping Server
        print("📡 Pinging Binance Servers (Futures USDM)...")
        await exchange.load_markets()
        print("✅ Markets Loaded Successfully.")
        
        # 5. Check Balance
        print("💰 Checking Balance...")
        balance = await exchange.fetch_balance()
        
        # In Futures, USDT is the base
        usdt_info = balance.get('USDT', {})
        total_bal = usdt_info.get('total', 0.0)
        free_bal = usdt_info.get('free', 0.0)
        
        print(f"\n✨ CONNECTION SUCCESSFUL!")
        print(f"   🏦 Wallet Balance: {total_bal:.2f} USDT")
        print(f"   💸 Available:      {free_bal:.2f} USDT")
        
        await exchange.close()
        
    except Exception as e:
        print(f"\n❌ CONNECTION FAILED: {str(e)}")
        print("\n💡 Tip: If you see 'API-key format invalid', check if you used Testnet keys from https://testnet.binancefuture.com/")
        print("   If you see '401 Unauthorized', check your API Secret.")
        if 'exchange' in locals():
            await exchange.close()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(verify_connection())
