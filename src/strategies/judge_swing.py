from typing import Optional, List
import pandas as pd
from .fact_protocol import BaseJudge, Fact

# We import SwingMACD_v10 from its source
import sys
import os

# Add lab path to sys.path to allow import
# Assuming structure: strategies/ -> src/strategies. We need src/lab
current_dir = os.path.dirname(os.path.abspath(__file__))
lab_path = os.path.join(current_dir, "../lab")
if lab_path not in sys.path:
    sys.path.append(lab_path)

from SwingMACD_v10 import SwingMACD_v10

class JudgeSwing(BaseJudge):
    """
    شاهد القمم والقيعان (Foundational Witness).
    يعتمد حصريًا على SwingMACD_v10.
    """

    def __init__(self, name: str = "JudgeSwing", bus: any = None):
        super().__init__(name, bus)
        self.swingmacd = SwingMACD_v10()
        self._last_seen_index = None

    def evaluate(self, data: pd.DataFrame, facts: List[Fact] = []) -> Optional[Fact]:
        # Ensure 'time' column exists for SwingMACD if not present
        if 'time' not in data.columns and 'timestamp' in data.columns:
             data = data.copy()
             data['time'] = data['timestamp']
             
        if 'time' not in data.columns:
            # If no time/timestamp, SwingMACD might fail or return basic results.
            # We assume standard dataframe format with at least OHLC.
            pass

        # SwingMACD expects standard names.
        
        results = self.swingmacd.calculate(data)
        
        # We need to find if there is a NEW swing in the results.
        # SwingMACD returns a list of results for each candle.
        # We look for the LATEST detected swing.
        
        # Iterate backwards to find the last confirmed swing
        last_swing_item = None
        for item in reversed(results):
            if item.get('swing_type'):
                last_swing_item = item
                break
        
        if not last_swing_item:
            return None

        # Determine index. 
        # Note: SwingMACD results don't explicitly have 'index' unless we correlate with DF.
        # But 'time' is in the result.
        
        # Ideally we want the index of the swing candle in the DataFrame.
        # We can try to match the time.
        swing_time = last_swing_item['time']
        
        # Simple duplication check using time/timestamp as unique ID
        if self._last_seen_index == swing_time:
            return None

        # Verify if this swing is "fresh" enough or we are just processing history?
        # The prompt says: "Prevents duplication (only new swings reported)".
        # In a streaming context, we only return a Fact if it wasn't returned before.
        
        self._last_seen_index = swing_time
        
        # Extract type: "High Swing" or "Low Swing"
        raw_type = last_swing_item['swing_type']
        swing_type = "HIGH" if "High" in raw_type else "LOW"
        price = last_swing_item['price_at_swing']
        
        return Fact(
            type="SWING",
            payload={
                "swing_type": swing_type,   # HIGH / LOW
                "price": float(price),
                "index": int(swing_time) if isinstance(swing_time, (int, float)) else str(swing_time),
                "source": "SwingMACD_v10"
            },
            confidence=1.0,
            timestamp=swing_time
        )
