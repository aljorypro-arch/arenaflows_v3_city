def detect_coil(row):
    return bool(
        row.ATR < row.ATR_mean
        and row.volume < row.VOL_mean
        and abs(row.histogram) < row.HIST_std
    )

def detect_breakout(row):
    return bool(
        row.ATR > row.ATR_mean
        and row.volume > row.VOL_mean
        and abs(row.histogram) > row.HIST_std
    )

def detect_trend_end(ctx):
    return (
        ctx.fatigue_index > 0.65
        and ctx.retracement_ratio > 2.2
    )