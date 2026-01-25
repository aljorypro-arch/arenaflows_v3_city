from src.core.agent import BaseAgent
from src.strategies.context_assembler import ContextAssembler
from src.strategies.reasoning_judge import ReasoningJudge
import pandas as pd

class Strategy_SovereignCourt(BaseAgent):
    """
    Sovereign Court (Full Integration).
    Builds the case via ContextAssembler (Facts Judges).
    Delivers judgment via ReasoningJudge (Ollama).
    """

    async def setup(self):
        self.logger.info("[SovereignCourt] Initializing The Court Architecture...")
        # Initialize the components
        # Note: We share the bus
        self.assembler = ContextAssembler("CourtClerk", self.bus)
        self.reasoning_judge = ReasoningJudge("KingOllama", self.bus)
        
        # We need to piggyback the setup if they had any (they pass currently)
        await self.assembler.setup()
        await self.reasoning_judge.setup()
        
        self.vars["status"] = "Active"

    async def get_verdict(self, symbol=None):
        # 1. Get Data
        df = self.get_df()
        if len(df) < 50:
            return self._format_verdict("WAIT", 0, "Initializing...")

        # FIX: Ensure timestamp is int (ms) for consistency
        if 'timestamp' in df.columns and df['timestamp'].dtype == 'object':
             try:
                 # Convert ISO string/object to datetime then to int ms
                 # Pandas to_datetime handles ISO format well
                 df['timestamp'] = pd.to_datetime(df['timestamp'])
                 # Convert to ms: int64 (ns) // 1000000
                 df['timestamp'] = df['timestamp'].astype('int64') // 10**6
             except Exception as e:
                 print(f"[Strategy Error] Timestamp conversion failed: {e}")

        # 2. Extract Facts (The Facts Court)
        # This updates the assembler's internal state (history)
        case_file = self.assembler.process_candle(df)
        
        # 3. Deliberation (The King)
        # We only bother the King if there are NEW facts or structural events?
        # Or every candle?
        # To avoid rate limits and noise, maybe only when 'active_flags' or specifically interesting facts appear?
        # For this test, let's allow every candle but rely on the Judge's internal check?
        # ReasoningJudge.deliberate checks "if not facts_list: return WAIT".
        # But process_candle returns "new_facts_this_round".
        
        # Optimization: Only call LLM if there are NEW facts this round.
        # IMPROVED FILTER: Wake the King for ZONE_RETEST or significant BREAKOUT events.
        new_facts = case_file.get("latest_facts", [])
        significant_events = ['ZONE_RETEST', 'BREAKOUT', 'IMPULSE_START']
        has_trigger = any(f['type'] in significant_events for f in new_facts)
        
        if not has_trigger:
             # الصمت الذهبي: لا جديد يستدعي انتباه الملك
             return self._format_verdict("WAIT", 0, "Silent: No Significant Trigger")
             
        verdict_data = await self.reasoning_judge.deliberate(case_file)
        
        # 4. Format Output
        # Map ALLOW_LONG -> BUY, ALLOW_SHORT -> SELL
        v = verdict_data['verdict'].upper()
        action = "WAIT"
        if "LONG" in v or "BUY" in v: action = "BUY"
        elif "SHORT" in v or "SELL" in v: action = "SELL"
        elif "EXIT" in v: action = "EXIT"
        
        return self._format_verdict(
            action, 
            verdict_data.get('confidence', 0), 
            f"{verdict_data['reasoning']} (Flags: {case_file.get('active_flags')})"
        )

    def _format_verdict(self, action, confidence, basis):
        return {
            'direction': action,
            'confidence': confidence,
            'comment': basis
        }
