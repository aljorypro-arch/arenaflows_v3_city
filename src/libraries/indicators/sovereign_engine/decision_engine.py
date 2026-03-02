from .feature_builder import build_features
from .signal_rules import detect_coil, detect_breakout, detect_trend_end
from .scorer import sovereign_score
from .config import SovereignConfig
from .explanation import build_explanation


class SovereignDecisionEngine:

    def __init__(self, config=None):
        self.cfg = config or SovereignConfig()

    def run(self, df, ctx):
        df = build_features(df)
        row = df.iloc[-1]

        signals = {
            "coil": detect_coil(row),
            "breakout": detect_breakout(row),
            "trend_end": detect_trend_end(ctx)
        }

        score = sovereign_score(ctx, row)

        decision = "WAIT"
        if signals["trend_end"]:
            decision = "EXIT"
        elif score >= self.cfg.SCORE_THRESHOLD:
            decision = "ENTER"
        elif signals["breakout"] and score >= (self.cfg.SCORE_THRESHOLD - 1):
            decision = "ENTER"

        explanation = build_explanation(ctx, row, signals, score)    

        return {
            "decision": decision,
            "score": score,
            "signals": signals,
            **explanation
        }