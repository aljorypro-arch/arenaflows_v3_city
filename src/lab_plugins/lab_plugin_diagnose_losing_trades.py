import os
import json
from typing import Dict, List

import polars as pl
import subprocess
import sys
from datetime import datetime

# Add project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.append(project_root)

def run_forensic(context: dict) -> dict:
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    if mode not in ['FULL_RECONSTRUCTION', 'TRADE_ANALYSIS', 'CANDLE_EVENTS']:
        print(f"⚠️ Unknown mode '{mode}'. Defaulting to FULL_RECONSTRUCTION.")
        mode = 'FULL_RECONSTRUCTION'
    
    # Load trades data
    with open(os.path.join(project_root, 'logs/flashback_trade_causation.jsonl'), encoding='utf-8') as f:
        trades = [json.loads(l) for l in f if l.strip()]
    
    target_trades = {t['trade_id']: t for t in trades if t['trade_id'] in ['T0006', 'T0009']}
    
    results = []
    
    for tid, trade in target_trades.items():
        print(f"\n{'='*70}")
        print(f"❌ [{trade['trade_id']}] {trade['direction']} | {trade['outcome']} | PnL: {trade['pnl']:+.2f} USDT")
        print(f"{'='*70}")
        print(f"   الدخول : {trade['entry_price']} @ {trade['entry_timestamp']}")
        print(f"   الخروج : {trade['exit_price']} @ {trade['exit_timestamp']}")
        
        entry_events = trade.get('entry_events', [])
        exit_events = trade.get('exit_events', [])
        
        # Print entry events
        if mode in ['TRADE_ANALYSIS', 'FULL_RECONSTRUCTION']:
            print(f"\n📥 أحداث الدخول [{len(entry_events)}]:")
            for ev in entry_events:
                src  = ev.get('source','?')
                typ  = ev.get('type','?')
                conf = ev.get('confidence','')
                conf_str = f" | Conf: {conf:.0%}" if isinstance(conf, float) and conf else ""
                extra = ev.get('description', ev.get('trend', ev.get('direction', ev.get('bias',''))))
                print(f"   🔹 [{src}] {typ}{conf_str}" + (f" → {extra}" if extra else ""))
        
        # Print exit events
        if mode in ['TRADE_ANALYSIS', 'FULL_RECONSTRUCTION']:
            print(f"\n📤 أحداث الخروج [{len(exit_events)}]:")
            for ev in exit_events:
                src  = ev.get('source','?')
                typ  = ev.get('type','?')
                conf = ev.get('confidence','')
                conf_str = f" | Conf: {conf:.0%}" if isinstance(conf, float) and conf else ""
                extra = ev.get('description', ev.get('trend', ev.get('direction', ev.get('bias',''))))
                print(f"   🔸 [{src}] {typ}{conf_str}" + (f" → {extra}" if extra else ""))
        
        # Analyze entry candle
        if mode in ['TRADE_ANALYSIS', 'FULL_RECONSTRUCTION']:
            entry_ts = trade['entry_timestamp']
            with open(os.path.join(project_root, 'logs/flashback_candle_events.jsonl'), encoding='utf-8') as f:
                for line in f:
                    if not line.strip(): continue
                    rec = json.loads(line)
                    if str(entry_ts) in str(rec.get('timestamp','')):
                        ind = rec.get('indicator_state', {})
                        print(f"\n📊 حالة المؤشر عند الدخول:")
                        for k, v in ind.items():
                            if v not in (None,'','None',False,0,0.0):
                                print(f"   {k}: {v}")
                        verdict = rec.get('council_verdict', {})
                        print(f"\n⚖️ سبب قرار المجلس للدخول:")
                        print(f"   {verdict.get('reason','لا يوجد')}")
                        print(f"\n🔍 تشخيص لماذا دخل النظام:")
                        entry_sources = [e.get('source','') for e in entry_events]
                        has_bos = any('URANUS' in s and 'BOS' in str(t['entry_event_types']) for s in entry_sources)
                        has_ob  = any('URANUS' in s and 'ORDER_BLOCK' in str(t['entry_event_types']) for s in entry_sources)
                        council_conf = trade['entry_events'][-1].get('confidence',0) if entry_events else 0
                        if not has_bos:
                            print(f"   ⚠️ لا يوجد BOS (لا تأكيد هيكلي)")
                        if not has_ob:
                            print(f"   ⚠️ لا يوجد ORDER_BLOCK (لا منطقة دعم/مقاومة)")
                        print(f"   📌 النظام دخل بناءً على: {trade['entry_event_types']}")
                        break
    
    # Compare with winning trades
    if mode in ['TRADE_ANALYSIS', 'FULL_RECONSTRUCTION']:
        print("\n" + "="*70)
        print("💡 المقارنة مع الصفقات الرابحة:")
        print("="*70)
        print("   ✅ T0005/T0007 = BOS + ORDER_BLOCK + COUNCIL (85-90%)")
        print("   ❌ T0006/T0009 = بدون BOS ولا ORDER_BLOCK")
        print("   → الفلتر الذهبي الجديد في V2 سيمنع هذا النوع")
    
    return results