import asyncio, time
import logging
from typing import Any, Dict, List
from datetime import datetime
from .config import ROUND1_TIMEOUT_SEC, RISK_DISCOUNT_ON_TIMEOUT, REQUIRED_JUDGES, DEGRADED_POSITION_REDUCTION
from .types import CourtVerdict, Mode, JudgeVote, Decision
from .mizan import decide

logger = logging.getLogger("ArenaFlows.Court.V2")

class CouncilSession:
    def __init__(self, judges: list, execution_engine: Any = None, karma_ledger: Any = None, bus: Any = None, recorder: Any = None):
        self.judges = judges
        self.execution = execution_engine
        self.karma = karma_ledger
        self.bus = bus
        self.recorder = recorder
        self.last_mandate = None
        self.last_votes = []
        self.logger = logger
        
        # Event-Driven Support
        self.trigger_reason = None  # من TriggerQueue

    async def _consult_judge_safe(self, judge: Any, market_data: Any) -> JudgeVote:
        """
        Wrapper to talk to both Sovereign V2 Judges and Legacy V1 Judges.
        Handles both sync and async protocols safely.
        """
        judge_id = getattr(judge, "name", "Unknown")
        judge_weight = getattr(judge, "weight", 1.0)
        # self.logger.info(f"DEBUG: Consulting Judge {judge_id}...")
    

        if self.karma:
            try:
                judge_weight = await self.karma.get_judge_weight(judge_id)
            except: pass

        try:
            # 1. Attempt V2 Protocol (vote)
            if hasattr(judge, "vote"):
                if asyncio.iscoroutinefunction(judge.vote):
                    # If it's async, await it. The judge internal logic should yield or use threads if heavy.
                    result = await judge.vote(market_data)
                else:
                    # If it's sync, run in thread to avoid blocking loop
                    result = await asyncio.to_thread(judge.vote, market_data)
                
                if isinstance(result, JudgeVote):
                    result.weight = judge_weight
                    return result
                else:
                    logger.warning(f"Judge {judge_id} vote method returned unexpected type: {type(result)}. Expected JudgeVote.")
                    return JudgeVote(judge_id, "WAIT", 0.0, 0.0, justification="Invalid vote return type")
            
            # 2. Attempt V1 Protocol (get_verdict)
            elif hasattr(judge, "get_verdict"):
                # Pass market data and position to V1 judges
                my_pos = market_data.get("position")
                ind_results = market_data.get("ind_results")
                if asyncio.iscoroutinefunction(judge.get_verdict):
                    verdict_data = await judge.get_verdict("BTCUSDT", my_pos=my_pos, ind_results=ind_results)
                else:
                    verdict_data = await asyncio.to_thread(judge.get_verdict, "BTCUSDT", my_pos=my_pos, ind_results=ind_results)
                
                # Normalize Decision
                raw_dir = verdict_data.get("direction", "WAIT").upper()
                decision: Decision = "WAIT"
                if raw_dir in ["BUY", "LONG"]: decision = "BUY"
                elif raw_dir in ["SELL", "SHORT"]: decision = "SELL"
                elif raw_dir == "EXIT": decision = "EXIT"
                
                # Normalize Confidence: Force 0.0 to 1.0 range
                conf_raw = float(verdict_data.get("confidence", 0.0))
                if conf_raw > 1.0:
                    conf_raw /= 100.0  # Safe assumption for 0-100 scale
                confidence = max(0.0, min(1.0, conf_raw))
                
                return JudgeVote(
                    judge_id=judge_id,
                    decision=decision,
                    confidence=confidence,
                    weight=judge_weight,
                    justification=verdict_data.get("comment", ""),
                    sovereign_filter=verdict_data.get("sovereign_filter", "APPROVED")
                )
            
            return JudgeVote(judge_id, "WAIT", 0.0, 0.0)

        except Exception as e:
            logger.error(f"⚠️ Judge {judge_id} failed: {e}")
            return JudgeVote(judge_id, "WAIT", 0.0, 0.0)

    async def _round1(self, market, market_snapshot):
        # Merge position and pre-calculated indicators into market context for V1 judges
        market_ctx = {
            "market": market, 
            "position": market_snapshot.get("position"),
            "ind_results": market_snapshot.get("ind_results")
        }
        tasks = [self._consult_judge_safe(j, market_ctx) for j in self.judges]
        return await asyncio.wait_for(asyncio.gather(*tasks), timeout=ROUND1_TIMEOUT_SEC)

    async def run(self, market, active_judges_ids: set[str], market_snapshot: dict) -> tuple[CourtVerdict, List[JudgeVote]]:
        start = time.time()

        mode: Mode = "NORMAL"
        if not REQUIRED_JUDGES.issubset(active_judges_ids):
            mode = "DEGRADED"

        votes = []
        try:
            # self.logger.info(f"DEBUG: Starting Round 1 with {len(self.judges)} judges...")
            votes = await self._round1(market, market_snapshot)
            # self.logger.info(f"DEBUG: Got {len(votes)} votes.")
            valid_votes = [v for v in votes if v.weight > 0]
            decision, conf, sc = decide(valid_votes)
        except asyncio.TimeoutError:
            # Fail-Fast
            decision, conf, sc = "WAIT", 0.0, False
            if self.bus:
                 await self.bus.publish("court.timeout", {"time": time.time()}, "Council")

        if mode == "DEGRADED":
            conf *= DEGRADED_POSITION_REDUCTION

        verdict = CourtVerdict(
            decision=decision,
            confidence=conf,
            consensus_ratio=conf,
            strong_conflict=sc,
            mode=mode,
            timestamp=time.time(),
        )
        return verdict, votes

    async def convene(self, prices: Dict[str, float] = None, position: Dict[str, Any] = None, trigger_reason: Any = None, governor_state: str = None, ind_results: Dict = None):
        """
        Legacy Interface Compatibility Layer.
        Orchestrates the V2 logic + Execution Side Effects + Archiving.
        
        Args:
            prices: أسعار السوق الحالية
            position: المركز الحالي (إن وجد)
            trigger_reason: سبب انعقاد الجلسة (من Event System)
            governor_state: حالة السوق من المحافظ السيادي (إن وجدت)
            ind_results: النتائج المحسوبة مسبقاً للمؤشرات (لتجنب إعادة الحساب في القضاة)
        """
        # حفظ trigger_reason
        self.trigger_reason = trigger_reason
        from .data_warehouse import warehouse
        from .types import MarketVector
        
        # 0. Protection: Stop if price is missing or zero (Data Crime Prevention)
        symbol = next(iter(prices.keys())) if prices else "BTCUSDT"
        current_price = prices.get(symbol, 0.0) if prices else 0.0
        if current_price <= 0:
            logger.warning(f"🚫 Aborting Council Session: Zero Price Detected for {symbol}")
            return

        # 1. Setup Context
        active_ids = {getattr(j, "name", "Unknown") for j in self.judges}
        
        # Fetch historical DFA for Trend/MarketMaker
        df_15m = warehouse.get_df(symbol, "15m")
        df_5m = warehouse.get_df(symbol, "5m")
        
        # Choose the most relevant DF for the general session
        # Fusion engine usually likes 15m, but we can pass 5m if 15m is empty
        main_df = df_15m if not df_15m.empty else df_5m
        
        market = MarketVector(
            trend=0.0, # Will be calculated by judges
            volatility=0.0,
            liquidity=0.0,
            funding_rate=0.0,
            news_risk=0.0,
            df=main_df,
            candles=None, # df preferred
            events=self.trigger_reason.events if self.trigger_reason else []
        )
        
        # Inject pre-calculated indicators to prevent 79s bottleneck in judges
        market_context_data = {
            "position": position,
            "ind_results": ind_results
        }
        
        # 3. Run the Court Logic (Pure)
        verdict, votes = await self.run(market, active_ids, market_context_data)
        self.last_votes = votes

        # 3. Log & Publish (Side Effects)
        # 3. Log & Publish (Side Effects)
        self._log_verdict(verdict)

        # [NEW] Extract Market Timestamp EARLY
        market_ts = None
        if not main_df.empty:
            last_idx = main_df.index[-1]
            market_ts = str(last_idx) # Convert to string safely
        
        if self.bus:
            # self.logger.info(f"DEBUG: Publishing court.verdict with {len(votes)} votes...")
            await self.bus.publish("court.verdict", {
                "symbol": symbol,
                "market_timestamp": market_ts,      # <--- NEW FIELD
                "close_price": current_price,       # <--- NEW FIELD
                "governor_state": governor_state,   # <--- STATE FROM GOVERNOR
                "decision": verdict.decision,
                "confidence": verdict.confidence,
                "mode": verdict.mode,
                "conflict": verdict.strong_conflict,
                "votes": [
                    {
                        "judge_id": v.judge_id,
                        "decision": v.decision,
                        "confidence": v.confidence,
                        "justification": v.justification,
                        "sovereign_filter": getattr(v, 'sovereign_filter', 'APPROVED')
                    } for v in votes
                ]
            }, "Council")

        # 4. Execute (The Mandate)
        await self._execute_mandate(verdict)

        # 5. Archive (The Memory)
        if self.recorder:
            try:
                session_id = datetime.now().strftime("CASE-%Y%m%d-%H%M%S-%f")
                # Map Verdict to Legacy Dict
                legacy_decision = {
                    "action": verdict.decision,
                    "score": verdict.confidence,
                    "details": f"Mode: {verdict.mode}"
                }
                # Map Votes to Legacy List[Verdict] (best effort)
                # The recorder expects objects with .judge_name, .direction, etc.
                # Our JudgeVote has .judge_id, .decision.
                # We can wrap them dynamically or change recorder.
                # For safety, we use a simple adapter class or struct.
                legacy_votes = []
                now_str = datetime.now().isoformat()
                for v in votes:
                    legacy_votes.append(type("LegacyVote", (object,), {
                        "judge_id": v.judge_id, # Handle naming mismatch
                        "judge_name": v.judge_id,
                        "direction": v.decision,
                        "confidence": float(v.confidence * 100), # Legacy used 0-100
                        "execution_time": 0.0,
                        "comment": v.justification or "",
                        "verdict_id": str(session_id), # Ensure string
                        "timestamp": now_str,
                        "signature": "V2_SIG",
                        "entry_price": float(current_price) if current_price else 0.0,
                        "stop_loss": 0.0,
                        "take_profit": 0.0
                    }))
                
                # Check recorder column names (it uses .comment for reason)
                # Adapter for JudicialRecorderDB which expects .comment
                for lv in legacy_votes:
                    lv.comment = lv.comment # Just in case

                # Sovereign Genesis Sync: Use the actual Binance Timestamp from the DF if available
                binance_ts = None
                if not main_df.empty:
                    # Get the last timestamp from index and convert to ISO string
                    last_idx = main_df.index[-1]
                    if isinstance(last_idx, datetime):
                        binance_ts = last_idx.isoformat()
                    else:
                        # Fallback for integer/float timestamps
                        binance_ts = pd.to_datetime(last_idx).isoformat()

                # تمرير trigger_reason إذا كان موجوداً
                trigger_data = None
                if self.trigger_reason:
                    try:
                        trigger_data = self.trigger_reason.to_dict()
                    except:
                        trigger_data = {"info": str(self.trigger_reason)}
                
                self.recorder.record_session(
                    session_id, 
                    "BTCUSDT", 
                    legacy_decision, 
                    legacy_votes, 
                    forced_timestamp=binance_ts,
                    trigger_reason=trigger_data
                )
            except Exception as e:
                logger.error(f"⚠️ Failed to record session: {e}", exc_info=True)

    def _log_verdict(self, v: CourtVerdict):
        if v.decision == "WAIT":
            return  # 🔇 Silence the WAIT flood
            
        icon = "🟢" if v.decision == "BUY" else "🔴" if v.decision == "SELL" else "⚪"
        msg = f"{icon} Sovereign Decree: {v.decision} | Conf: {v.confidence * 100:.1f}% | Mode: {v.mode}"
        if v.strong_conflict:
            msg += " | ⚔️ CONFLICT DETECTED"
        logger.info(msg)
        if hasattr(logger, "console") and v.decision != "WAIT":
            logger.console(msg)

    async def _execute_mandate(self, v: CourtVerdict):
        if not self.execution: return

        # Map Verdict to Legacy Mandate Dict
        action = v.decision 
        if action == "BUY": action = "LONG"
        elif action == "SELL": action = "SHORT"
        
        # Size Logic (Basic Mapping)
        size = v.confidence # Use confidence as size percentage basis
        
        mandate = {
            "action": action,
            "size": size,
            "score": v.confidence,
            "details": f"Mode: {v.mode}"
        }

        # Edge Trigger Logic (Simple)
        should_execute = False
        if action in ["LONG", "SHORT", "EXIT"]:
            if self.last_mandate is None:
                should_execute = True
            elif self.last_mandate["action"] != action:
                should_execute = True
        
        if should_execute:
            self.last_mandate = mandate
            await self.execution.execute_mandate(mandate)

