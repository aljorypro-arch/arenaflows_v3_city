import os

filepath = r'D:\SovereignCanvas\arenaflows_v2_city\data\challenges\1\BTCUSDT_15m_DOWNTREND_canvas_20260301_220355.html'

try:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replace pane_price with candle_pane
    old_ema = "chart.createIndicator('EMA', true, { id: 'pane_price', shortName: 'EMA', calcParams: [200] });"
    new_ema = "chart.createIndicator('EMA', true, { id: 'candle_pane', shortName: 'EMA', calcParams: [200] });"
    content = content.replace(old_ema, new_ema)

    old_vwap = "chart.createIndicator('VWAP', true, { id: 'pane_price', shortName: 'VWAP' });"
    new_vwap = "chart.createIndicator('VWAP', true, { id: 'candle_pane', shortName: 'VWAP' });"
    content = content.replace(old_vwap, new_vwap)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
        
    print("SUCCESS: HTML updated.")
except Exception as e:
    print(f"FAILED: {e}")
