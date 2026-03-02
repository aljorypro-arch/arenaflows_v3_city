def build_explanation(ctx, row, signals, score):
    reasons = []
    warnings = []

    # ---- COIL ----
    if signals["coil"]:
        reasons.append("السوق في حالة ضغط (ATR منخفض + Volume منخفض + MACD ضيق)")

    # ---- BREAKOUT ----
    if signals["breakout"]:
        reasons.append("زيادة مفاجئة في ATR وVolume مع توسع MACD")

    # ---- TREND END ----
    if signals["trend_end"]:
        warnings.append("تعب ترند + تصحيح عميق → احتمال نهاية الموجة")

    # ---- STRUCTURE ----
    if ctx.structure_strength > 0.6:
        reasons.append("هيكل سوق قوي يدعم الاتجاه")
    else:
        warnings.append("هيكل ضعيف")

    # ---- FATIGUE ----
    if ctx.fatigue_index > 0.65:
        warnings.append("مؤشر التعب مرتفع")

    # ---- RETRACEMENT ----
    if ctx.retracement_ratio > 2.2:
        warnings.append("تصحيح أكبر من الطبيعي")

    narrative = " | ".join(reasons + warnings)

    confidence = min(1.0, score / 5)

    return {
        "reasons": reasons,
        "warnings": warnings,
        "confidence": confidence,
        "narrative": narrative
    }