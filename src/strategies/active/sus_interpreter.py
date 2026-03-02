import json
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


# ──────────────────────────────────────────────
# 1. DATA MODELS
# ──────────────────────────────────────────────

class Direction(str, Enum):
    UP   = "UP"
    DOWN = "DOWN"
    FLAT = "FLAT"

class Verdict(str, Enum):
    BUY  = "BUY"
    SELL = "SELL"
    WAIT = "WAIT"

class Regime(str, Enum):
    TREND    = "TREND"
    SIDEWAYS = "SIDEWAYS"
    RANGE    = "RANGE"


@dataclass
class TrendEngineData:
    """بيانات من sensor TRENDENGINE"""
    candle_idx:         int
    timestamp:          str
    open:               float
    high:               float
    low:                float
    close:              float
    volume:             float
    bias:               float           # -1 → bearish, +1 → bullish
    fatigue_index:      float           # 0 = energetic, 1 = exhausted
    fvg:                int             # 1 = FVG present
    bos:                int             # 1 = BOS present
    chop_state:         int             # 1 = choppy/noisy market
    HH: bool; HL: bool; LH: bool; LL: bool
    structure_strength: float           # -1 = strong bear, +1 = strong bull
    volatility:         float
    volume_factor:      float
    trend_score:        float           # range roughly -5 to +5
    regime:             str
    direction:          str


@dataclass
class UranusSignal:
    """إشارة واحدة من sensor URANUS"""
    type:       str          # BOS | ORDER_BLOCK | FVG
    subtype:    str = ""     # BULLISH | BEARISH
    direction:  str = ""     # UP | DOWN (for BOS)
    id:         str = ""
    top:        float = 0.0
    bottom:     float = 0.0
    mitigated:  bool = False
    description: str = ""


@dataclass
class UranusData:
    candle_idx: int
    timestamp:  str
    signals:    list[UranusSignal] = field(default_factory=list)


@dataclass
class InterpretationResult:
    """النتيجة الكاملة للتفسير"""
    verdict:            Verdict
    confidence:         float
    direction:          Direction
    reason:             str
    score_breakdown:    dict
    active_zones:       list[dict]
    warnings:           list[str]
    override_triggered: bool = False


# ──────────────────────────────────────────────
# 2. SCORING ENGINE
# ──────────────────────────────────────────────

class ScoringEngine:
    """
    يحسب score مُركّب من المصدرين ويُقرر الاتجاه
    """

    # أوزان كل مكوّن (مجموعها 100)
    WEIGHTS = {
        "trend_score":        25,   # من TRENDENGINE
        "structure_strength": 20,   # من TRENDENGINE
        "bias":               10,   # من TRENDENGINE
        "bos_uranus":         20,   # من URANUS
        "ob_uranus":          15,   # من URANUS
        "fvg_uranus":         10,   # من URANUS
    }

    def compute(
        self,
        te: TrendEngineData,
        ur: UranusData
    ) -> dict:
        scores = {}

        # — TRENDENGINE scores —
        scores["trend_score"] = self._normalize_trend_score(te.trend_score)
        scores["structure_strength"] = te.structure_strength          # already -1 to +1
        scores["bias"] = te.bias                                      # already -1 to +1

        # — URANUS scores —
        bos_score = 0
        ob_score  = 0
        fvg_score = 0
        penalty   = 0.0

        for sig in ur.signals:
            if sig.type == "BOS":
                bos_score = -1.0 if sig.direction == "DOWN" else 1.0
            elif sig.type == "ORDER_BLOCK" and not sig.mitigated:
                ob_score = -1.0 if sig.subtype == "BEARISH" else 1.0
            elif sig.type == "FVG" and not sig.mitigated:
                fvg_score = -1.0 if sig.subtype == "BEARISH" else 1.0

        scores["bos_uranus"] = bos_score
        scores["ob_uranus"]  = ob_score
        scores["fvg_uranus"] = fvg_score

        # — Weighted composite —
        composite = sum(
            scores[k] * (self.WEIGHTS[k] / 100)
            for k in scores
        )

        # — 🛡️ Resistance Penalty —
        # If we are bullish but facing many unmitigated bearish walls, reduce score
        unmitigated_bearish = sum(1 for s in ur.signals if s.subtype == "BEARISH" and not s.mitigated)
        unmitigated_bullish = sum(1 for s in ur.signals if s.subtype == "BULLISH" and not s.mitigated)

        if composite > 0.2 and unmitigated_bearish > 3:
            penalty = -0.15 * (unmitigated_bearish / 5)
            composite += penalty
        elif composite < -0.2 and unmitigated_bullish > 3:
            penalty = 0.15 * (unmitigated_bullish / 5)
            composite += penalty

        return {"components": scores, "composite": composite, "penalty": penalty}

    def _normalize_trend_score(self, ts: float) -> float:
        """تحويل trend_score (~-5 to +5) إلى نطاق -1 to +1"""
        return max(-1.0, min(1.0, ts / 5.0))


