from src.governor.regime_sensor import RegimeSensor
from src.governor.capital_intelligence import CapitalIntelligence
from src.governor.ai_meta_memory import AIMetaMemory
from src.governor.state_machine import SovereignState, RegimeType


class SovereignGovernor:

    def __init__(self, trades_log=None, cognition_log=None):

        self.sensor = RegimeSensor()
        self.capital_ai = CapitalIntelligence()
        self.memory = AIMetaMemory()

        self.trades_log = trades_log
        self.cognition_log = cognition_log

        self.state: SovereignState = SovereignState(
            regime=RegimeType.TRANSITION,
            flashback_risk=0.0,
            collapse_imminent=False
        )

        self.active_regime = self.state.regime
        self.risk_multiplier = 1.0

    # ===============================
    # MAIN ENTRY (OLD COMPATIBLE CALL)
    # ===============================
    def evaluate_market_consciousness(
        self,
        market_data,
        swings
    ):

        self.state = self.sensor.analyze(swings)

        self.active_regime = self.state.regime

        self.memory.record_state(self.state)

        self.risk_multiplier = self.capital_ai.allocate(self.state)

        return self.state

    # ===============================
    # GOVERNOR PERMISSION GATE
    # ===============================
    def is_participation_allowed(self, strategy_name: str):

        if self.state.collapse_imminent:
            return False

        if self.state.flashback_risk > 0.75:
            return False

        return True

    # ===============================
    # RISK ACCESSOR
    # ===============================
    def get_risk_multiplier(self):
        return self.risk_multiplier