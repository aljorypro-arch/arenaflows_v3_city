import asyncio
import pandas as pd
from typing import Dict, Any, List
from src.core.bus import MessageBus, ArenaEvent
from src.core.agent import BaseAgent
from src.core.legacy_bridges import WaveInterface
from src.plugins.wave_agent.wave_engine import WaveCounterAdapter

class WaveJudge(BaseAgent):
    """
    قاضي الموجات (Wave Judge).
    الوريث الشرعي لـ WaveCore.
    يحلل هيكلية السوق ويبث "الشهادة الموجية" لجميع الوكلاء عبر المحرك السيادي.
    """
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.current_bias = "NEUTRAL"
        self.confidence = 0.5
        # ربط المحرك السيادي الحقيقي
        self.wave_engine = WaveCounterAdapter()
        self.last_wave_state = {} # لتتبع التغيرات لكل زوج عملات (Dict[Symbol, State])

    async def setup(self):
        self.logger.info("🌊 قاضي الموجات (WaveJudge) متصل بالمحرك السيادي.. يبدأ تحليل الموجات الحقيقي.")
        # الاشتراك في بيانات OHLCV بدلاً من تحديث السعر البسيط لضمان دقة التحليل
        self.subscribe("market.ohlcv", self.on_ohlcv_update)
        # الاحتفاظ بطلب الشهادة للمحكمة
        self.subscribe("court.request_testimony", self.on_court_request)

    async def on_court_request(self, event: ArenaEvent):
        """الرد على طلب المحكمة الرسمي بشهادة موجية سيادية."""
        payload = event.payload
        case_id = payload.get("case_id")
        
        self.logger.info(f"⚖️ تقديم شهادة موجية سيادية للقضية {case_id}")
        
        await self.emit("court.testimony", {
            "case_id": case_id,
            "action": self.current_bias,
            "confidence": self.confidence,
            "reason": f"Sovereign Wave Engine analysis: {self.current_bias} (Conf: {self.confidence:.2f})"
        })

    async def on_ohlcv_update(self, event: ArenaEvent):
        """تحليل الـ OHLCV باستخدام المحرك الموجي الحقيقي (MacdWaveCore)."""
        try:
            await self.on_market_ohlcv_sync(event) # Sync with BaseAgent history
            
            data = event.payload
            df = self.get_df() # Get accumulated history
            symbol = data.get("symbol", "UNKNOWN")
            timeframe = data.get("timeframe", "M15")

            if df is None or len(df) < 50:
                self.logger.debug(f"📊 بيانات غير كافية لـ {symbol}: {len(df) if df is not None else 0} شمعات")
                return # Need history for WaveTrend

            # 🛑 قفل الضوضاء (Noise Lock):
            # لا نحلل إلا عند إغلاق الشمعة لتجنب التذبذب اللحظي
            is_closed = data.get("is_closed", False)
            if not is_closed:
                return

            # تنفيذ التحليل عبر المحرك السيادي
            try:
                analysis = self.wave_engine.count(df, timeframe)
                self.current_bias = analysis.get("direction", "NEUTRAL")
                conf_str = analysis.get("confidence", "LOW")
                
                # تحويل مستويات الثقة النصية إلى قيم رقمية للميزان (Mizan)
                conf_map = {"HIGH": 0.9, "MEDIUM": 0.7, "LOW": 0.3}
                self.confidence = conf_map.get(conf_str, 0.5)

                # التحقق من تغير الحالة (State Change Detection)
                current_state = f"Wave({analysis['wave']}) Phase({analysis['phase']})"
                
                # منع التكرار لكل رمز على حدة
                previous_state = self.last_wave_state.get(symbol)
                
                if previous_state != current_state:
                    # التحقق هل البيانات تاريخية أم حية؟
                    is_history = data.get("is_history", False)
                    if not is_history:
                        self.logger.info(f"🌊 تحليل موجي [{symbol}]: {current_state} -> {self.current_bias}")
                    
                    self.last_wave_state[symbol] = current_state

                # تحديث الذاكرة المشتركة (Blackboard) دائماً ليكون السعر محدثاً
                WaveInterface.update_state(self.current_bias, self.confidence, f"Wave {analysis['wave']}")

                # بث الشهادة الموجية (Testimony) لتعرفها المحكمة والاستراتيجيات
                await self.emit("court.testimony", {
                    "judge": self.name,
                    "bias": self.current_bias,
                    "confidence": self.confidence,
                    "reason": f"Wave {analysis['wave']} ({analysis['phase']}) on {timeframe}",
                    "symbol": symbol
                })
                
            except Exception as e:
                self.logger.error(f"❌ فشل في المحرك الموجي السيادي: {e}", exc_info=True)
                
        except asyncio.CancelledError:
            # التعامل مع إلغاء الـ task بشكل نظيف (عند Ctrl+C)
            self.logger.debug(f"🛑 تم إلغاء مهمة التحليل الموجي لـ {data.get('symbol', 'UNKNOWN')}")
            # لا نرفع الـ exception - نتركها تنتهي بهدوء
            return
        except KeyboardInterrupt:
            # معالجة إيقاف يدوي مباشر - تسجيل فقط بدون رفع
            self.logger.debug("⚠️ تم إيقاف التحليل الموجي يدوياً")
            return  # إنهاء بهدوء بدون رفع exception
        except Exception as e:
            # التقاط أي خطأ آخر غير متوقع
            self.logger.error(f"❌ خطأ غير متوقع في معالج OHLCV: {e}", exc_info=True)

    def get_bias(self) -> str:
        return self.current_bias
