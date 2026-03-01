"""
🚪 بوابة السيادة (Sovereign Gate)
المتحكم المركزي في توجيه أوامر التنفيذ بناءً على وضع النظام (DEMO/LIVE).
"""
import logging
from typing import Dict, Any, Optional
from src.core.bus import MessageBus
from src.execution.position_sizer import PositionSizer

logger = logging.getLogger("ArenaFlows.SovereignGate")


class SovereignGate:
    """
    بوابة التنفيذ المركزية.
    تربط بين قرارات المجلس وبين أدوات التنفيذ (المحاكي أو بينانس).
    """
    
    def __init__(self, 
                 bus: MessageBus, 
                 executor_live: Any, 
                 executor_sim: Any, 
                 mode: str = "DEMO", 
                 leverage: float = 10.0):
        """
        Args:
            bus: MessageBus للنظام
            executor_live: منفذ بينانس الحقيقي (BinanceExecutorV3)
            executor_sim: محاكي التداول (SovereignExchange)
            mode: وضع النظام (DEMO أو LIVE)
            leverage: الرافعة المالية المطلوبة
        """
        self.bus = bus
        self.executor_live = executor_live
        self.executor_sim = executor_sim
        self.mode = mode.upper()
        self.leverage = leverage
        
        
        # إنشاء منسق الحجم
        self.sizer = PositionSizer(leverage=self.leverage)
        
        logger.info(f"🏛️ تم تدشين بوابة السيادة | النمط: {self.mode} | الرافعة: {self.leverage}x")

    def set_mode(self, mode: str):
        self.mode = mode.upper()
        logger.warning(f"⚠️ تغيير نمط البوابة إلى: {self.mode}")

    async def execute_mandate(self, mandate: Dict[str, Any]):
        """
        استقبال تفويض المجلس وتحويله إلى أمر تداول فعلي.
        
        mandate format: {
            'action': 'BUY'/'SELL',
            'size': 80.0, (percentage)
            'score': 80.0,
            'symbol': 'BTCUSDT' (optional)
        }
        """
        symbol = mandate.get('symbol', 'BTCUSDT')
        action = mandate.get('action')
        size_percentage = mandate.get('size', 0.0)
        
        if action == "WAIT" or size_percentage <= 0:
            logger.info(f"🧘 البوابة في وضع الانتظار بناءً على قرار المجلس.")
            return

        # 1. جلب السعر الحالي للسوق (ضروري للحسابات)
        # ملاحظة: سنحتاج لجلب السعر من الوكيل الحي أو المحاكي
        current_price = 0.0
        if self.mode == "LIVE":
            # في وضع LIVE نجلب من بينانس (أو من ذاكرة الـ executor)
            prices = self.executor_sim.current_prices # المحاكي لديه الأسعار الحية دائماً
            current_price = prices.get(symbol, 0)
        else:
            # في وضع DEMO نجلب من المحاكي
            current_price = self.executor_sim.current_prices.get(symbol, 0)

        # 2. جلب الرصيد المتوفر
        # 2. جلب الرصيد والمركز الحالي
        usdt_balance = 0.0
        current_position = 0.0
        
        # دائماً نستخدم المحاكي في وضع DEMO، وفي LIVE قد نحتاج وسيلة لجلب المراكز الحقيقية
        executor = self.executor_sim # حالياً المحاكي هو المرجع الوحيد للمراكز
        if executor:
            usdt_balance = executor.balances.get("USDT", 0.0)
            current_position = executor.positions.get(symbol, 0.0)
            
        logger.info(f"💰 Balance: {usdt_balance} | Current Position: {current_position}")

        # 3. حساب الكمية (Quantity) عبر المنسق - دعم الفجوة (Delta)
        quantity = self.sizer.calculate_quantity(
            symbol=symbol,
            size_percentage=size_percentage,
            current_price=current_price,
            usdt_balance=usdt_balance,
            current_position=current_position
        )
        logger.info(f"quantity = {quantity}")
        if quantity <= 0:
            logger.error("❌ فشل حساب الكمية: كمية غير صالحة (0).")
            return

        # 4. التوجيه (Routing)
        order_payload = {
            "symbol": symbol,
            "side": action.lower(), # buy/sell
            "type": "MARKET",
            "amount": quantity,
            "stop_loss": mandate.get("stop_loss"),
            "take_profit": mandate.get("take_profit")
        }
        logger.info(f"🎮 [DEMO] توجيه الأمر للمحاكي: {order_payload}")
        logger.info("trade.execute_order sexdsex")
        logger.info(f"self.mode = {self.mode}")
        if self.mode == "DEMO":
            logger.info(f"🎮 [DEMO] توجيه الأمر للمحاكي: {order_payload}")
            logger.info("trade.execute_order publish publish sexsex ")
            await self.bus.publish("trade.execute_order", order_payload, "SovereignGate")
        
        elif self.mode == "LIVE":
            logger.warning(f"🚀 [LIVE] توجيه الأمر لمنفذ بينانس الحقيقي: {action} {quantity} {symbol}")
            # استدعاء المنفذ الحقيقي (V3)
            # سنقوم بتحديث الـ Executor V3 ليدعم استقبال الكمية مباشرة
            mandate['calculated_quantity'] = quantity
            await self.executor_live.execute_mandate(mandate)

        # 5. تسجيل في الكارما (Karma Tracking)
        # سيتم ذلك عبر المجلس أو نظام مراقبة منفصل، لكن البوابة تؤكد صدور الأمر.
        logger.info(f"✅ تم معالجة وتوجيه قرار المجلس بنجاح.")
