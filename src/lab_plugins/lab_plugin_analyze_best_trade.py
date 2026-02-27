import json
from collections import defaultdict
import os
import sys
import subprocess

def run_forensic(context: dict) -> dict:
    project_root = context.get('project_root')
    
    def load_trades(file_path):
        with open(os.path.join(project_root, file_path), 'r', encoding='utf-8') as f:
            return [json.loads(l.strip()) for l in f.readlines() if l.strip()]
    
    def find_best_trade(trades):
        best_trade = max(trades, key=lambda t: t['pnl'])
        print("="*70)
        print(f"🏆 أكبر صفقة رابحة: [{best_trade['trade_id']}]")
        print("="*70)
        print(f"   الاتجاه  : {best_trade['direction']}")
        print(f"   الدخول   : {best_trade['entry_price']} @ {best_trade['entry_timestamp']}")
        print(f"   الخروج   : {best_trade['exit_price']} @ {best_trade['exit_timestamp']}")
        print(f"   PnL      : {best_trade['pnl']:+.2f} USDT")
        print(f"   النتيجة  : {best_trade['outcome']}\n")

    def print_entry_events(best_trade):
        entry_events = best_trade.get('entry_events', [])
        for ev in entry_events:
            src = ev.get('source', '?')
            typ = ev.get('type', ev.get('direction', '?'))
            conf = ev.get('confidence', '')
            desc = ev.get('description', ev.get('trend', ev.get('bias', '')))
            conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) else ""
            desc_str = f" | {desc}" if desc else ""
            print(f"   [{src}] {typ}{conf_str}{desc_str}")

    def print_exit_events(best_trade):
        exit_events = best_trade.get('exit_events', [])
        for ev in exit_events:
            src = ev.get('source', '?')
            typ = ev.get('type', ev.get('direction', '?'))
            conf = ev.get('confidence', '')
            desc = ev.get('description', ev.get('trend', ev.get('bias', '')))
            conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) else ""
            desc_str = f" | {desc}" if desc else ""
            print(f"   [{src}] {typ}{conf_str}{desc_str}")

    def find_candle_events(entry_ts):
        with open(os.path.join(project_root, 'logs/flashback_candle_events.jsonl'), 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip(): continue
                rec = json.loads(line)
                if entry_ts in str(rec.get('timestamp', '')):
                    print(f"🔬 تفاصيل شمعة الدخول من flashback_candle_events.jsonl")
                    print("="*70)
                    print(f"   الشمعة رقم  : {rec['candle_idx']}")
                    print(f"   الوقت       : {rec['timestamp']}")
                    print(f"   السعر       : O={rec['price']['open']} H={rec['price']['high']} L={rec['price']['low']} C={rec['price']['close']}")
                    print(f"   الحجم       : {rec['price']['volume']}")
                    print(f"   المركز      : {rec['position_state']}\n")
                    
                    detected_events = rec.get('detected_events', [])
                    for ev in detected_events:
                        src = ev.get('source', '?')
                        typ = ev.get('type', '?')
                        conf = ev.get('confidence', '')
                        conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) and conf else ""
                        extra = ev.get('description', ev.get('trend', ev.get('bias', ev.get('direction', ''))))
                        extra_str = f" → {extra}" if extra else ""
                        print(f"      🔹 [{src}] {typ}{conf_str}{extra_str}")
                    
                    indicator_state = rec.get('indicator_state', {})
                    for k, v in indicator_state.items():
                        if v not in (None, '', 'None', False, 0, 0.0):
                            print(f"      {k}: {v}")
                    
                    council_verdict = rec.get('council_verdict', {})
                    print(f"\n   ⚖️ قرار المجلس: {council_verdict}")
                    break

    mode = context.get('mode')
    
    if mode == 'best_trade':
        trades = load_trades('logs/flashback_trade_causation.jsonl')
        find_best_trade(trades)
        print("\n📥 أحداث الدخول (Entry Causation Events):")
        best_trade = max(trades, key=lambda t: t['pnl'])
        print_entry_events(best_trade)
        
        print("\n📤 أحداث الخروج (Exit Causation Events):")
        print_exit_events(best_trade)
    
    elif mode == 'candle_details':
        entry_ts = context.get('entry_timestamp')
        find_candle_events(entry_ts)

    return {}