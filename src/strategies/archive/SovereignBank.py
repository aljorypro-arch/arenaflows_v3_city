import asyncio
from src.core.agent import BaseAgent

class Strategy_SovereignBank(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1h']
        self.logger.info(f'[SovereignBank] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["whale_status"] = await self.bank.get_performance("WhaleHunter")
        self.vars["light_status"] = await self.bank.get_performance("SovereignLight")
        if self.vars["whale_status"].profit_pct > 5:
            await self.bank.set_allocation("WhaleHunter", 0.50)
            await self.bank.set_allocation("SovereignLight", 0.20)
            self.logger.info("تمت زيادة حصة صائد الحيتان نظراً لأدائه الفائق.")
        elif self.vars["light_status"].drawdown > 10:
            await self.bank.set_allocation("SovereignLight", 0.05)
            self.logger.info("تحذير: تقليل حصة وكيل النور بسبب الخسارة المتفاقمة.")
        await self.emit_testimony({
            "action": "NEUTRAL",
            "equity_report": await self.bank.total_equity(),
            "reason": "Sovereign Balance Health Check"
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