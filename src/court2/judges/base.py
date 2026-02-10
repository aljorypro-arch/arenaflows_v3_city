# src/court/judges/base.py
from abc import ABC, abstractmethod
from ..types import JudgeVote, MarketVector

class Judge(ABC):
    id: str
    weight: float

    @abstractmethod
    async def vote(self, market: MarketVector) -> JudgeVote:
        raise NotImplementedError
