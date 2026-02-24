class CapitalIntelligence:

    def __init__(self, base_risk=1.0):
        self.base_risk = base_risk

    def allocate(self, sovereign_state):

        risk = self.base_risk

        if sovereign_state.collapse_imminent:
            risk *= 0.25

        elif sovereign_state.flashback_risk > 0.6:
            risk *= 0.5

        elif sovereign_state.regime.name == "TREND":
            risk *= 1.2

        return max(0.05, risk)