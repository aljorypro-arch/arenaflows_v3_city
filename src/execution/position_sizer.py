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
                           usdt_balance: float,
                           current_position: float = 0.0) -> float:
        """
        حساب الكمية (Quantity) بناءً على المدخلات السيادية وفارق المركز الحالي.
        
        Args:
            symbol: رمز التداول (مثلاً BTCUSDT)
            size_percentage: النسبة التي قررها المجلس (0-100)
            current_price: السعر الحالي للسوق
            usdt_balance: الرصيد المتوفر
            current_position: حجم المركز الحالي المفتوح (بالعملة الأساسية)
            
        Returns:
            quantity: الكمية المطلوبة للوصول للحجم المستهدف (Delta)
        """
        if current_price <= 0 or (usdt_balance <= 0 and current_position == 0):
            self.logger.warning(f"⚠️ مدخلات غير صالحة للحساب: Price={current_price}, Balance={usdt_balance}")
            return 0.0

        # 1. حساب القيمة الإجمالية للمحفظة (Equity)
        current_value_usdt = abs(current_position * current_price)
        total_equity = usdt_balance + current_value_usdt
        
        # 2. تحويل نسبة المجلس إلى حجم مستهدف بالدولار (Target Notional)
        target_size_usdt = total_equity * (size_percentage / 100.0) * self.leverage
        
        # 3. حساب الفجوة (Delta) بين الحجم المستهدف والحجم الحالي
        # ملاحظة: نفترض أن الاتجاه (Side) يتم التعامل معه في البوابة، السايزر يحسب "الكمية المطلوبة للوصول للمستهدف"
        delta_usdt = target_size_usdt - current_value_usdt
        
        if delta_usdt <= 0:
            # نحن بالفعل نملك الحجم المطلوب أو أكثر
            return 0.0
            
        # 4. حساب الكمية النهائية
        quantity = delta_usdt / current_price
        
        # 5. تقريب الكمية (Rounding)
        quantity = round(quantity, 5)
        
        self.logger.info(f"📐 حساب الحجم لبوابة السيادة: [{symbol}]")
        self.logger.info(f"   - رصيد: {usdt_balance} USDT")
        self.logger.info(f"   - الحجم الحالي: {current_position} {symbol.replace('USDT', '')}")
        self.logger.info(f"   - قوة قرار المجلس: {size_percentage}%")
        self.logger.info(f"   - الرافعة: {self.leverage}x")
        self.logger.info(f"   - الحجم المستهدف: {target_size_usdt} USDT")
        self.logger.info(f"   ✅ الكمية الناتجة (Delta): {quantity} {symbol.replace('USDT', '')}")
        
        return quantity
