import json
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List

logger = logging.getLogger("ArenaFlows.Court.Karma")

class KarmaLedger:
    """
    📜 سجل الكارما (The Book of Deeds).
    يتابع أداء القضاة ويعدل أوزانهم بناءً على صدق نبؤاتهم.
    يطبق قانون "البقاء للأصلح": القاضي الذي يقل وزنه عن 0.5 يتم نفيه (Banned).
    """
    BAN_THRESHOLD = 0.5
    WIN_DELTA = 0.05
    LOSS_DELTA = -0.05

    def __init__(self, storage_path: str = "data/karma_ledger.json"):
        self.storage_path = storage_path
        self.judges_weights: Dict[str, float] = {}
        self.pending_votes: List[Dict] = [] 
        self._load()

    def _load(self):
        """تحميل السجل من القرص."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.judges_weights = data.get("weights", {})
                    self.pending_votes = data.get("pending", [])
            except Exception as e:
                logger.error(f"فشل تحميل سجل الكارما: {e}")
        
        # الأوزان الافتراضية للقضاة المعروفين (Sovereign Defaults)
        defaults = {
            "Strategy_SovereignDerivatives": 1.618,
            "Strategy_SovereignRubberBand": 1.1,
            "Strategy_SovereignMagnet": 1.0,
            "Strategy_SovereignTrust": 1.0,
            "Strategy_SovereignKeltner": 1.0,
            "Strategy_SovereignStructure": 1.0,
            "WaveJudge": 1.0,
            "ContextProvost": 1.1
        }
        for k, v in defaults.items():
            current_w = self.judges_weights.get(k, 0.0)
            # Divine Amnesty: Resurrection Protocol
            # If a judge was unjustly banned (weight < 0.5), restore them.
            if current_w < self.BAN_THRESHOLD:
                logger.warning(f"👼 Divine Amnesty: Resurrecting Judge {k} (Weight Reset to 1.0)")
                self.judges_weights[k] = max(v, 1.0)
            elif k not in self.judges_weights:
                self.judges_weights[k] = v

    def _save(self):
        """حفظ السجل على القرص."""
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump({
                    "weights": self.judges_weights,
                    "pending": self.pending_votes
                }, f, indent=4)
        except Exception as e:
            logger.error(f"فشل حفظ سجل الكارما: {e}")

    async def get_judge_weight(self, judge_name: str) -> float:
        """الحصول على الوزن الحالي للقاضي. يعود بـ 0 إذا كان محظوراً."""
        if self.is_banned(judge_name):
            return 0.0
        return self.judges_weights.get(judge_name, 1.0)
    
    def is_banned(self, judge_name: str) -> bool:
        """
        التحقق مما إذا كان القاضي منفيًا (وزنه تحت عتبة 0.5).
        """
        weight = self.judges_weights.get(judge_name, 1.0)
        return weight < self.BAN_THRESHOLD

    async def record_vote(self, judge_name: str, symbol: str, verdict: Any, entry_price: float):
        """
        تسجيل شهادة (تصويت) للمحاسبة المستقبلية.
        لا يسجل أصوات القضاة المنفيين.
        """
        if self.is_banned(judge_name):
            return # صوت المنفي لا يسمع

        entry = {
            "judge": judge_name,
            "symbol": symbol,
            "direction": verdict.direction,
            "confidence": verdict.confidence,
            "entry_price": entry_price,
            "timestamp": datetime.now().isoformat(),
            "status": "PENDING"
        }
        self.pending_votes.append(entry)
        self._save()

    async def audit_pending_votes(self, current_prices: Dict[str, float]):
        """
        🕵️ المحقق الآلي (Automatic Auditor).
        يراجع القرارات المعلقة، وإذا مرت 30 دقيقة يحاسب القاضي.
        """
        now = datetime.now()
        remaining_votes = []
        
        for vote in self.pending_votes:
            # 1. التحقق من مرور الوقت (30 دقيقة)
            vote_time = datetime.fromisoformat(vote['timestamp'])
            if (now - vote_time) < timedelta(minutes=30):
                remaining_votes.append(vote)
                continue
            
            # 2. المحاسبة
            symbol = vote['symbol']
            current_price = current_prices.get(symbol)
            
            if not current_price or not vote.get('entry_price'):
                remaining_votes.append(vote)
                continue
                
            entry_price = vote['entry_price']
            direction = vote['direction']
            
            # حساب التغير
            change_pct = (current_price - entry_price) / entry_price * 100
            
            # تحديد النجاح/الفشل
            success = False
            if direction == 'BUY' and change_pct > 0: success = True
            elif direction == 'SELL' and change_pct < 0: success = True
            elif direction == 'EXIT': success = True # الخروج المحايد لا يعاقب عليه
            elif direction == 'WAIT':
                # Smart Waiting: Success if market was choppy (moved less than 0.5%)
                if abs(change_pct) < 0.5:
                    success = True
                else:
                    # If market moved significantly, Waiting was a Missed Opportunity
                    success = False

            
            # 3. تعديل الوزن (The Judgment)
            judge = vote['judge']
            old_weight = self.judges_weights.get(judge, 1.0)
            
            delta = self.WIN_DELTA if success else self.LOSS_DELTA
            
            # التعديل
            new_weight = old_weight + delta
            # الحفاظ على حدود منطقية (لا سالب مطلق، ولكن تحت 0.5 = نفي)
            new_weight = max(0.01, min(5.0, new_weight))
            
            self.judges_weights[judge] = new_weight
            
            status_icon = "✅" if success else "❌"
            ban_status = "⛔ BANNED" if new_weight < self.BAN_THRESHOLD else ""
            
            logger.info(f"⚖️ المحققة كارما: القاضي {judge} {status_icon} في {symbol}. الوزن: {old_weight:.2f} -> {new_weight:.2f} {ban_status}")
            
        self.pending_votes = remaining_votes
        self._save()

    def get_pending_votes(self, symbol: str) -> List[Dict]:
        """الحصول على الأصوات المعلقة لرمز معين."""
        return [v for v in self.pending_votes if v['symbol'] == symbol]

    async def adjust_weight(self, judge_name: str, delta: float):
        """تعديل وزن قاضٍ يدوياً أو آلياً."""
        current = self.judges_weights.get(judge_name, 1.0)
        new_weight = max(0.01, min(5.0, current + delta))
        self.judges_weights[judge_name] = new_weight
        self._save()
        logger.info(f"⚖️ تعديل وزن القاضي {judge_name}: {current:.2f} -> {new_weight:.2f}")
