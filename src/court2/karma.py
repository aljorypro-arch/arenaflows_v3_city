# src/court/karma.py
from .config import RISK_AMP, BLACK_SWAN_INDEX

def reward_or_penalize(base: float, confidence: float, profit: float, market_shock_index: float) -> float:
    if market_shock_index >= BLACK_SWAN_INDEX:
        return 0.0

    factor = 1 + (confidence - 0.5) * RISK_AMP
    if profit > 0:
        return base * factor
    else:
        return -base * factor
