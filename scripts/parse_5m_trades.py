
import json
import pandas as pd
from datetime import datetime

log_path = r'D:\SovereignCanvas\arenaflows_v2_city\logs\flashback_trades_5m.log'
trades = []
with open(log_path, 'r', encoding='utf-8') as f:
    current_trade = None
    for line in f:
        if not line.strip(): continue
        try:
            data = json.loads(line)
        except:
            continue
            
        if data['action'] in ['LONG', 'SHORT']:
            current_trade = {
                'Type': data['action'],
                'Entry Time': datetime.fromtimestamp(data['timestamp']/1000).strftime('%Y-%m-%d %H:%M'),
                'Entry Price': data['price'],
                'Size': data['size']
            }
        elif data['action'] == 'EXIT' and current_trade:
            pnl = 0
            if current_trade['Type'] == 'LONG':
                pnl = (data['price'] - current_trade['Entry Price']) * current_trade['Size']
            else:
                pnl = (current_trade['Entry Price'] - data['price']) * current_trade['Size']
            
            pnl_pct = (pnl / (current_trade['Entry Price'] * current_trade['Size'])) * 100
            
            # Fee simulation (0.1% round trip)
            notional = current_trade['Entry Price'] * current_trade['Size']
            fees = notional * 0.001
            pnl_net = pnl - fees
            pnl_net_pct = (pnl_net / notional) * 100

            current_trade.update({
                'Exit Time': datetime.fromtimestamp(data['timestamp']/1000).strftime('%Y-%m-%d %H:%M'),
                'Exit Price': round(data['price'], 2),
                'PnL Net ($)': round(pnl_net, 2),
                'PnL Net (%)': round(pnl_net_pct, 2)
            })
            trades.append(current_trade)
            current_trade = None

if trades:
    df = pd.DataFrame(trades)
    # Remove Size and Entry Price for cleaner table
    display_df = df[['Type', 'Entry Time', 'Exit Time', 'PnL Net ($)', 'PnL Net (%)']]
    print(display_df.to_markdown(index=False))
else:
    print('No completed trades found.')
