import asyncio
from typing import List, Dict, Optional
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
import logging

class OracleAgent(BaseAgent):
    """
    عقل الأوراكل (The Oracle Agent - V1 Brain Injection).
    المسؤول عن رصد هيكلية السوق (Market Structure), الفجوات (FVG), وتمركزات الصناع (Order Blocks).
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        
        # 🧠 ذاكرة العقل العميق (Deep Memory)
        self.candles: List[Dict] = [] 
        self.trend = "NEUTRAL"
        self.recent_swing_high = None
        self.recent_swing_low = None
        
        # 💎 الجواهر المستعادة (Restored Gems)
        self.fvgs: List[Dict] = []           # الفجوات العادلة
        self.order_blocks: List[Dict] = []   # تمركزات الصناع
        self.sweeps: List[Dict] = []         # سحب السيولة
        
        # إعدادات الحساسية
        self.use_confirmation = True
        self.use_order_blocks = True
        self.use_sweeps = True

    async def setup(self):
        self.logger.info("🧠 العقل الاستشاري (Oracle V2) يعمل بمنطق V1 المشحون...")
        self.subscribe("market.ohlcv", self.on_ohlcv)
        self.subscribe("court.request_testimony", self.on_court_request)

    async def on_court_request(self, event: ArenaEvent):
        """الرد على المحكمة بشهادة هيكلية عميقة."""
        payload = event.payload
        case_id = payload.get("case_id")
        
        # تحليل الوضع الحالي
        analysis = self.get_analysis()
        
        action = "WAIT"
        conf = 0.5
        reason = f"Trend is {self.trend}"
        
        # إذا كان هناك اختراق حديث (CRT)
        crt_signal = self.detect_crt()
        if crt_signal:
            action = crt_signal["side"]
            conf = crt_signal.get("confidence", 0.8)
            reason = crt_signal["narrative"]
            
        elif self.trend == "BULLISH":
            # هل نرتد من Order Block؟
            if self.check_mitigation_zone("BUY"):
                action = "BUY"
                conf = 0.85
                reason = "Bullish Trend + Order Block Mitigation"
            else:
                action = "BUY"
                conf = 0.65

        elif self.trend == "BEARISH":
            if self.check_mitigation_zone("SELL"):
                action = "SELL"
                conf = 0.85
                reason = "Bearish Trend + Order Block Mitigation"
            else:
                action = "SELL"
                conf = 0.65

        await self.emit("court.testimony", {
            "case_id": case_id,
            "action": action,
            "confidence": conf,
            "reason": reason,
            "analysis": analysis # إرسال التحليل الكامل
        })

    async def on_ohlcv(self, event: ArenaEvent):
        """تحليل الشمعة الجديدة."""

        data = event.payload
        # التأكد من تنسيق البيانات
        # data يجب أن يكون Dict {open, high, low, close...}
        self.candles.append(data)
        
        # الحفاظ على حجم الذاكرة (آخر 200 شمعة تكفي للتحليل العميق)
        if len(self.candles) > 200:
            self.candles.pop(0)

        if len(self.candles) < 5:
            return

        # 1. تحليل الهيكلية الأساسي (Basic Structure)
        self._analyze_swings()
        
        # 2. رصد الأنماط المتقدمة (Advanced Gems)
        current_idx = len(self.candles) - 1
        
        if self.use_order_blocks:
            self._detect_order_blocks(current_idx)
            
        if self.use_sweeps:
            sweep = self._detect_liquidity_sweeps(current_idx)
            if sweep:
                self.logger.info(f"🧛‍♂️ {sweep['narrative']}")
                await self.emit("oracle.sweep_detected", sweep)

        # 3. رصد نمط ضربة الملك (CRT)
        crt_signal = self.detect_crt()
        if crt_signal:
            self.logger.info(f"👑 {crt_signal['narrative']}")
            await self.emit("oracle.crt_detected", crt_signal)

        # 4. تحديث الاتجاه (MSS)
        mss_status = self.check_mss()
        if mss_status != self.trend:
            self.trend = mss_status
            self.logger.info(f"🌊 تحول الاتجاه إلى {self.trend}")
            await self.emit("oracle.structure_shift", {
                "new_trend": self.trend,
                "reason": "Market Structure Shift (MSS)"
            })
            
    # --- V1 BRAIN LOGIC (PORTED) ---

    def _analyze_swings(self):
        """تحديث القمم والقيعان (Swing Points)."""
        if len(self.candles) < 5: return
        i = len(self.candles) - 1
        
        # i-2 is potential pivot. Pattern: High[i-3] < High[i-2] > High[i-1]
        c = self.candles
        h = [x['high'] for x in c]
        l = [x['low'] for x in c]
        
        # print(f"DEBUG: Checking Swing at {i}. H: {h[i-3]} < {h[i-2]} > {h[i-1]}?")

        if h[i-3] < h[i-2] > h[i-1]:
            self.recent_swing_high = h[i-2]

            
        if l[i-3] > l[i-2] < l[i-1]:
            self.recent_swing_low = l[i-2]


    def _detect_order_blocks(self, i: int):
        """🧱 رصد تمركزات صناع السوق (Bullish/Bearish Order Blocks)."""
        if i < 5: return
        
        curr = self.candles[i]
        prev = self.candles[i-1]
        
        # Bullish OB: شمعة حمراء قبل انطلاق أخضر قوي يكسر قمة
        is_impulse = (curr['close'] > curr['open']) and \
                     (abs(curr['close'] - curr['open']) > abs(prev['close'] - prev['open']) * 1.5)
        
        if is_impulse:

            is_block = prev['close'] < prev['open'] # الشمعة الحمراء
            if is_block:
                # التحقق من كسر قمة قريبة
                local_high = max([x['high'] for x in self.candles[i-5:i]])

                if curr['close'] > local_high:
                    ob = {
                        "type": "ORDER_BLOCK_BULLISH",
                        "top": prev['high'],
                        "bottom": prev['low'],
                        "index": i-1,
                        "mitigated": False,
                        "timestamp": prev.get('timestamp')
                    }
                    self.order_blocks.append(ob)


    def _detect_liquidity_sweeps(self, i: int) -> Optional[Dict]:
        """🧛‍♂️ رصد سحب السيولة (Judas Swing)."""
        if not self.recent_swing_low or not self.recent_swing_high: return None
        
        curr = self.candles[i]
        
        # Bullish Sweep: نزول تحت القاع ثم إغلاق فوقه
        if curr['low'] < self.recent_swing_low and curr['close'] > self.recent_swing_low:
             return {
                "type": "LIQUIDITY_SWEEP_BULLISH",
                "level": self.recent_swing_low,
                "price": curr['close'],
                "narrative": f"💎 سحب سيولة شرائي عند {self.recent_swing_low}"
             }
        
        # Bearish Sweep: صعود فوق القمة ثم إغلاق تحتها
        if curr['high'] > self.recent_swing_high and curr['close'] < self.recent_swing_high:
            return {
                "type": "LIQUIDITY_SWEEP_BEARISH",
                "level": self.recent_swing_high,
                "price": curr['close'],
                "narrative": f"🩸 سحب سيولة بيعي عند {self.recent_swing_high}"
            }
        return None

    def detect_crt(self) -> Optional[Dict]:
        """👑 رصد نمط ضربة الملك (Candle Range Theory)."""
        if len(self.candles) < 3: return None
        
        # A, B, C Pattern
        a = self.candles[-3] # Mother
        b = self.candles[-2] # Inside
        c = self.candles[-1] # Breakout
        
        # 1. Mother (Big & Directional)
        is_bearish_mother = a['close'] < a['open']
        
        # 2. Inside (contained in A)
        is_inside = b['high'] < a['high'] and b['low'] > a['low']
        
        # 3. Breakout (Close above A high)
        if is_bearish_mother and is_inside:
            if c['close'] > a['high']:
                target = a['high'] + (a['high'] - a['low'])
                return {
                    "type": "CRT_BULLISH",
                    "side": "BUY",
                    "confidence": 0.92,
                    "price": c['close'],
                    "target": target,
                    "narrative": "👑 ضربة الملك (CRT) - اختراق صاعد مؤكد"
                }
        return None

    def check_mss(self) -> str:
        """رصد تحول المسار (Market Structure Shift)."""
        if not self.recent_swing_high or not self.recent_swing_low: return self.trend
        
        last_c = self.candles[-1]
        
        if last_c['close'] > self.recent_swing_high:
            return "BULLISH"
        elif last_c['close'] < self.recent_swing_low:
            return "BEARISH"
            
        return self.trend

    def check_mitigation_zone(self, side: str) -> bool:
        """هل السعر الحالي داخل منطقة Order Block؟"""
        if not self.candles: return False
        curr = self.candles[-1]
        price = curr['close'] # أو Low/High حسب الدقة المطلوبة
        
        for ob in reversed(self.order_blocks):
            if ob['mitigated']: continue
            
            if side == "BUY" and ob['type'] == "ORDER_BLOCK_BULLISH":
                # السعر عاد للمنطقة (بين القمة والقاع للبلوك)
                if ob['bottom'] <= curr['low'] <= ob['top']:
                    ob['mitigated'] = True # نعتبرها استهلكت
                    return True
                    
            elif side == "SELL" and ob['type'] == "ORDER_BLOCK_BEARISH":
                if ob['bottom'] <= curr['high'] <= ob['top']:
                    ob['mitigated'] = True
                    return True
                    
        return False

    def get_analysis(self) -> Dict:
        """تقرير كامل عن حالة السوق."""
        return {
            "trend": self.trend,
            "swing_high": self.recent_swing_high,
            "swing_low": self.recent_swing_low,
            "active_blocks": len([b for b in self.order_blocks if not b['mitigated']]),
            "last_candle": self.candles[-1] if self.candles else None
        }
