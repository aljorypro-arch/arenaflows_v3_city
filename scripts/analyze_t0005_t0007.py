import json

trades = [json.loads(l) for l in open('logs/flashback_trade_causation.jsonl', encoding='utf-8') if l.strip()]
target = {t['trade_id']: t for t in trades if t['trade_id'] in ['T0005', 'T0007']}

for tid in ['T0005', 'T0007']:
    t = target.get(tid)
    if not t:
        print(f"⚠️ {tid} غير موجودة في السجل")
        continue
    icon = "✅" if t['outcome'] == 'WIN' else "❌"
    print(f"\n{'='*70}")
    print(f"{icon} [{t['trade_id']}] {t['direction']} | {t['outcome']} | PnL: {t['pnl']:+.2f} USDT")
    print(f"{'='*70}")
    print(f"   الدخول : {t['entry_price']} @ {t['entry_timestamp']}")
    print(f"   الخروج : {t['exit_price']} @ {t['exit_timestamp']}")

    print(f"\n📥 أحداث الدخول [{len(t['entry_events'])}]:")
    for ev in t['entry_events']:
        src  = ev.get('source', '?')
        typ  = ev.get('type', '?')
        conf = ev.get('confidence', '')
        conf_str = f" | Conf: {conf:.0%}" if isinstance(conf, float) and conf else ""
        desc = ev.get('description', ev.get('trend', ev.get('direction', ev.get('bias', ''))))
        desc_str = f" → {desc}" if desc else ""
        print(f"   🔹 [{src}] {typ}{conf_str}{desc_str}")

    print(f"\n📤 أحداث الخروج [{len(t['exit_events'])}]:")
    for ev in t['exit_events']:
        src  = ev.get('source', '?')
        typ  = ev.get('type', '?')
        conf = ev.get('confidence', '')
        conf_str = f" | Conf: {conf:.0%}" if isinstance(conf, float) and conf else ""
        desc = ev.get('description', ev.get('trend', ev.get('direction', ev.get('bias', ''))))
        desc_str = f" → {desc}" if desc else ""
        print(f"   🔸 [{src}] {typ}{conf_str}{desc_str}")

    # شمعة الدخول من candle_events
    entry_ts = t['entry_timestamp']
    with open('logs/flashback_candle_events.jsonl', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            rec = json.loads(line)
            if entry_ts in str(rec.get('timestamp', '')):
                print(f"\n🔬 حالة المؤشر عند الدخول (SwingMACD V4):")
                ind = rec.get('indicator_state', {})
                for k, v in ind.items():
                    if v not in (None, '', 'None', False, 0, 0.0):
                        print(f"   {k}: {v}")
                verdict = rec.get('council_verdict', {})
                print(f"\n⚖️ سبب قرار المجلس:")
                print(f"   {verdict.get('reason', 'لا يوجد')}")
                break
