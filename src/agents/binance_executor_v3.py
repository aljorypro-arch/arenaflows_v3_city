
import asyncio
import logging
import json
from typing import Dict, Any
import ccxt.async_support as ccxt

logger = logging.getLogger("ArenaFlows.Execution.BinanceV3")

class BinanceExecutorV3:
    """
    ⚔️ سيف العدالة (The Sword of Justice).
    المنفذ الحقيقي لأحكام المجلس السيادي.
    """
    def __init__(self, api_key: str = None, api_secret: str = None, dry_run: bool = True, testnet: bool = True):
        self.dry_run = dry_run
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        self.logger = logger
        self.exchange = None
        
        if dry_run:
            self.logger.warning("🛡️ المنفذ يعمل في وضع المحاكاة (DRY RUN). لن يتم إرسال أوامر حقيقية.")
        else:
            self.logger.warning(f"⚠️ Executor Running in LIVE Mode. {'DEMO MODE' if testnet else 'REAL MONEY'}")
            # تهيئة محرك التداول
            self.exchange = ccxt.binanceusdm({
                'apiKey': api_key,
                'secret': api_secret,
                'enableRateLimit': True,
            })
            if testnet:
                self.exchange.enable_demo_trading(True)

    async def execute_mandate(self, mandate: Dict[str, Any]):
        """
        تلقي التفويض من المجلس وتنفيذه فوراً.
        """
        symbol = mandate.get('symbol', 'BTCUSDT')
        direction = mandate.get('action')
        size_percentage = mandate.get('size', 0.0)
        score = mandate.get('score', 0)
        
        # استلام الكمية المحسوبة من البوابة
        quantity = mandate.get('calculated_quantity', 0.0)
        
        self.logger.info(f"📜 تفويض تنفيذ: {direction} {symbol} | الحجم: {quantity} | النسبة: {size_percentage}% | القوة: {score:.1f}")
        
        if direction == "WAIT" or quantity <= 0:
            return

        if self.dry_run:
            self.logger.info(f"🧪 [DRY RUN] تنفيذ صوري لـ {direction} {symbol} بقدر {quantity}")
            return

        # التنفيذ الحقيقي (LIVE EXECUTION)
        try:
            side = "buy" if direction == "BUY" else "sell"
            
            self.logger.info(f"🚀 [LIVE] جاري إرسال طلب {direction} {quantity} {symbol} إلى بينانس...")
            
            # تنفيذ أمر Market حقيقي
            order = await self.exchange.create_market_order(
                symbol=symbol,
                side=side,
                amount=quantity
            )
            
            self.logger.info(f"✅ تم التنفيذ بنجاح! معرف الأمر: {order.get('id')}")
            
        except Exception as e:
            self.logger.error(f"❌ فشل تنفيذ الأمر في بينانس: {e}")

    async def get_position(self, symbol: str) -> Dict[str, Any]:
        """
        التحقق من وجود مركز مفتوح للرمز المحدد.
        """
        if self.dry_run or not self.exchange:
            return None
            
        try:
            positions = await self.exchange.fetch_positions([symbol])
            for pos in positions:
                if pos['symbol'] == symbol and float(pos['contracts']) != 0:
                    return {
                        'symbol': symbol,
                        'side': 'long' if pos['side'] == 'long' else 'short',
                        'size': float(pos['contracts']),
                        'entry_price': float(pos['entryPrice']),
                        'unrealized_pnl': float(pos['unrealizedPnl']),
                        'percentage': float(pos['percentage']) if 'percentage' in pos else 0.0
                    }
        except Exception as e:
            self.logger.error(f"⚠️ فشل جلب المركز من بينانس: {e}")
            
        return None

    async def close(self):
        if self.exchange:
            await self.exchange.close()