# ──────────────────────────────────────────────
# 3. MTF CONFLICT RESOLVER
# ──────────────────────────────────────────────

class MTFConflictResolver:
    """
    يحل مشكلة CONFLICTING بين الـ timeframes
    بدلاً من إعطاء WAIT دائمًا، يبحث عن override conditions
    """

    def resolve(
        self,
        te: TrendEngineData,
        ur: UranusData,
        composite_score: float
    ) -> tuple[bool, str]:
        """
        Returns: (override_triggered, reason)
        """
        bullish_conds = []
        bearish_conds = []

        # 1. Structure
        if te.HH and te.HL: bullish_conds.append("Bullish structure (HH+HL)")
        if te.LH and te.LL: bearish_conds.append("Bearish structure (LH+LL)")

        # 2. Trend Score
        if te.trend_score > 2.5: bullish_conds.append(f"Strong trend_score ({te.trend_score:.1f})")
        if te.trend_score < -2.5: bearish_conds.append(f"Strong trend_score ({te.trend_score:.1f})")

        # 3. Uranus Signals
        unmitigated_bear = sum(1 for s in ur.signals if (s.subtype=="BEARISH" or s.direction=="DOWN") and not s.mitigated)
        unmitigated_bull = sum(1 for s in ur.signals if (s.subtype=="BULLISH" or s.direction=="UP") and not s.mitigated)

        if unmitigated_bull >= 2: bullish_conds.append(f"Uranus: {unmitigated_bull} bull signs")
        if unmitigated_bear >= 2: bearish_conds.append(f"Uranus: {unmitigated_bear} bear signs")

        # Decision based on composite direction
        triggered = False
        reasons = []

        if composite_score > 0.4:
            if len(bullish_conds) >= 2:
                triggered = True
                reasons = bullish_conds
        elif composite_score < -0.4:
            if len(bearish_conds) >= 2:
                triggered = True
                reasons = bearish_conds

        return triggered, " | ".join(reasons) if reasons else ""


# ──────────────────────────────────────────────
# 4. FATIGUE & RISK FILTER
# ──────────────────────────────────────────────

class FatigueFilter:
    """
    يفحص هل السوق متعب (عدم الدخول في momentum ضعيف)
    """

    def check(self, te: TrendEngineData) -> tuple[bool, list[str]]:
        """
        Returns: (entry_allowed, warnings)
        """
        warnings = []
        entry_allowed = True

        # تحذير: إرهاق عالٍ
        if te.fatigue_index > 0.75:
            warnings.append(f"⚠️  High fatigue ({te.fatigue_index:.2f}) — momentum fading")
            entry_allowed = False

        # تحذير: حركة مرتبكة (chop)
        if te.chop_state == 1:
            warnings.append("⚠️  Chop state active — avoid entries")
            entry_allowed = False

        # تحذير: حجم ضعيف
        if te.volume_factor < 0.4:
            warnings.append(f"⚠️  Low volume factor ({te.volume_factor:.2f}) — weak conviction")

        # تحذير: تقلب عالٍ جداً
        if te.volatility > 0.9:
            warnings.append(f"⚠️  Extreme volatility ({te.volatility:.2f}) — widen stops")

        return entry_allowed, warnings


# ──────────────────────────────────────────────
# 5. ZONE EXTRACTOR
# ──────────────────────────────────────────────

class ZoneExtractor:
    """
    يستخرج مناطق الدخول المحتملة من ORDER_BLOCKs و FVGs
    """

    def extract(self, ur: UranusData, current_price: float) -> list[dict]:
        zones = []

        for sig in ur.signals:
            if sig.type in ("ORDER_BLOCK", "FVG") and not sig.mitigated:
                distance = None
                distance_pct = None
                midpoint = None
                if sig.top is not None and sig.bottom is not None and sig.top > 0:
                    midpoint = (sig.top + sig.bottom) / 2
                    distance = abs(current_price - midpoint)
                    distance_pct = (distance / current_price) * 100

                zones.append({
                    "id":           sig.id or sig.type,
                    "type":         sig.type,
                    "subtype":      sig.subtype,
                    "top":          sig.top,
                    "bottom":       sig.bottom,
                    "midpoint":     round(midpoint, 2) if midpoint else None,
                    "distance_pct": round(distance_pct, 3) if distance_pct else None,
                    "mitigated":    sig.mitigated,
                    "status":       "🎯 NEAR" if distance_pct and distance_pct < 0.5 else "📍 ACTIVE"
                })

        # ترتيب حسب القرب من السعر الحالي
        zones.sort(key=lambda z: z["distance_pct"] or 999)
        return zones


