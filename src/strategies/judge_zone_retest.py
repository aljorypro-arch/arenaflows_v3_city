from datetime import datetime
from .fact_protocol import BaseJudge, Fact
import pandas as pd

class JudgeZoneRetest(BaseJudge):
    """
    مراقب المناطق (Zone Watcher):
    1. يرصد تغير لون الهستوجرام (MACD Histogram Flip).
    2. يرسم صندوق (Zone) [High, Low] حول "شمعة التغير".
    3. يصمت تمامًا (سكون).
    4. يصرخ (Trigger) فقط عندما يعود السعر لاختبار هذا الصندوق.
    """
    
    def __init__(self):
        super().__init__(name="JudgeZoneRetest")
        # قائمة المناطق النشطة: {'top': float, 'bottom': float, 'type': 'Bull/Bear', 'created_at': int}
        self.active_zones = []
        self.last_hist = 0.0

    def evaluate(self, data: pd.DataFrame, facts: list = []) -> list:
        # Note: BaseJudge default returns Optional[Fact], but we are a generator returning list sometimes.
        # But ContextAssembler handles list vs single item if we tweak it.
        # Wait, BaseJudge says evaluate -> Optional[Fact].
        # But ContextAssembler.process_candle loops: fact = j.evaluate(...)
        # If I return a LIST, ContextAssembler might strict fail or append list.
        # Let's check ContextAssembler implementation briefly mentally:
        # "new_fact = judge.evaluate(df, facts_so_far)"
        # "if new_fact: facts_so_far.append(new_fact)"
        # So I must return SINGLE Fact or NONE.
        # But ZoneRetest might find multiple? Unlikely in one candle.
        # I'll return the FIRST fact found.
        
        df = data
        if df.empty or len(df) < 2: return None

        current_candle = df.iloc[-1]
        
        # 1. نحتاج حساب MACD لمعرفة الهستوجرام
        # للأسف البيانات تأتي أحياناً بدون أعمدة MACD جاهزة، لذا نعتمد على SwingMACD إذا وفرها
        # أو نحسبها هنا سريعًا. للأمان، سنحتاج swing_macd_df من السياق إذا وجد، أو نحسبه.
        # للتسهيل، سنفترض وجود عمود 'hist' إذا تم حسابه، أو نحسبه باستخدام pandas_ta
        
        # سنستخدم طريقة أبسط: هل يوجد 'MACDh_12_26_9' أو ما شابه؟
        # بما أننا لا نضمن الأعمدة، سنحسب القيمة الحالية فقط
        import pandas_ta as ta
        # (نحسب لآخر صفين فقط لتوفير الموارد؟ لا، الـ EMA يحتاج تاريخ)
        # سنفترض أن الـ DF كاملة بما يكفي.
        
        # Check if MACD columns exist to avoid recalculation
        hist_col = None
        for col in df.columns:
            if col.startswith("MACDh_"): hist_col = col; break
        
        if not hist_col:
            # Calculate fast
            macd = df.ta.macd(fast=12, slow=26, signal=9)
            if macd is None or macd.empty: return None
            hist_col = [c for c in macd.columns if c.startswith("MACDh")][0]
            # Merge logic implies we work on full DF usually, but here 'context' df is full.
            # Let's extract values
            prev_hist = macd[hist_col].iloc[-2]
            curr_hist = macd[hist_col].iloc[-1]
        else:
            prev_hist = df[hist_col].iloc[-2]
            curr_hist = df[hist_col].iloc[-1]

        facts = []
        timestamp = int(current_candle['timestamp']) if 'timestamp' in current_candle else 0

        # --- A. كشف تكوين المناطق (Zone Creation) ---
        
        # 1. Flip-based Zones (Momentum Zones)
        if prev_hist < 0 and curr_hist > 0:
            new_zone = {
                'top': current_candle['high'], 'bottom': current_candle['low'],
                'type': 'BULLISH_FLIP', 'created_at': timestamp, 'retested': False
            }
            self.active_zones.append(new_zone)
        elif prev_hist > 0 and curr_hist < 0:
            new_zone = {
                'top': current_candle['high'], 'bottom': current_candle['low'],
                'type': 'BEARISH_FLIP', 'created_at': timestamp, 'retested': False
            }
            self.active_zones.append(new_zone)

        # 2. Swing-based Zones (Structural Zones) - NEW logic to catch Double Bottoms/Tops
        # We look for new SWING facts generated in this very candle
        for f in facts:
             if f.type == "SWING" and f.timestamp == timestamp:
                  s_type = f.payload.get("swing_type")
                  s_price = f.payload.get("price")
                  # Create a small buffer around the swing price (0.1% or similar? Or just High/Low of swing candle?)
                  # We use the current high/low as the zone boundaries for that swing point
                  new_zone = {
                      'top': current_candle['high'],
                      'bottom': current_candle['low'],
                      'type': 'BULLISH_SWING' if s_type == 'LOW' else 'BEARISH_SWING',
                      'created_at': timestamp,
                      'retested': False
                  }
                  self.active_zones.append(new_zone)

        # تنظيف المناطق القديمة (اختياري: نعطيهم مهلة 50 شمعة مثلاً؟)
        # حاليًا لنعقدها، سنتركها مفتوحة. 

        # --- B. كشف إعادة الاختبار (Retest Check) ---
        current_low = current_candle['low']
        current_high = current_candle['high']
        
        # نريد "لمس" المنطقة.
        # Bullish Zone: السعر يهبط ليلمس الـ Top الخاص بها
        # Bearish Zone: السعر يصعد ليلمس الـ Bottom الخاص بها
        
        for zone in self.active_zones:
            # نتجاهل المنطقة التي أنشئت في نفس الشمعة الحالية
            if zone['created_at'] == timestamp: continue
            
            # Logic for Retest
            is_retest = False
            
            # 1. Bullish Zone Retest (Price drops into zone)
            if zone['type'] in ['BULLISH_FLIP', 'BULLISH_SWING']:
                # Re-entry: if low <= top and high >= bottom 
                if current_low <= zone['top'] and current_high >= zone['bottom']:
                    is_retest = True
            
            # 2. Bearish Zone Retest (Price rises into zone)
            elif zone['type'] in ['BEARISH_FLIP', 'BEARISH_SWING']:
                if current_high >= zone['bottom'] and current_low <= zone['top']:
                    is_retest = True
            
            if is_retest:
                 # DEBOUNCE LOGIC:
                 # If we already flagged this zone as retested, and we are still in it, do NOT report again.
                 if zone.get('retested', False):
                     continue
                     
                 # Mark as retested so we don't spam the King while price sits in the zone
                 zone['retested'] = True
                 
                 payload = {
                     "type": "ZONE_RETEST",
                     "zone_type": zone['type'],
                     "zone_top": zone['top'],
                     "zone_bottom": zone['bottom'],
                     "current_price": current_candle['close']
                 }
                 # Found a retest, return immediately
                 return Fact("ZONE_RETEST", payload, 1.0, timestamp)
                 
        return None
