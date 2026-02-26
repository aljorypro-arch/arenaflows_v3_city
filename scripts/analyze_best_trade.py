import json

# تحميل الصفقات
trades = [json.loads(l) for l in open('logs/flashback_trade_causation.jsonl', encoding='utf-8') if l.strip()]

# إيجاد أكبر صفقة ربحاً
best_trade = max(trades, key=lambda t: t['pnl'])

print("="*70)
print(f"🏆 أكبر صفقة رابحة: [{best_trade['trade_id']}]")
print("="*70)
print(f"   الاتجاه  : {best_trade['direction']}")
print(f"   الدخول   : {best_trade['entry_price']} @ {best_trade['entry_timestamp']}")
print(f"   الخروج   : {best_trade['exit_price']} @ {best_trade['exit_timestamp']}")
print(f"   PnL      : {best_trade['pnl']:+.2f} USDT")
print(f"   النتيجة  : {best_trade['outcome']}")

print("\n📥 أحداث الدخول (Entry Causation Events):")
for ev in best_trade.get('entry_events', []):
    src  = ev.get('source', '?')
    typ  = ev.get('type', ev.get('direction', '?'))
    conf = ev.get('confidence', '')
    desc = ev.get('description', ev.get('trend', ev.get('bias', '')))
    conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) else ""
    desc_str = f" | {desc}" if desc else ""
    print(f"   [{src}] {typ}{conf_str}{desc_str}")

print("\n📤 أحداث الخروج (Exit Causation Events):")
for ev in best_trade.get('exit_events', []):
    src  = ev.get('source', '?')
    typ  = ev.get('type', ev.get('direction', '?'))
    conf = ev.get('confidence', '')
    desc = ev.get('description', ev.get('trend', ev.get('bias', '')))
    conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) else ""
    desc_str = f" | {desc}" if desc else ""
    print(f"   [{src}] {typ}{conf_str}{desc_str}")

# الآن نبحث في أحداث الشمعة المقابلة لوقت الدخول
print("\n" + "="*70)
print(f"🔬 تفاصيل شمعة الدخول من flashback_candle_events.jsonl")
print("="*70)

entry_ts = best_trade['entry_timestamp']
with open('logs/flashback_candle_events.jsonl', encoding='utf-8') as f:
    for line in f:
        if not line.strip(): continue
        rec = json.loads(line)
        if entry_ts in str(rec.get('timestamp', '')):
            print(f"   الشمعة رقم  : {rec['candle_idx']}")
            print(f"   الوقت       : {rec['timestamp']}")
            print(f"   السعر       : O={rec['price']['open']} H={rec['price']['high']} L={rec['price']['low']} C={rec['price']['close']}")
            print(f"   الحجم       : {rec['price']['volume']}")
            print(f"   المركز      : {rec['position_state']}")
            print(f"\n   🧲 كل الأحداث المكتشفة في هذه الشمعة [{rec['event_count']}]:")
            for ev in rec.get('detected_events', []):
                src  = ev.get('source', '?')
                typ  = ev.get('type', '?')
                conf = ev.get('confidence', '')
                conf_str = f" | Conf: {conf:.2%}" if isinstance(conf, float) and conf else ""
                extra = ev.get('description', ev.get('trend', ev.get('bias', ev.get('direction', ''))))
                extra_str = f" → {extra}" if extra else ""
                print(f"      🔹 [{src}] {typ}{conf_str}{extra_str}")
            print(f"\n   📊 حالة المؤشر (SwingMACD V4):")
            ind = rec.get('indicator_state', {})
            for k, v in ind.items():
                if v not in (None, '', 'None', False, 0, 0.0):
                    print(f"      {k}: {v}")
            print(f"\n   ⚖️ قرار المجلس: {rec.get('council_verdict', {})}")
            break
print("="*70)
