import json

trades = [json.loads(l) for l in open('logs/flashback_trade_causation.jsonl', encoding='utf-8') if l.strip()]
target = {t['trade_id']: t for t in trades if t['trade_id'] in ['T0006', 'T0009']}

for tid in ['T0006', 'T0009']:
    t = target.get(tid)
    if not t:
        print(f"⚠️ {tid} غير موجودة"); continue

    print(f"\n{'='*70}")
    print(f"❌ [{t['trade_id']}] {t['direction']} | {t['outcome']} | PnL: {t['pnl']:+.2f} USDT")
    print(f"{'='*70}")
    print(f"   الدخول : {t['entry_price']} @ {t['entry_timestamp']}")
    print(f"   الخروج : {t['exit_price']} @ {t['exit_timestamp']}")

    print(f"\n📥 أحداث الدخول [{len(t['entry_events'])}]:")
    for ev in t['entry_events']:
        src  = ev.get('source','?')
        typ  = ev.get('type','?')
        conf = ev.get('confidence','')
        conf_str = f" | Conf: {conf:.0%}" if isinstance(conf, float) and conf else ""
        extra = ev.get('description', ev.get('trend', ev.get('direction', ev.get('bias',''))))
        print(f"   🔹 [{src}] {typ}{conf_str}" + (f" → {extra}" if extra else ""))

    print(f"\n📤 أحداث الخروج [{len(t['exit_events'])}]:")
    for ev in t['exit_events']:
        src  = ev.get('source','?')
        typ  = ev.get('type','?')
        conf = ev.get('confidence','')
        conf_str = f" | Conf: {conf:.0%}" if isinstance(conf, float) and conf else ""
        extra = ev.get('description', ev.get('trend', ev.get('direction', ev.get('bias',''))))
        print(f"   🔸 [{src}] {typ}{conf_str}" + (f" → {extra}" if extra else ""))

    # شمعة الدخول
    entry_ts = t['entry_timestamp']
    with open('logs/flashback_candle_events.jsonl', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            rec = json.loads(line)
            if entry_ts in str(rec.get('timestamp','')):
                ind = rec.get('indicator_state', {})
                print(f"\n📊 حالة المؤشر عند الدخول:")
                for k,v in ind.items():
                    if v not in (None,'','None',False,0,0.0):
                        print(f"   {k}: {v}")
                verdict = rec.get('council_verdict', {})
                print(f"\n⚖️ سبب قرار المجلس للدخول:")
                print(f"   {verdict.get('reason','لا يوجد')}")
                print(f"\n🔍 تشخيص لماذا دخل النظام:")
                entry_sources = [e.get('source','') for e in t['entry_events']]
                has_bos = any('URANUS' in s and 'BOS' in str(t['entry_event_types']) for s in entry_sources)
                has_ob  = any('URANUS' in s and 'ORDER_BLOCK' in str(t['entry_event_types']) for s in entry_sources)
                council_conf = t['entry_events'][-1].get('confidence',0) if t['entry_events'] else 0
                if not has_bos:
                    print(f"   ⚠️ لا يوجد BOS (لا تأكيد هيكلي)")
                if not has_ob:
                    print(f"   ⚠️ لا يوجد ORDER_BLOCK (لا منطقة دعم/مقاومة)")
                print(f"   📌 النظام دخل بناءً على: {t['entry_event_types']}")
                break

print("\n" + "="*70)
print("💡 المقارنة مع الصفقات الرابحة:")
print("="*70)
print("   ✅ T0005/T0007 = BOS + ORDER_BLOCK + COUNCIL (85-90%)")
print("   ❌ T0006/T0009 = بدون BOS ولا ORDER_BLOCK")
print("   → الفلتر الذهبي الجديد في V2 سيمنع هذا النوع")
