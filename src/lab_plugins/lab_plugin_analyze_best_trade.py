import os
import json
import subprocess
from typing import Dict, Any

import polars as pl
import asyncio
from datetime import datetime

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))

def run_forensic(context: dict) -> dict:
    mode = context.get('mode')
    
    if not mode or mode == 'FULL_RECONSTRUCTION':
        # Load trades data
        with open(os.path.join(project_root, 'logs/flashback_trade_causation.jsonl'), encoding='utf-8') as f:
            trades = [json.loads(l) for l in f.readlines() if l.strip()]
        
        best_trade = max(trades, key=lambda t: t['pnl'])
        
        # Print the best trade details
        print("="*70)
        print(f"🏆 أكبر صفقة رابحة: [{best_trade['trade_id']}]")
        print("="*70)
        print(f"   الاتجاه  : {best_trade['direction']}")
        print(f"   الدخول   : {best_trade['entry_price']} @ {best_trade['entry_timestamp']}")
        print(f"   الخروج   : {best_trade['exit_price']} @ {best_trade['exit_timestamp']}")
        print(f"   PnL      : {best_trade['pnl']:+.2f} USDT")
        print(f"   النتيجة  : {best_trade['outcome']}\n")

        # Print entry causation events
        print("📥 أحداث الدخول (Entry Causation Events):")
        for ev in best_trade.get('entry_events', []):
            src = ev.get('source', '?')
            typ = ev.get('type', ev.get('direction', '?'))
            conf = ev.get('confidence', '')
            desc = ev.get('description', ev.get('trend', ev.get('bias', '')))
            conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) else ""
            desc_str = f" | {desc}" if desc else ""
            print(f"   [{src}] {typ}{conf_str}{desc_str}")

        # Print exit causation events
        print("\n📤 أحداث الخروج (Exit Causation Events):")
        for ev in best_trade.get('exit_events', []):
            src = ev.get('source', '?')
            typ = ev.get('type', ev.get('direction', '?'))
            conf = ev.get('confidence', '')
            desc = ev.get('description', ev.get('trend', ev.get('bias', '')))
            conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) else ""
            desc_str = f" | {desc}" if desc else ""
            print(f"   [{src}] {typ}{conf_str}{desc_str}")

        # Find candle events for the entry timestamp
        entry_ts = best_trade['entry_timestamp']
        with open(os.path.join(project_root, 'logs/flashback_candle_events.jsonl'), encoding='utf-8') as f:
            for line in f.readlines():
                if not line.strip(): continue
                rec = json.loads(line)
                if str(entry_ts) in str(rec.get('timestamp', '')):
                    print(f"\n🔬 تفاصيل شمعة الدخول من flashback_candle_events.jsonl")
                    print("="*70)
                    print(f"   الشمعة رقم  : {rec['candle_idx']}")
                    print(f"   الوقت       : {rec['timestamp']}")
                    print(f"   السعر       : O={rec['price']['open']} H={rec['price']['high']} L={rec['price']['low']} C={rec['price']['close']}")
                    print(f"   الحجم       : {rec['price']['volume']}")
                    print(f"   المركز      : {rec['position_state']}\n")
                    
                    print(f"\n🧲 كل الأحداث المكتشفة في هذه الشمعة [{rec['event_count']}]:")
                    for ev in rec.get('detected_events', []):
                        src = ev.get('source', '?')
                        typ = ev.get('type', '?')
                        conf = ev.get('confidence', '')
                        conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) and conf else ""
                        extra = ev.get('description', ev.get('trend', ev.get('bias', ev.get('direction', ''))))
                        extra_str = f" → {extra}" if extra else ""
                        print(f"      🔹 [{src}] {typ}{conf_str}{extra_str}")
                    
                    print(f"\n📊 حالة المؤشر (SwingMACD V4):")
                    ind = rec.get('indicator_state', {})
                    for k, v in ind.items():
                        if v not in (None, '', 'None', False, 0, 0.0):
                            print(f"      {k}: {v}")
                    
                    print(f"\n⚖️ قرار المجلس: {rec.get('council_verdict', {})}")
                    break
        print("="*70)
    else:
        raise ValueError("Unknown mode provided in context")

    return {"status": "success", "message": "Forensic run completed."}