"""
📐 منسق الحجم الموحد (Unified Position Sizer)
المسؤول عن تحويل نسب المجلس إلى كميات تداول محسوبة بالرافعة المالية.
"""
import logging

logger = logging.getLogger("ArenaFlows.Execution.PositionSizer")

class PositionSizer:
    """
    محرك رياضي لحساب أحجام الصفقات (Position Sizing).
    يأخذ في الاعتبار: الرصيد، الرافعة، النسبة المئوية، والسعر.
    """
    
    def __init__(self, leverage: float = 5.0):
        self.leverage = leverage
        self.logger = logger

    def calculate_quantity(self, 
                           symbol: str, 
                           size_percentage: float, 
                           current_price: float, 
                           usdt_balance: float) -> float:
        """
        حساب الكمية (Quantity) بناءً على المدخلات السيادية.
        
        Args:
            symbol: رمز التداول (مثلاً BTCUSDT)
            size_percentage: النسبة التي قررها المجلس (0-100)
            current_price: السعر الحالي للسوق
            usdt_balance: الرصيد المتوفر (من المحاكي أو بينانس)
            
        Returns:
            quantity: الكمية بالعملة الأساسية (مثلاً 0.05 BTC)
        """
        if current_price <= 0 or usdt_balance <= 0 or size_percentage <= 0:
            self.logger.warning(f"⚠️ مدخلات غير صالحة للحساب: Price={current_price}, Balance={usdt_balance}, Size={size_percentage}%")
            return 0.0

        # 1. تحويل نسبة المجلس إلى مبلغ مخاطر (Risk Amount)
        # إذا قال المجلس 80%، فنحن نخاطر بـ 80% من الرصيد المتوفر
        risk_amount = usdt_balance * (size_percentage / 100.0)
        
        # 2. تطبيق الرافعة المالية (Leverage)
        buying_power_used = risk_amount * self.leverage
        
        # 3. حساب الكمية النهائية
        quantity = buying_power_used / current_price
        
        # 4. تقريب الكمية (Rounding)
        # ملاحظة: قد نحتاج لتقريب بناءً على قواعد المنصة (Lot Size)
        # حالياً سنكتفي بتقريب لـ 5 أرقام عشرية
        quantity = round(quantity, 5)
        
        self.logger.info(f"📐 حساب الحجم لبوابة السيادة: [{symbol}]")
        self.logger.info(f"   - رصيد: {usdt_balance} USDT")
        self.logger.info(f"   - قوة قرار المجلس: {size_percentage}%")
        self.logger.info(f"   - الرافعة: {self.leverage}x")
        self.logger.info(f"   - القوة الشرائية المستخدمة: {buying_power_used} USDT")
        self.logger.info(f"   - السعر: {current_price}")
        self.logger.info(f"   ✅ الكمية الناتجة: {quantity} {symbol.replace('USDT', '')}")
        
        return quantity
