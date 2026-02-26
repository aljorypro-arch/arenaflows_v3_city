import json
import pandas as pd

lines = open('logs/flashback_trade_causation.jsonl', encoding='utf-8').readlines()
trades = [json.loads(l) for l in lines if l.strip()]
df = pd.DataFrame(trades)

print("\n" + "="*70)
print("📊 كل الصفقات (Trade Causation Report)")
print("="*70)
for _, row in df.iterrows():
    icon = "✅" if row['outcome'] == 'WIN' else ("❌" if row['outcome'] == 'LOSE' else "➖")
    print(f"\n{icon} [{row['trade_id']}] {row['direction']}")
    print(f"   Entry : {row['entry_price']} @ {row['entry_timestamp']}")
    print(f"   Exit  : {row['exit_price']} @ {row['exit_timestamp']}")
    print(f"   PnL   : {row['pnl']:+.2f} USDT | {row['outcome']}")
    print(f"   أسباب الدخول  [{len(row['entry_event_types'])}]: {', '.join(row['entry_event_types'])}")
    print(f"   أسباب الخروج  [{len(row['exit_event_types'])}]: {', '.join(row['exit_event_types'])}")

print("\n" + "="*70)
print("🔍 تحليل الأنماط")
print("="*70)
win_count  = (df['outcome'] == 'WIN').sum()
lose_count = (df['outcome'] == 'LOSE').sum()
total_pnl  = df['pnl'].sum()
print(f"   ✅ صفقات رابحة : {win_count}")
print(f"   ❌ صفقات خاسرة: {lose_count}")
print(f"   💰 PnL الإجمالي: {total_pnl:+.2f} USDT")

print("\n📌 أحداث الصفقات الرابحة (Entry Events):")
if win_count > 0:
    win_events = df[df['outcome'] == 'WIN']['entry_event_types'].explode().value_counts()
    for ev, cnt in win_events.items():
        print(f"   [{cnt}x] {ev}")

print("\n📌 أحداث الصفقات الخاسرة (Entry Events):")
if lose_count > 0:
    lose_events = df[df['outcome'] == 'LOSE']['entry_event_types'].explode().value_counts()
    for ev, cnt in lose_events.items():
        print(f"   [{cnt}x] {ev}")

print("\n📌 أحداث الخروج الأكثر شيوعاً:")
exit_events = df['exit_event_types'].explode().value_counts()
for ev, cnt in exit_events.items():
    print(f"   [{cnt}x] {ev}")
print("="*70)
