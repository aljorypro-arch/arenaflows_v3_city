# src/court/emergency.py
from .config import EMERGENCY_TRIGGERS

def is_emergency(market_snapshot: dict) -> bool:
    if abs(market_snapshot.get("price_change_1h", 0)) >= EMERGENCY_TRIGGERS["PRICE_CHANGE_1H"]:
        return True
    if market_snapshot.get("news_risk", 0) >= EMERGENCY_TRIGGERS["NEWS_RISK"]:
        return True
    if market_snapshot.get("volatility_regime") == EMERGENCY_TRIGGERS["VOLATILITY_REGIME"]:
        return True
    return False
