import asyncio
from src.core.agent import BaseAgent

class Strategy_JudicialAuditor(BaseAgent):
    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['1h']
        self.logger.info(f'[JudicialAuditor] تم التحميل والاشتراك في نبض السوق.')
        self.subscribe('market.ohlcv', self.on_tick)

    async def on_tick(self, event):
        self.vars["last_trade"] = await self.history.get_last_closed()
        if self.vars["last_trade"].pnl < 0:
            self.vars["audit_report"] = await self.audit.analyze_loss(self.vars["last_trade"].id)
            if self.vars["audit_report"].is_logical_error:
                self.logger.info("🚫 رصد خطأ منطقي ناتج عن عيب في برمجة الوكيل: " + str(self.vars["last_trade"]).agent_name)
                await self.audit.revoke_license(self.vars["last_trade"].agent_name)
                await self.emit_testimony({
                    "action": "WAIT",
                    "agent": self.vars["last_trade"].agent_name,
                    "reason": "Terminal Logic Error detected: License Revoked",
                    "confidence": 1.0
                })
            else:
                self.logger.info("✅ نتيجة التحقيق: خسارة طبيعية ناتجة عن تقلبات السوق.")
            pass # end
        pass # end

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