import asyncio
import logging
import json
import httpx
import pandas as pd
import pandas_ta as ta
import re
from typing import Any, Optional, Dict
from types import SimpleNamespace
from types import SimpleNamespace
from src.court.stare_decisis import StareDecisis
from src.plugins.wave_agent.wave_engine import WaveCounterAdapter
from src.libraries.indicators.swingmacd.swingmacd_sovereign import SwingMACD_Sovereign

logger = logging.getLogger("ArenaFlows.Core.AI")

class AIBridge:
    """
    بوابة الذكاء السيادي (AI Bridge) - النسخة المربوطة بـ Ollama.
    المسؤول عن توصيل الوكلاء بمحرك Ollama وتزويده بسياق السوق.
    """
    def __init__(self, provider: str = "OLLAMA", base_url: str = "http://localhost:11434"):
        self.provider = provider
        self.base_url = base_url
        self.logger = logger
        self.model = "arenaflows-trader" # العقل المعتمد لبناء الاستنتاجات

    async def ask(self, prompt: str, market_context: Optional[Dict[str, Any]] = None) -> Any:
        """
        🗣️ استشارة العقل السيادي (Ollama)
        توليد قرار تداول مدعوم بالحجة والدليل الفني.
        يعيد كائناً يدعم الوصول عبر النقطة (Dot Notation).
        """
        self.logger.info(f"🧠 استشارة العقل السيادي ({self.model}) عبر {self.provider}...")
        
        # بروتوكول الحوار الصارم (Strict Dialogue Protocol)
        system_prompt = (
            "You are the Sovereign Court Advisor in ArenaFlows. "
            "Your task is to analyze technical market data and provide a trade verdict. "
            "You MUST respond ONLY in JSON format with exactly three fields: "
            "1. 'verdict': (BUY, SELL, WAIT, or EXIT) "
            "2. 'reasoning': A brief logical argument for your decision. "
            "3. 'evidence': Specific technical data points supporting your claim. "
            "Be objective, precise, and favor capital preservation over risky profits."
        )
        
        try:
            # دمج السياق الفني إذا وجد
            full_context = ""
            if market_context:
                try:
                    if isinstance(market_context, dict):
                        ctx_json = json.dumps(market_context, indent=2, ensure_ascii=False)
                        full_context = f"Market Context: {ctx_json}\n"
                    else:
                        full_context = f"Market Context: {str(market_context)}\n"
                except:
                    full_context = f"Market Context: [Complex Data Object]\n"
            
            # 📜 فحص السابقة القضائية (Stare Decisis Check)
            # التأكد من صحة المدخلات لتجنب أخطاء الدمج داخل StareDecisis
            safe_prompt_in = str(prompt)
            precedent = StareDecisis.consult(safe_prompt_in, market_context)
            if precedent:
                self.logger.info(f"⚖️ تم تطبيق السابقة القضائية (تجنب استدعاء الذكاء الاصطناعي).")
                p_reason = str(precedent.get("reasoning", "Historical Decision"))
                p_evidence = str(precedent.get("evidence", "Matching Historical Case"))
                return SimpleNamespace(
                    verdict=precedent.get("verdict", "WAIT"),
                    reasoning=f"[PRECEDENT] {p_reason}",
                    evidence=f"[PRECEDENT] {p_evidence}"
                )

            # بناء البرومبت النهائي باستخدام f-strings (حصن سيادي ضد الخطأ)
            final_prompt = f"{str(system_prompt or '')}\n\n{str(full_context or '')}\nQuery: {str(prompt or '')}"

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": final_prompt,
                        "stream": False,
                        "format": "json"
                    }
                )
                
                if response.status_code == 200:
                    raw_data = response.json()
                    response_text = raw_data.get("response", "{}")
                    
                    try:
                        result_dict = json.loads(response_text)
                    except json.JSONDecodeError:
                        match = re.search(r'\{.*\}', response_text, re.DOTALL)
                        if match:
                            result_dict = json.loads(match.group())
                        else:
                            raise Exception("Failed to parse AI response as JSON")
                    
                    # تحويل الرد إلى كائن SimpleNamespace للوصول عبر النقطة في الاستراتيجيات
                    result_obj = SimpleNamespace(
                        verdict=result_dict.get("verdict", "WAIT"),
                        reasoning=result_dict.get("reasoning", "No logical chain provided"),
                        evidence=result_dict.get("evidence", "No objective evidence cited")
                    )

                    self.logger.info(f"✅ تم الرد من العقل السيادي: {result_obj.verdict}")
                    
                    # 📜 تسجيل الحكم كسابقة (ليتم استخدامه مستقبلاً)
                    StareDecisis.record_verdict(prompt, market_context, result_obj)
                    
                    return result_obj
                else:
                    raise Exception(f"Ollama Error: Status {response.status_code}")

        except httpx.ConnectError as e:
            self.logger.error(f"❌ فشل الاتصال بالعقل السيادي: لا يمكن الوصول إلى {self.base_url} - تأكد أن Ollama يعمل")
            return SimpleNamespace(
                verdict="WAIT",
                reasoning="Connection failed: Ollama unreachable",
                evidence="Network/Connection Error"
            )
        except httpx.TimeoutException as e:
            self.logger.error(f"❌ فشل الاتصال بالعقل السيادي: انتهت مهلة الاتصال (timeout)")
            return SimpleNamespace(
                verdict="WAIT",
                reasoning="Connection timeout: AI took too long",
                evidence="Timeout Error"
            )
        except Exception as e:
            self.logger.error(f"❌ فشل الاتصال بالعقل السيادي: {str(type(e).__name__)}: {str(e)}")
            return SimpleNamespace(
                verdict="WAIT",
                reasoning=f"Sovereign Bridge Failure: {str(e)}",
                evidence="Internal connection timeout or model unavailability."
            )

