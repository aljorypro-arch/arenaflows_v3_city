import os
import sys
import pandas as pd
import logging

# Add Project Root to Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.lab.forge import SovereignForge

# Setup Logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("LabTest")

from src.data.data_vault import DataVault

def load_real_data(symbol="BTCUSDT", timeframe="1h"):
    """Loads REAL market data from the Sovereign Vault."""
    try:
        # Path to Parquet DB
        db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../data/parquet_db"))
        
        vault = DataVault(data_dir=db_path)
        print(f"📡 [LAB] Accessing Sovereign Data Vault at: {timeframe}")
        
        df = vault.get_data(symbol, timeframe=timeframe)
        if df is None or len(df) == 0:
            raise Exception("Vault returned empty data")
            
        return df
        
    except Exception as e:
        logger.warning(f"⚠️ Failed to load real data: {e}. Falling back to Synthetic.")
        return load_sample_data()

def load_sample_data():
    """Generates dummy data for testing if no DB is present."""
    # Synthetic Data
    dates = pd.date_range(start="2025-01-01", periods=1000, freq="1h")
    import numpy as np
    close = np.random.normal(100, 5, 1000).cumsum() + 1000
    df = pd.DataFrame({
        "timestamp": dates,
        "open": close + np.random.normal(0, 2, 1000),
        "high": close + np.random.normal(2, 2, 1000),
        "low": close - np.random.normal(2, 1000),
        "close": close,
        "volume": np.random.randint(100, 1000, 1000)
    })
    df.set_index("timestamp", inplace=True)
    return df

if __name__ == "__main__":
    print("🧪 [LAB] Starting Sovereign Forge Test Protocol...")
    
    # 1. Load Data
    symbol = "BTCUSDT"
    df = load_real_data(symbol, "1h")
    print(f"✅ [LAB] Data Loaded for {symbol}: {len(df)} candles.")
    
    # 2. Ignite Forge
    forge = SovereignForge(df, population_size=10)
    
    # 3. Evolve
    print("🔥 [LAB] Igniting Genetic Engine...")
    best_genome = forge.evolve(generations=3)
    
    # 4. Result
    print("\n💎 [RESULT] SOVEREIGN OPTIMIZED GENOME FOUND:")
    print(best_genome)
    print("\n✅ Test Complete. The Forge is Online.")
