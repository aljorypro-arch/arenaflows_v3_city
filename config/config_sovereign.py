"""
🔐 Sovereign Configuration (PRIVATE)
This file governs the connection to the Binance Empire.
WARNING: Keep your API Keys SECRET. Do not share this file.
"""

# =========================================================
# 🔑 BINANCE API KEYS (TESTNET / LIVE)
# =========================================================
# ضع مفاتيحك هنا بين علامات التنصيص
API_KEY = "NNDGVoCPAXlZBziYxRBMqWPZl8ikwx0Dx42zrh5FXBnZrCzEQ466GK6LDfHqzLSk"
API_SECRET = "BVQHRZlPrxgnHppfg42NscrdGZNbSlTEFafWocVZDsehfytVgNUmaGcOz3khy4GE"

# =========================================================
# ⚙️ SYSTEM SETTINGS
SYSTEM_MODE = "DEMO"  # Options: 'DEMO' (Testnet), 'LIVE' (Real Money)
Use_Testnet = True    # Set to False for Real Money

# Symbol to Trade
TARGET_SYMBOL = "BTCUSDT"

# --- NETWORK ---
# Set to True to use Binance Testnet
# Use_Testnet = False

# --- RISK SETTINGS ---
LEVERAGE = 1  # 1x for Spot, >1 for Futures
RISK_PER_TRADE = 0.01  # 1% per trade
