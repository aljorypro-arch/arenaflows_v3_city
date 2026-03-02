def sovereign_score(ctx, row):
    score = 0

    if ctx.structure_strength > 0.6:
        score += 1

    if row.volume > row.VOL_mean:
        score += 1

    if abs(row.histogram) > row.HIST_std:
        score += 1

    if ctx.fatigue_index < 0.6:
        score += 1

    if row.ATR > row.ATR_mean:
        score += 1

    return int(score)