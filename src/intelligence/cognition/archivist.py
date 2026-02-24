import json
import logging
import asyncio
from datetime import datetime

class CognitionArchivist:
    """
    🏛️ Cognition Archivist (ReAct Sidecar)
    Listens to Court Verdicts and saves the reasoning trace to a dedicated log.
    Allows for deep auditing of "Why" a trade was made.
    """
    def __init__(self, bus, log_path="logs/cognition_trace.log"):
        self.bus = bus
        self.log_path = log_path
        self.logger = logging.getLogger("CognitionArchivist")
        self.is_running = False

    async def start(self):
        self.is_running = True
        self.bus.subscribe("court.verdict", self._on_verdict)
        self.logger.info(f"🏛️ Cognition Archivist started. Logging to {self.log_path}")

    async def stop(self):
        self.is_running = False

    async def _on_verdict(self, event):
        if not self.is_running: return
        
        payload = event.payload
        self.logger.info(f"DEBUG: [Archivist] Received verdict for {payload.get('symbol')} - Votes: {len(payload.get('votes', []))}")
        # print(f"DEBUG: Archivist received verdict for {payload.get('symbol')} - Votes count: {len(payload.get('votes', []))}")
        
        # [NEW] Determine Timestamp Priority
        market_ts = payload.get("market_timestamp")
        system_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        final_ts = market_ts if market_ts else system_ts

        # Extract reasoning trace
        trace = {
            "timestamp": final_ts,
            "close_candle": payload.get("close_price", 0.0),
            "state": payload.get("governor_state", "UNKNOWN"),
            "timestamp_flashback": system_ts,
            "symbol": payload.get("symbol", "N/A"),
            "verdict": payload.get("decision", "WAIT"),
            "confidence": payload.get("confidence", 0.0),
            "sovereign_filter": payload.get("sovereign_filter", "N/A"),
            "judges": []
        }
        
        # Capture judge-specific logic
        votes = payload.get("votes", [])
        for vote in votes:
            reason = vote.get("justification") or vote.get("comment", "No Reason")
            s_filter = vote.get("sovereign_filter", "APPROVED")
            
            # Clean judge reason from sovereign stamp for clear logging
            if s_filter and s_filter in reason:
                reason = reason.replace(f" | {s_filter}", "").replace(s_filter, "").strip()
            
            trace["judges"].append({
                "id": vote.get("judge_id"),
                "decision": vote.get("decision"),
                "confidence": vote.get("confidence"),
                "reason": reason,
                "filter": s_filter
            })

        # Persist to log
        try:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(trace, ensure_ascii=False) + "\n")
        except Exception as e:
            self.logger.error(f"Failed to archive cognition: {e}")
