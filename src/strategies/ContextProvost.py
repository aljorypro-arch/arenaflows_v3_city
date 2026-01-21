import asyncio
from src.core.agent import BaseAgent

class Strategy_ContextProvost(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['15m']
        self.logger.info(f'[ContextProvost] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["trend_1h"] = await self.ta.trend(self.get_df(), timeframe="1h")
        self.vars["volatility"] = await self.ta.vix_equivalent(self.get_df(), )
        self.vars["liquidity"] = await self.market.liquidity_depth()
        self.vars["briefing"] = await self.ai.synthesize({
            "trend": self.vars["trend_1h"],
            "volatility": self.vars["volatility"],
            "liquidity": self.vars["liquidity"],
            "news": await self.economic.current_state()
        })
        await self.emit_testimony({
            "action": "NEUTRAL",
            "market_state": self.vars["briefing"],
            "is_safe": (self.vars["volatility"] < 0.7),
            "reason": "Comprehensive Context Synthesis"
        })

    async def emit_intent(self, details):
        if 'timestamp' not in details:
            details['timestamp'] = self.ohlcv_data.get('timestamp', ['NOW'])[0]
        await self.emit('court.intent', details)

    async def emit_veto(self, details):
        details['source'] = self.name
        await self.emit('court.veto', details)

    async def emit_testimony(self, details):
        # يمكن استدعاؤها رداً على طلب أو استباقياً
        details['judge_name'] = self.name
        await self.emit('court.testimony', details)