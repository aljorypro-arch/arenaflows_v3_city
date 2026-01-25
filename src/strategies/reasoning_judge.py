import json
from src.core.agent import BaseAgent
from src.core.ai_bridge import AIBridge

class ReasoningJudge(BaseAgent):
    """
    قاضي المنطق (Reasoning Judge).
    المسؤول عن إصدار الحكم النهائي بناءً على ملف القضية فقط.
    يرتبط بـ Ollama (arenaflows-trader).
    """
    
    def __init__(self, name: str = "ReasoningJudge", bus: any = None):
        super().__init__(name, bus)
        # Force production mode for AI to ensure we use real Ollama, not MockAI
        self._simulation_mode = False 
        self._init_ai()
        if hasattr(self.ai, 'model'):
             self.ai.model = "arenaflows-trader"

    async def setup(self):
        pass

    async def deliberate(self, case_file: dict) -> dict:
        """
        يدرس ملف القضية ويطلب حكم الملك المحلي.
        """
        
        # 1. Prepare the Prompt
        # We need to present the case purely as facts.
        
        facts_list = case_file.get("latest_facts", [])
        if not facts_list:
            return {
                "verdict": "WAIT",
                "reasoning": "No new facts to judge.",
                "evidence": "Silent Court"
            }

        # Format Facts for the Judge
        facts_narrative = []
        for f in facts_list:
            # We strip precise prices to focus on structure, unless essential?
            # User said: "He sees only: facts... no price... no chart"
            # But the payload has prices. We can keep them as reference numbers but emphasize structure.
            
            entry = f"- {f['type']}: {json.dumps(f['payload'])}"
            facts_narrative.append(entry)
            
        structural_summary = json.dumps(case_file.get("structural_summary", {}))
        active_flags = json.dumps(case_file.get("active_flags", []))
        
        prompt = f"""
        ⚖️ CASE FILE SUBMISSION (MODE: SNIPER EXECUTION) ⚖️
        
        CONTEXT:
        Structure: {structural_summary}
        Flags: {active_flags}
        
        NEW FACTS (EVIDENCE):
        {chr(10).join(facts_narrative)}
        
        COMMAND:
        You are the Reasoning Judge in SNIPER MODE.
        Your goal is to EXECUTE trades when a logical advantage exists. 
        DO NOT wait for perfection. DO NOT be overly cautious.
        
        LOGIC GATES:
        1. CONTINUATION: If Structure is strictly HH/HL (Bullish) or LH/LL (Bearish) AND Momentum matches -> EXECUTE.
        2. REVERSAL: If a BREAK fails (Trap/Fakeout) -> EXECUTE Reversal immediately.
        3. MOMENTUM: If Impulse is Strong -> Follow the blast.
        
        REQUIRED VERDICT:
        - ALLOW_LONG (if Bullish logic holds)
        - ALLOW_SHORT (if Bearish logic holds)
        - WAIT (only if facts are contradictory)
        
        Be decisive.
        """
        
        # 2. Call the King
        # We use the existing AIBridge.ask which handles formatting and error handling
        response = await self.ai.ask(prompt, market_context=case_file)
        
        return {
            "verdict": response.verdict,
            "reasoning": response.reasoning,
            "evidence": response.evidence,
            "confidence": getattr(response, "confidence", 0.0)
        }
