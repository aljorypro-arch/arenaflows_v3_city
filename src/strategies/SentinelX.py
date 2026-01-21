import asyncio
from src.core.agent import BaseAgent

class Strategy_SentinelX(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1m']
        self.logger.info(f'[SentinelX] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["impact_score"] = await self.economic.volatility_score()
        self.vars["is_high_impact"] = await self.economic.is_high_impact_news_coming(minutes=15)
        if self.vars["is_high_impact"]:
            await self.emit_veto({
                "reason": "Sovereign News Curfew: US High Impact News Imminent (" + str(self.vars["impact_score"]) + ")",
                "confidence": 0.99
            })
        elif self.vars["impact_score"] > 0.8:
            await self.emit_testimony({
                "action": "WAIT",
                "confidence": 0.85,
                "reason": "Post-News Turbulence: Market stabilization recommended."
            })
        else:
            await self.emit_testimony({
                "action": "NEUTRAL",
                "confidence": 0.5,
                "reason": "Clear Economic Skies: Technical logic prevails."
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