import pandas as pd
import sys
import os

# Add src to path to import DataVault
sys.path.append(r'd:\SovereignCanvas\arenaflows_v2_city\src')
from data.data_vault import DataVault

def main():
    original_file = r'd:\SovereignCanvas\arenaflows_v2_city\data\flashback_data_15m.csv'
    output_file = r'd:\SovereignCanvas\arenaflows_v2_city\data\flashback_data_15m_2000_candles.csv'
    
    # Load original data
    df_original = pd.read_csv(original_file)
    start_time_str = df_original['time'].iloc[0]
    print(f"Original start time: {start_time_str}")
    print(f"Original shape: {df_original.shape}")
    
    vault = DataVault(data_dir=r'd:\SovereignCanvas\arenaflows_v2_city\data\parquet_db')
    
    # Fetch 1000 previous candles
    df_new = vault.fetch_previous_candles(
        symbol='BTCUSDT',
        interval='15m',
        end_time_str=start_time_str,
        limit=1000
    )
    
    if df_new.empty:
        print("Failed to fetch new candles")
        return

    # Add timestamp column (ms)
    df_new['timestamp'] = (pd.to_datetime(df_new['time']).view('int64') // 10**6)
        
    # Reorder columns to match original
    cols = ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'time']
    df_new = df_new[cols]
    df_original = df_original[cols]
    
    # Combine
    df_combined = pd.concat([df_new, df_original], ignore_index=True)
    
    # Save
    df_combined.to_csv(output_file, index=False)
    print(f"Saved {len(df_combined)} candles to {output_file}")

if __name__ == '__main__':
    main()
