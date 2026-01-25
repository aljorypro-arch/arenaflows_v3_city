from dataclasses import dataclass
from typing import Any, Dict, Optional, List
from abc import abstractmethod
import pandas as pd
from src.core.agent import BaseAgent

@dataclass
class Fact:
    """
    Immutable representation of a market fact.
    Standardized payload for all Judges.
    """
    type: str                 # SWING / BREAK / SEQUENCE / FAILURE / IMPULSE
    payload: Dict[str, Any]   # The actual data
    confidence: float         # 0.0 to 1.0
    timestamp: int            # Time of the event (candle time)

class BaseJudge(BaseAgent):
    """
    The Base Fact Judge.
    Inherits from BaseAgent to allow integration into the Sovereign system,
    but operates as a pure extractor within the Facts Court.
    """
    
    def __init__(self, name: str = "BaseJudge", bus: Any = None):
        # We handle case where bus is None for purely testing purposes
        super().__init__(name, bus if bus else "MockBus")

    async def setup(self):
        """Required by BaseAgent but not used in synchronous extraction mode."""
        pass

    @abstractmethod
    def evaluate(self, data: pd.DataFrame, facts: List[Fact] = []) -> Optional[Fact]:
        """
        Pure extraction method.
        Analyzes data and previous facts to produce a single new Fact (or None).
        
        Args:
            data (pd.DataFrame): OHLCV data.
            facts (List[Fact]): List of facts established so far in the current case.
            
        Returns:
            Optional[Fact]: The extracted fact, or None if no event occurred.
        """
        pass
