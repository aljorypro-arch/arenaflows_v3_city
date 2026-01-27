
from datetime import datetime, time
import pytz

class ChronosGate_V3:
    """
    ⏳ Chronos Gate V3 (The Time Keeper)
    Simplified for Sovereign Council V3.
    Acts as a synchronous 'Permission Layer'.
    """
    def __init__(self):
        # 🕰️ Define Gold Windows (UTC)
        # London: 08:00 - 16:00 UTC
        # New York: 13:00 - 21:00 UTC
        # Overlap: 13:00 - 16:00 UTC (The Golden Hour)
        self.windows = [
            {"name": "LONDON", "start": time(8, 0), "end": time(16, 0)},
            {"name": "NEW_YORK", "start": time(13, 0), "end": time(21, 0)},
        ]
        self.manual_override = False # Used for admin bypass

    def check_access(self, current_dt: datetime = None) -> dict:
        """
        Checks if the current time is within a Gold Window.
        Returns detailed status dict.
        """
        if self.manual_override:
            return {"status": "OPEN", "reason": "ADMIN_OVERRIDE", "window": "ALL"}

        # Use provided time or current UTC
        if current_dt is None:
            now_utc = datetime.now(pytz.UTC).time()
        else:
            # Ensure we are checking TIME part
            now_utc = current_dt.time() if isinstance(current_dt, datetime) else current_dt

        active_windows = []
        for window in self.windows:
            if window["start"] <= now_utc <= window["end"]:
                active_windows.append(window["name"])

        if active_windows:
            return {
                "status": "OPEN", 
                "reason": "GOLD_WINDOW", 
                "window": "+".join(active_windows)
            }
        else:
            return {
                "status": "CLOSED", 
                "reason": "LOW_LIQUIDITY", 
                "window": "NONE"
            }

    def get_market_session(self) -> str:
        """Helper to just get the session name string"""
        result = self.check_access()
        return result.get("window", "NONE")
