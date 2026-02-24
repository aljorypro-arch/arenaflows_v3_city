class AIMetaMemory:

    def __init__(self):
        self.regime_history = []
        self.flashback_events = []

    def record_state(self, state):
        self.regime_history.append(state)

        if state.collapse_imminent:
            self.flashback_events.append(state)

    def recent_flashback_density(self, window=20):
        recent = self.regime_history[-window:]
        if not recent:
            return 0.0

        events = sum(
            1 for s in recent
            if s.collapse_imminent
        )

        return events / len(recent)