# ──────────────────────────────────────────────
# 6. MAIN INTERPRETER
# ──────────────────────────────────────────────

class SignalInterpreter:
    """
    المحرك الرئيسي — يجمع كل المكونات ويُصدر القرار النهائي
    """

    def __init__(self):
        self.scorer   = ScoringEngine()
        self.resolver = MTFConflictResolver()
        self.fatigue  = FatigueFilter()
        self.zones    = ZoneExtractor()

    def interpret(
        self,
        te: TrendEngineData,
        ur: UranusData,
        existing_verdict: Optional[str] = None
    ) -> InterpretationResult:

        # ── Step 1: حساب الـ scores
        score_result = self.scorer.compute(te, ur)
        composite    = score_result["composite"]

        # ── Step 2: فحص الإرهاق والفلاتر
        entry_allowed, warnings = self.fatigue.check(te)

        # ── Step 3: حل تعارض الـ MTF
        override, override_reason = self.resolver.resolve(te, ur, composite)

        # ── Step 4: استخراج مناطق الدخول
        active_zones = self.zones.extract(ur, te.close)

        # ── Step 5: تحديد الاتجاه
        if composite < -0.15:
            direction = Direction.DOWN
        elif composite > 0.15:
            direction = Direction.UP
        else:
            direction = Direction.FLAT

        # ── Step 6: إصدار القرار
        verdict, confidence, reason = self._decide(
            composite, direction, entry_allowed,
            override, override_reason, existing_verdict, te
        )

        return InterpretationResult(
            verdict=verdict,
            confidence=round(confidence, 3),
            direction=direction,
            reason=reason,
            score_breakdown=score_result,
            active_zones=active_zones,
            warnings=warnings,
            override_triggered=override
        )

    def _decide(
        self, composite, direction, entry_allowed,
        override, override_reason, existing_verdict, te
    ) -> tuple[Verdict, float, str]:

        # 1. Protection First: Fixed Filters (Chop & Extreme Volatility)
        # Even if override exists, we don't enter into a suicide mission (Chop/Crazy Vol)
        if te.chop_state == 1:
            return Verdict.WAIT, 0.2, "🚫 ENTRY BLOCKED: Market is Choppy (Sideways noise)"
        
        if te.volatility > 1.2: # Threshold for extreme danger
            return Verdict.WAIT, 0.1, "🚫 ENTRY BLOCKED: Extreme Volatility (High Risk)"

        # 2. Logic Gating
        if not entry_allowed and not override:
            return Verdict.WAIT, 0.3, "Entry blocked by fatigue/volume filters."

        # 3. Score Threshold
        if abs(composite) < 0.20: # Raised threshold for better quality
            return Verdict.WAIT, 0.4, f"Composite score too weak ({composite:.3f}) — no edge"

        # قرار SELL
        if direction == Direction.DOWN:
            confidence = min(0.95, 0.5 + abs(composite) * 0.5)
            # تخفيض الثقة لو السوق sideways
            if te.regime == "SIDEWAYS":
                confidence *= 0.85
                reason = f"SELL signal | Sideways regime (confidence reduced) | {override_reason}"
            else:
                reason = f"SELL signal | Trend regime confirmed | {override_reason}"
            return Verdict.SELL, confidence, reason

        # قرار BUY
        if direction == Direction.UP:
            confidence = min(0.95, 0.5 + abs(composite) * 0.5)
            if te.regime == "SIDEWAYS":
                confidence *= 0.85
                reason = f"BUY signal | Sideways regime (confidence reduced) | {override_reason}"
            else:
                reason = f"BUY signal | Trend regime confirmed | {override_reason}"
            return Verdict.BUY, confidence, reason

        return Verdict.WAIT, 0.5, "Direction inconclusive"


# ──────────────────────────────────────────────
# 7. PARSERS — قراءة JSONL
# ──────────────────────────────────────────────