class TAInterface:
    """
    واجهة المؤشرات التقنية (self.ta) المعتمدة على pandas_ta.
    توفر العمليات الحسابية الحقيقية للاستراتيجيات السيادية.
    """
    def _get_scalar(self, res: Any, default: float = 0.0) -> float:
        """استخراج القيمة الرقمية الأخيرة بشكل آمن من Series أو DataFrame"""
        if res is None: return default
        try:
            if hasattr(res, 'empty') and res.empty: return default
            
            # إذا كان الناتج Series، نأخذ آخر قيمة
            if isinstance(res, pd.Series):
                return float(res.iloc[-1])
            
            # إذا كان الناتج DataFrame، نأخذ آخر قيمة من العمود الأول
            if isinstance(res, pd.DataFrame):
                return float(res.iloc[-1, 0])
            
            # إذا كان قيمة مفردة بالفعل
            return float(res)
        except Exception:
            return default

    async def tr(self, df: pd.DataFrame, source: Any = None) -> float:
        """True Range (TR)"""
        if df.empty: return 0.0
        res = df.ta.true_range()
        return self._get_scalar(res, 0.0)

    async def wave_analysis(self, df: pd.DataFrame, timeframe: str = "15m") -> dict:
        """
        🌊 التحليل الموجي السيادي (On-Demand).
        يعيد هيكل الموجة (Wave Count) والمرحلة (Phase).
        """
        if df.empty or len(df) < 50:
            return {"wave": "Unknown", "phase": "WAITING", "direction": "NEUTRAL", "confidence": "LOW"}
        
        # استخدام المحول (Adapter) لتحليل البيانات
        adapter = WaveCounterAdapter()
        # ملاحظة: count() متزامن (Synchronous) لذا نستدعيه مباشرة
        # في بيئة إنتاجية عالية الوتيرة قد نحتاج تشغيله في ThreadExecutor
        result = adapter.count(df, timeframe)
        return result

    async def ema(self, df: pd.DataFrame, length: Any = 20, source: Any = None) -> float:
        if df.empty: return 0.0
        # معالجة تبديل الوسائط في الاستدعاءات القديمة
        if not isinstance(length, (int, float)) or length > 1000:
            if isinstance(source, (int, float)):
                length = source
            else:
                length = 20
        
        if len(df) < length: return 0.0
        res = df.ta.ema(length=int(length))
        return self._get_scalar(res, 0.0)

    async def rsi(self, df: pd.DataFrame, length: Any = 14, source: Any = None) -> float:
        if df.empty: return 50.0
        if not isinstance(length, (int, float)) or length > 1000:
            if isinstance(source, (int, float)):
                length = source
            else:
                length = 14
        
        if len(df) < length: return 50.0
        res = df.ta.rsi(length=int(length))
        return self._get_scalar(res, 50.0)

    async def atr(self, df: pd.DataFrame, length: Any = 14, source: Any = None) -> float:
        if df.empty: return 1.0
        if not isinstance(length, (int, float)) or length > 1000:
            if isinstance(source, (int, float)):
                length = source
            else:
                length = 14

        if len(df) < length: return 1.0
        res = df.ta.atr(length=int(length))
        return self._get_scalar(res, 1.0)

    async def sma(self, df: pd.DataFrame, length: Any = 20, source: Any = None) -> float:
        if df.empty: return 0.0
        if not isinstance(length, (int, float)) or length > 1000:
            if isinstance(source, (int, float)):
                length = source
            else:
                length = 20

        if len(df) < length: return 0.0
        res = df.ta.sma(length=int(length))
        return self._get_scalar(res, 0.0)

    async def macd(self, df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9, source: Any = None) -> dict:
        if df.empty or len(df) < slow: return {"macd": 0, "signal": 0, "hist": 0}
        res = df.ta.macd(fast=int(fast), slow=int(slow), signal=int(signal))
        if res.empty: return {"macd": 0, "signal": 0, "hist": 0}
        return {
            "macd": float(res.iloc[-1, 0]),
            "signal": float(res.iloc[-1, 2]),
            "hist": float(res.iloc[-1, 1])
        }

    async def swing_macd(self, df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> str:
        if df.empty or len(df) < slow: return "NEUTRAL"
        macd_df = df.ta.macd(fast=int(fast), slow=int(slow), signal=int(signal))
        if macd_df is None or macd_df.empty: return "NEUTRAL"
        hist_col = [c for c in macd_df.columns if c.startswith("MACDh")][0]
        current_hist = macd_df[hist_col].iloc[-1]
        return "GREEN_ZONE" if current_hist >= 0 else "RED_ZONE"

    async def vol_sma(self, df: pd.DataFrame, current_vol: Any = None, length: int = 20) -> float:
        """
        Modified to handle legacy calls that passed current volume as 2nd arg.
        """
        # If length was passed as 2nd arg by mistake (legacy)
        if isinstance(current_vol, int) and length == 20:
            length = current_vol
            
        if df.empty or 'volume' not in df.columns: return 0.0
        if len(df) < length: return 0.0
        res = df.ta.sma(close=df['volume'], length=int(length))
        return self._get_scalar(res, 0.0)

    async def trend(self, df: pd.DataFrame, timeframe: str = "1h") -> str:
        """
        Simple trend detector based on EMA 200.
        """
        if df.empty or len(df) < 200: return "FLAT"
        ema = df.ta.ema(length=200)
        if ema is None or ema.empty: return "FLAT"
        
        current_price = df['close'].iloc[-1]
        current_ema = ema.iloc[-1]
        
        if current_price > current_ema * 1.001: return "BULLISH"
        if current_price < current_ema * 0.999: return "BEARISH"
        return "FLAT"

    async def crossover(self, df: pd.DataFrame, fast: int = 9, slow: int = 21, source: Any = None) -> bool:
        """
        يكتشف التقاطع الإيجابي (Golden Cross)
        Fast crossed ABOVE Slow
        """
        if df.empty or len(df) < slow + 2: return False
        
        # حساب المتوسطات
        ema_f = df.ta.ema(length=int(fast))
        ema_s = df.ta.ema(length=int(slow))
        
        if ema_f is None or ema_s is None: return False
        
        # القيم الحالية والسابقة
        curr_f, prev_f = ema_f.iloc[-1], ema_f.iloc[-2]
        curr_s, prev_s = ema_s.iloc[-1], ema_s.iloc[-2]
        
        # شرط التقاطع للأعلى
        return (prev_f <= prev_s) and (curr_f > curr_s)

    async def crossunder(self, df: pd.DataFrame, fast: int = 9, slow: int = 21, source: Any = None) -> bool:
        """
        يكتشف التقاطع السلبي (Death Cross)
        Fast crossed BELOW Slow
        """
        if df.empty or len(df) < slow + 2: return False
        
        ema_f = df.ta.ema(length=int(fast))
        ema_s = df.ta.ema(length=int(slow))
        
        if ema_f is None or ema_s is None: return False
        
        curr_f, prev_f = ema_f.iloc[-1], ema_f.iloc[-2]
        curr_s, prev_s = ema_s.iloc[-1], ema_s.iloc[-2]
        
        # شرط التقاطع للأسفل
        return (prev_f >= prev_s) and (curr_f < curr_s)

    async def vix_equivalent(self, df: pd.DataFrame) -> float:
        """
        Simple volatility score (ATR based).
        """
        if df.empty or len(df) < 14: return 20.0
        atr = df.ta.atr(length=14)
        if atr is None or atr.empty: return 20.0
        # Normalize ATR by price
        score = (atr.iloc[-1] / df['close'].iloc[-1]) * 1000
        return float(score)

    async def ha_close(self, df: pd.DataFrame, source: Any = None) -> float:
        """Sovereign Heiken Ashi Close"""
        if df.empty: return 0.0
        if 'HA_close' not in df.columns:
            df.ta.ha(append=True)
        return self._get_scalar(df.get('HA_close'), 0.0)


    async def ha_open(self, df: pd.DataFrame, source: Any = None) -> float:
        """Sovereign Heiken Ashi Open"""
        if df.empty: return 0.0
        if 'HA_open' not in df.columns:
            df.ta.ha(append=True)
        return self._get_scalar(df.get('HA_open'), 0.0)

    async def highest(self, df: pd.DataFrame, source: Any = None, length: Any = 20) -> float:
        """Rolling Highest High"""
        if df.empty: return 0.0
        # Argument swap handling
        real_length = length
        if not isinstance(length, (int, float)) or length > 1000:
            if isinstance(source, (int, float)): real_length = source
            else: real_length = 20
        
        if len(df) < real_length: return 0.0
        # Use pandas rolling
        val = df['high'].rolling(int(real_length)).max().iloc[-1]
        return float(val)

    async def lowest(self, df: pd.DataFrame, source: Any = None, length: Any = 20) -> float:
        """Rolling Lowest Low"""
        if df.empty: return 0.0
        # Argument swap handling
        real_length = length
        if not isinstance(length, (int, float)) or length > 1000:
            if isinstance(source, (int, float)): real_length = source
            else: real_length = 20
        
        if len(df) < real_length: return 0.0
        # Use pandas rolling
        val = df['low'].rolling(int(real_length)).min().iloc[-1]
        return float(val)

    async def stdev(self, df: pd.DataFrame, source: Any = None, length: Any = 20) -> float:
        """Rolling Standard Deviation"""
        if df.empty: return 0.0
        # Argument swap handling
        real_length = length
        if not isinstance(length, (int, float)) or length > 1000:
            if isinstance(source, (int, float)): real_length = source
            else: real_length = 20
        
        if len(df) < real_length: return 0.0
        # Use pandas rolling
        val = df['close'].rolling(int(real_length)).std().iloc[-1]
        return float(val)

    async def sovereign_analysis(self, df: pd.DataFrame) -> dict:
        """
        👑 التحليل السيادي المتطور (The Ultimate Sovereign Analysis).
        يدعم الآن منطق "البذرة": Trap Detection & Micro Attempts.
        """
        if df.empty or len(df) < 50:
            return {
                "trend": "UNKNOWN", "wave": "FLAT", "market_intent": "INITIALIZING",
                "confidence": 0.0, "trap": False, "micro_attempt": False
            }
        
        engine = SwingMACD_Sovereign()
        # نطلب التحليل المتقدم مع الموجات
        results = engine.calculate(df, output_format='dataclass', include_waves=True)
        
        ctx = results.get("market_context")
        waves = results.get("waves", [])
        
        if not ctx:
            return {"trend": "UNKNOWN", "confidence": 0.0, "trap": False, "micro_attempt": False}
            
        # استخراج حالة المصيدة (Trap) من آخر موجتين
        recent_trap = False
        if waves:
            recent_waves = waves[-2:]
            recent_trap = any(w.is_trap_candidate for w in recent_waves)
            
        # محاكاة منطق محاولة المايكرو (Micro Attempt) 
        # تعتمد على وجود نية انتقال (TRANSITION) أو تصحيح (CORRECTION) مع ضعف الزخم
        micro_attempt = (ctx.market_intent in ["TRANSITION", "CORRECTION"]) and (ctx.momentum == "WEAK")

        return {
            "trend": ctx.trend,
            "wave": ctx.wave,
            "momentum": ctx.momentum,
            "market_intent": ctx.market_intent,
            "confidence": ctx.confidence,
            "bars_since_change": ctx.bars_since_change,
            "trap": recent_trap,
            "micro_attempt": micro_attempt,
            "reliability": ctx.reliability
        }
