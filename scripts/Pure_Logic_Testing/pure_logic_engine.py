import sys
import os
import glob
import json
import pandas as pd
import numpy as np
import asyncio
from datetime import datetime
from tqdm import tqdm

def clean_serializable(obj):
    if isinstance(obj, dict):
        return {k: clean_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_serializable(v) for v in obj]
    elif isinstance(obj, (np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, (np.int64, np.int32)):
        return int(obj)
    return obj

# إضافة مسار المشروع
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.strategies.Judge_Sovereign_Sweep import Judge_Sovereign_Sweep
from src.core.bus_v2_multisymbol import MultiSymbolMessageBus

class PureLogicLab:
    def __init__(self, symbol="BTCUSDT"):
        self.symbol = symbol
        self.bus = MultiSymbolMessageBus()
        self.judge = Judge_Sovereign_Sweep("Atomic_Sweep", self.bus)
        self.results = []
        
    async def setup(self):
        # محاكاة البيئة الدنيا للقاضي
        await self.judge.setup()
        # توجيه طلبات السوق إلى هذا الفصل (Mock)
        self.judge.market = self 
        
    async def get_position(self, symbol):
        # وضعية Mock: القاضي لا يملك صفقات مفتوحة في اختبار المنطق الصرف
        class MockPos: size = 0; side = "NONE"
        return MockPos()

    def load_data(self, file_path):
        print(f"📂 Loading Data: {file_path}")
        df = pd.read_parquet(file_path).reset_index()
        # التأكد من الترتيب الزمني
        if 'timestamp' in df.columns:
            df = df.sort_values('timestamp')
        return df

    async def run_test(self, df, lookahead=12):
        """
        lookahead: عدد الشموع المستقبلية لفحص صحة التوقع
        """
        total = len(df) - 200 - lookahead
        pbar = tqdm(total=total, desc="🧪 Pure Logic Testing")
        
        hit_count = 0
        miss_count = 0
        signal_count = 0
        
        start_time = datetime.now()

        for i in range(200, len(df) - lookahead):
            # توفير نافذة البيانات للقاضي عبر خاصية ohlcv_data المعتمدة
            current_df = df.iloc[:i+1]
            self.judge.ohlcv_data = current_df
            
            # تصفير الكاش الداخلي لضمان حساب جديد تماماً لكل شمعة لكل قاضي يستخدم BaseAgent
            if hasattr(self.judge, '_swing_cache'):
                self.judge._swing_cache = {}
            
            # استدعاء القاضي للحكم (بدون محاكي)
            verdict = await self.judge.get_verdict(self.symbol)
            
            direction = verdict.get('direction', 'WAIT')
            comment = verdict.get('comment', 'Scanning...')
            
            if direction in ['LONG', 'SHORT'] or "PATTERN FOUND" in comment or "PATTERN:" in comment or "REJECTED" in comment:
                entry_price = df.iloc[i]['close']
                
                if direction in ['LONG', 'SHORT']:
                    signal_count += 1
                    print(f"\n🎯 SIGNAL FOUND! {direction} at {entry_price} | {comment}")
                    future_prices = df.iloc[i+1 : i+1+lookahead]['close'].values
                    is_hit = False
                    if direction == 'LONG':
                        if np.max(future_prices) > entry_price * 1.005:
                            is_hit = True
                    elif direction == 'SHORT':
                        if np.min(future_prices) < entry_price * 0.995:
                            is_hit = True
                    
                    if is_hit: hit_count += 1
                    else: miss_count += 1
                elif "PATTERN" in comment:
                    print(f"\n⚖️ {comment}")
                    is_hit = None
                else:
                    is_hit = None

                self.results.append({
                    'timestamp': df.iloc[i]['timestamp'],
                    'price': entry_price,
                    'verdict': direction,
                    'confidence': verdict.get('confidence', 0),
                    'comment': comment,
                    'is_hit': is_hit,
                    'debug_waves': clean_serializable(verdict.get('debug_waves', {}))
                })

            pbar.update(1)
            
        pbar.close()
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # النتائج النهائية
        hit_rate = (hit_count / signal_count * 100) if signal_count > 0 else 0
        print(f"\n" + "="*40)
        print(f"🏁 PURE LOGIC RESULTS: {self.judge.name}")
        print(f"="*40)
        print(f"⏱️ Duration: {duration:.2f}s")
        print(f"🚀 Speed: {total/duration:.2f} candles/sec")
        print(f"📡 Total Signals: {signal_count}")
        print(f"🎯 Hit Rate: {hit_rate:.2f}%")
        print(f"✅ Hits: {hit_count} | ❌ Misses: {miss_count}")
        print(f"="*40)

        # 💾 حفظ التقرير البصري
        report_df = pd.DataFrame(self.results)
        if not report_df.empty:
            os.makedirs("docs/REPORTS/PURE_LOGIC", exist_ok=True)
            filename = f"docs/REPORTS/PURE_LOGIC/pure_lab_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            report_df.to_csv(filename, index=False)
            print(f"💾 Visual Report Saved: {filename}")

        return self.results

async def main():
    lab = PureLogicLab()
    await lab.setup()
    
    data_path = "data/parquet_db/BTCUSDT_15m.parquet"
    if not os.path.exists(data_path):
        print("❌ Data file not found!")
        return
        
    df = lab.load_data(data_path)
    # نأخذ عينة من آخر 1000 شمعة ونعيد ترتيب الفهرس لتبدأ من 0
    df_sample = df.tail(1000).reset_index(drop=True)
    
    await lab.run_test(df_sample)

if __name__ == "__main__":
    asyncio.run(main())