def parse_trendengine(record: dict) -> TrendEngineData:
    d = record["data"]
    return TrendEngineData(
        candle_idx=record.get("candle_idx", 0),
        timestamp=record.get("timestamp", ""),
        **{k: d[k] for k in [
            "open","high","low","close","volume","bias","fatigue_index",
            "fvg","bos","chop_state","HH","HL","LH","LL",
            "structure_strength","volatility","volume_factor","trend_score",
            "regime","direction"
        ] if k in d}
    )

def parse_uranus(record: dict) -> UranusData:
    signals = []
    for item in record.get("data", []):
        signals.append(UranusSignal(
            type        = item.get("type", ""),
            subtype     = item.get("subtype", ""),
            direction   = item.get("direction", ""),
            id          = item.get("id", ""),
            top         = float(item.get("top", 0.0) or 0.0),
            bottom      = float(item.get("bottom", 0.0) or 0.0),
            mitigated   = item.get("mitigated", False),
            description = item.get("description", ""),
        ))
    return UranusData(
        candle_idx=record.get("candle_idx", 0),
        timestamp=record.get("timestamp", ""),
        signals=signals
    )


# ──────────────────────────────────────────────
# 8. REPORT PRINTER
# ──────────────────────────────────────────────

def print_report(result: InterpretationResult, te: TrendEngineData, ur: UranusData):
    SEP = "─" * 60

    print(f"\n{'═'*60}")
    print(f"  📊 SIGNAL INTERPRETATION REPORT")
    print(f"  🕐 {te.timestamp}  |  Candle #{te.candle_idx}")
    print(f"{'═'*60}")

    # الحكم النهائي
    emoji = {"BUY": "🟢", "SELL": "🔴", "WAIT": "🟡"}[result.verdict.value]
    print(f"\n  {emoji} VERDICT: {result.verdict.value}")
    print(f"  📈 DIRECTION: {result.direction.value}")
    print(f"  🎯 CONFIDENCE: {result.confidence * 100:.1f}%")
    if result.override_triggered:
        print(f"  ⚡ OVERRIDE: ACTIVE")
    print(f"\n  📝 REASON:\n     {result.reason}")

    # تفكيك الـ scores
    print(f"\n{SEP}")
    print(f"  SCORE BREAKDOWN")
    print(SEP)
    components = result.score_breakdown["components"]
    for name, score in components.items():
        bar  = "█" * int(abs(score) * 10)
        sign = "+" if score >= 0 else "-"
        src  = "TRENDENGINE" if name in ("trend_score","structure_strength","bias") else "URANUS"
        print(f"  {name:<22} [{src}]  {sign}{abs(score):.3f}  {bar}")
    print(f"\n  {'COMPOSITE SCORE':<22}           {result.score_breakdown['composite']:+.4f}")

    # بيانات TRENDENGINE
    print(f"\n{SEP}")
    print(f"  TRENDENGINE RAW")
    print(SEP)
    print(f"  Regime:      {te.regime}  |  Direction: {te.direction}")
    print(f"  Trend Score: {te.trend_score:.4f}")
    print(f"  Structure:   {te.structure_strength}  (HH:{te.HH} HL:{te.HL} LH:{te.LH} LL:{te.LL})")
    print(f"  Fatigue:     {te.fatigue_index:.4f}  |  Volatility: {te.volatility:.4f}")
    print(f"  Volume Fct:  {te.volume_factor:.4f}  |  Bias: {te.bias}")

    # إشارات URANUS
    print(f"\n{SEP}")
    print(f"  URANUS SIGNALS ({len(ur.signals)} total)")
    print(SEP)
    for sig in ur.signals:
        mit = "✅ mitigated" if sig.mitigated else "🔴 active"
        if sig.type == "BOS":
            print(f"  🔷 BOS [{sig.direction}]  {sig.description}  {mit}")
        elif sig.type == "ORDER_BLOCK":
            print(f"  🟦 OB  [{sig.subtype}]  {sig.id}  top:{sig.top}  bot:{sig.bottom}  {mit}")
        elif sig.type == "FVG":
            print(f"  🟨 FVG [{sig.subtype}]  {sig.id}  top:{sig.top}  bot:{sig.bottom}  {mit}")

    # مناطق الدخول
    if result.active_zones:
        print(f"\n{SEP}")
        print(f"  ACTIVE ENTRY ZONES")
        print(SEP)
        for z in result.active_zones:
            print(f"  {z['status']}  {z['type']} [{z['subtype']}]  "
                  f"mid:{z['midpoint']}  dist:{z['distance_pct']}%")

    # تحذيرات
    if result.warnings:
        print(f"\n{SEP}")
        print(f"  WARNINGS")
        print(SEP)
        for w in result.warnings:
            print(f"  {w}")

    print(f"\n{'═'*60}\n")
