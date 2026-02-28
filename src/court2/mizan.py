# src/court/mizan.py
from collections import defaultdict
from .config import ELITE_PERCENTILE, CONSENSUS_THRESHOLD
from .types import JudgeVote, Decision

def _elite_judges(votes: list[JudgeVote]) -> set[str]:
    sorted_by_weight = sorted(votes, key=lambda v: v.weight, reverse=True)
    k = max(1, int(len(sorted_by_weight) * ELITE_PERCENTILE))
    return {v.judge_id for v in sorted_by_weight[:k]}

def strong_conflict(votes: list[JudgeVote]) -> bool:
    elites = _elite_judges(votes)
    # 👑 SOVEREIGN PATCH: Only active decisions (BUY/SELL) create a conflict.
    # WAIT (Neutrality) does not block a focused active elite.
    elite_active_votes = [v.decision for v in votes if v.judge_id in elites and v.decision != "WAIT"]
    return len(set(elite_active_votes)) > 1

def consensus_ratio(votes: list[JudgeVote]) -> float:
    scores = defaultdict(float)
    for v in votes:
        scores[v.decision] += v.weight * v.confidence
    total = sum(scores.values()) or 1.0
    return max(scores.values()) / total

def decide(votes: list[JudgeVote]) -> tuple[Decision, float, bool]:
    if not votes:
        return "WAIT", 0.0, False
        
    # 👑 SOVEREIGN OVERRIDE: Single Judge Authority
    if len(votes) == 1:
        v = votes[0]
        return v.decision, v.confidence, False
        
    sc = strong_conflict(votes)
    cr = consensus_ratio(votes)
    if sc or cr < CONSENSUS_THRESHOLD:
        return "WAIT", cr, sc

    scores = defaultdict(float)
    for v in votes:
        scores[v.decision] += v.weight * v.confidence
    decision = max(scores, key=scores.get)
    confidence = scores[decision] / (sum(scores.values()) or 1.0)
    return decision, confidence, sc
