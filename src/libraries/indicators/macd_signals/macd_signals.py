"""
📡 MACD Signals Engine — Sovereign Grade
=========================================
مكتبة نظيفة لكشف إشارات MACD بنوعيها:

1. MACD Cross  : تقاطع خط MACD مع خط الإشارة (Bullish / Bearish)
2. MACD Divergence : اختلاف السعر مع MACD (Regular / Hidden)

الاستخدام:
    engine = MACDSignalsEngine()
    signals = engine.detect(df)
    for sig in signals:
        print(sig.signal_type.value, sig.confidence, sig.direction)
"""

import logging
import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

logger = logging.getLogger(__name__)


# ==============================================================================
# 📊 DATA STRUCTURES
# ==============================================================================

class MACDSignalType(Enum):
    """أنواع إشارات MACD المدعومة."""
    BULLISH_CROSS      = "MACD_BULLISH_CROSS"       # تقاطع صاعد
    BEARISH_CROSS      = "MACD_BEARISH_CROSS"       # تقاطع هابط
    BULLISH_DIVERGENCE = "MACD_DIVERGENCE_BULL"     # تباين إيجابي (انعكاس صعودي)
    BEARISH_DIVERGENCE = "MACD_DIVERGENCE_BEAR"     # تباين سلبي (انعكاس هبوطي)
    HIDDEN_BULL_DIV    = "MACD_HIDDEN_DIV_BULL"     # تباين خفي صاعد (استمرار)
    HIDDEN_BEAR_DIV    = "MACD_HIDDEN_DIV_BEAR"     # تباين خفي هابط (استمرار)


@dataclass
class MACDSignal:
    """
    إشارة MACD مكتشفة.

    Attributes:
        signal_type: نوع الإشارة.
        direction: الاتجاه (BULLISH / BEARISH).
        confidence: مستوى الثقة (0.0 → 1.0).
        bar_index: رقم الشمعة في الـ DataFrame.
        price: السعر عند الإشارة.
        macd_value: قيمة MACD عند الإشارة.
        description: وصف نصي للإشارة.
        source: اسم المصدر (للتتبع).
    """
    signal_type : MACDSignalType
    direction   : str
    confidence  : float
    bar_index   : int
    price       : float
    macd_value  : float
    description : str
    source      : str = "MACDSignalsEngine"


# ==============================================================================
# ⚙️ ENGINE
# ==============================================================================

class MACDSignalsEngine:
    """
    محرك إشارات MACD السيادي.

    يكشف:
    - MACD Bullish/Bearish Cross  (تقاطع خط MACD مع signal)
    - Regular Divergence (Bull/Bear)
    - Hidden Divergence  (Bull/Bear)

    Args:
        fast_length: فترة المتوسط السريع (EMA). Default: 12.
        slow_length: فترة المتوسط البطيء (EMA). Default: 26.
        signal_length: فترة خط الإشارة (EMA of MACD). Default: 9.
        lookback: عدد الشمعات للبحث عن القمم/القيعان للـ divergence. Default: 14.
        min_bars: الحد الأدنى للشمعات قبل بدء الحساب. Default: 50.
    """

    def __init__(
        self,
        fast_length  : int   = 12,
        slow_length  : int   = 26,
        signal_length: int   = 9,
        lookback     : int   = 14,
        min_bars     : int   = 50,
    ) -> None:
        """تهيئة محرك MACD."""
        self.fast_length   = fast_length
        self.slow_length   = slow_length
        self.signal_length = signal_length
        self.lookback      = lookback
        self.min_bars      = min_bars

    # --------------------------------------------------------------------------
    def _calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        حساب MACD + Signal + Histogram.

        Args:
            df: DataFrame يحتوي على عمود 'close'.

        Returns:
            نفس الـ DataFrame مع إضافة أعمدة macd, signal, histogram.
        """
        close = df["close"]
        ema_fast   = close.ewm(span=self.fast_length,   adjust=False).mean()
        ema_slow   = close.ewm(span=self.slow_length,   adjust=False).mean()
        macd_line  = ema_fast - ema_slow
        signal_line= macd_line.ewm(span=self.signal_length, adjust=False).mean()
        histogram  = macd_line - signal_line

        df = df.copy()
        df["_macd"]      = macd_line
        df["_signal"]    = signal_line
        df["_histogram"] = histogram
        return df

    # --------------------------------------------------------------------------
    def _detect_cross(self, df: pd.DataFrame) -> list[MACDSignal]:
        """
        كشف تقاطعات MACD مع Signal في آخر شمعة.

        Args:
            df: DataFrame مع أعمدة _macd و _signal.

        Returns:
            قائمة بالإشارات المكتشفة.
        """
        signals: list[MACDSignal] = []
        if len(df) < 3:
            return signals

        idx  = len(df) - 1
        prev = df.iloc[-2]
        curr = df.iloc[-1]

        prev_macd   = prev["_macd"]
        prev_signal = prev["_signal"]
        curr_macd   = curr["_macd"]
        curr_signal = curr["_signal"]

        price    = float(curr["close"])
        macd_val = float(curr_macd)

        # Bullish Cross: MACD كان تحت Signal ثم تجاوزه للأعلى
        if prev_macd <= prev_signal and curr_macd > curr_signal:
            cross_strength = abs(curr_macd - curr_signal)
            confidence = min(0.9, 0.60 + cross_strength * 0.5)
            signals.append(MACDSignal(
                signal_type = MACDSignalType.BULLISH_CROSS,
                direction   = "BULLISH",
                confidence  = round(confidence, 3),
                bar_index   = idx,
                price       = price,
                macd_value  = macd_val,
                description = f"MACD crossed above Signal ({curr_macd:.4f} > {curr_signal:.4f})",
            ))
            logger.debug(f"📡 [MACD] Bullish Cross @ {price:.2f} | Conf: {confidence:.0%}")

        # Bearish Cross: MACD كان فوق Signal ثم تراجع تحته
        elif prev_macd >= prev_signal and curr_macd < curr_signal:
            cross_strength = abs(curr_macd - curr_signal)
            confidence = min(0.9, 0.60 + cross_strength * 0.5)
            signals.append(MACDSignal(
                signal_type = MACDSignalType.BEARISH_CROSS,
                direction   = "BEARISH",
                confidence  = round(confidence, 3),
                bar_index   = idx,
                price       = price,
                macd_value  = macd_val,
                description = f"MACD crossed below Signal ({curr_macd:.4f} < {curr_signal:.4f})",
            ))
            logger.debug(f"📡 [MACD] Bearish Cross @ {price:.2f} | Conf: {confidence:.0%}")

        return signals

    # --------------------------------------------------------------------------
    def _find_pivots(
        self,
        series: pd.Series,
        lookback: int,
        find_highs: bool,
    ) -> Optional[tuple[int, float]]:
        """
        إيجاد آخر قمة أو قاع في السلسلة.

        Args:
            series: السلسلة المراد البحث فيها.
            lookback: نافذة البحث.
            find_highs: True للبحث عن القمم، False للقيعان.

        Returns:
            (index, value) أو None إذا لم يُعثر على pivot.
        """
        window = series.iloc[-(lookback + 1):-1]
        if len(window) < 3:
            return None

        vals  = window.values
        idxs  = window.index

        for i in range(len(vals) - 1, 0, -1):
            v = vals[i]
            if find_highs:
                if v == max(vals[max(0, i - 3): i + 1]):
                    return (int(idxs[i]), float(v))
            else:
                if v == min(vals[max(0, i - 3): i + 1]):
                    return (int(idxs[i]), float(v))
        return None

    # --------------------------------------------------------------------------
    def _detect_divergence(self, df: pd.DataFrame) -> list[MACDSignal]:
        """
        كشف Regular Divergence و Hidden Divergence.

        Regular Bearish: سعر قمة جديدة ← MACD قمة أقل → انعكاس هبوطي
        Regular Bullish: سعر قاع جديد  ← MACD قاع أعلى → انعكاس صعودي
        Hidden Bearish : سعر قمة أقل   ← MACD قمة أعلى → استمرار هبوطي
        Hidden Bullish : سعر قاع أعلى  ← MACD قاع أقل  → استمرار صعودي

        Args:
            df: DataFrame مع أعمدة close, _macd.

        Returns:
            قائمة بالإشارات المكتشفة.
        """
        signals: list[MACDSignal] = []
        if len(df) < self.lookback + 5:
            return signals

        idx        = len(df) - 1
        curr_price = float(df["close"].iloc[-1])
        curr_macd  = float(df["_macd"].iloc[-1])

        price_series = df["close"].reset_index(drop=True)
        macd_series  = df["_macd"].reset_index(drop=True)

        # ── Regular Bearish: Price Higher High + MACD Lower High ──
        prev_price_high = self._find_pivots(price_series, self.lookback, find_highs=True)
        prev_macd_high  = self._find_pivots(macd_series,  self.lookback, find_highs=True)

        if prev_price_high and prev_macd_high:
            if curr_price > prev_price_high[1] and curr_macd < prev_macd_high[1]:
                signals.append(MACDSignal(
                    signal_type = MACDSignalType.BEARISH_DIVERGENCE,
                    direction   = "BEARISH",
                    confidence  = 0.78,
                    bar_index   = idx,
                    price       = curr_price,
                    macd_value  = curr_macd,
                    description = (
                        f"Bearish Div: Price HH ({curr_price:.2f} > {prev_price_high[1]:.2f}) "
                        f"but MACD LH ({curr_macd:.4f} < {prev_macd_high[1]:.4f})"
                    ),
                ))
                logger.debug(f"📡 [MACD] Regular Bearish Divergence @ {curr_price:.2f}")

            # Hidden Bearish: Price Lower High + MACD Higher High
            elif curr_price < prev_price_high[1] and curr_macd > prev_macd_high[1]:
                signals.append(MACDSignal(
                    signal_type = MACDSignalType.HIDDEN_BEAR_DIV,
                    direction   = "BEARISH",
                    confidence  = 0.65,
                    bar_index   = idx,
                    price       = curr_price,
                    macd_value  = curr_macd,
                    description = (
                        f"Hidden Bear Div: Price LH ({curr_price:.2f} < {prev_price_high[1]:.2f}) "
                        f"but MACD HH ({curr_macd:.4f} > {prev_macd_high[1]:.4f})"
                    ),
                ))
                logger.debug(f"📡 [MACD] Hidden Bearish Divergence @ {curr_price:.2f}")

        # ── Regular Bullish: Price Lower Low + MACD Higher Low ──
        prev_price_low = self._find_pivots(price_series, self.lookback, find_highs=False)
        prev_macd_low  = self._find_pivots(macd_series,  self.lookback, find_highs=False)

        if prev_price_low and prev_macd_low:
            if curr_price < prev_price_low[1] and curr_macd > prev_macd_low[1]:
                signals.append(MACDSignal(
                    signal_type = MACDSignalType.BULLISH_DIVERGENCE,
                    direction   = "BULLISH",
                    confidence  = 0.78,
                    bar_index   = idx,
                    price       = curr_price,
                    macd_value  = curr_macd,
                    description = (
                        f"Bullish Div: Price LL ({curr_price:.2f} < {prev_price_low[1]:.2f}) "
                        f"but MACD HL ({curr_macd:.4f} > {prev_macd_low[1]:.4f})"
                    ),
                ))
                logger.debug(f"📡 [MACD] Regular Bullish Divergence @ {curr_price:.2f}")

            # Hidden Bullish: Price Higher Low + MACD Lower Low
            elif curr_price > prev_price_low[1] and curr_macd < prev_macd_low[1]:
                signals.append(MACDSignal(
                    signal_type = MACDSignalType.HIDDEN_BULL_DIV,
                    direction   = "BULLISH",
                    confidence  = 0.65,
                    bar_index   = idx,
                    price       = curr_price,
                    macd_value  = curr_macd,
                    description = (
                        f"Hidden Bull Div: Price HL ({curr_price:.2f} > {prev_price_low[1]:.2f}) "
                        f"but MACD LL ({curr_macd:.4f} < {prev_macd_low[1]:.4f})"
                    ),
                ))
                logger.debug(f"📡 [MACD] Hidden Bullish Divergence @ {curr_price:.2f}")

        return signals

    # --------------------------------------------------------------------------
    def detect(self, df: pd.DataFrame) -> list[MACDSignal]:
        """
        نقطة الدخول الرئيسية — يكشف كل الإشارات دفعة واحدة.

        Args:
            df: DataFrame يحتوي على أعمدة: open, high, low, close, volume.

        Returns:
            قائمة بكل إشارات MACD المكتشفة في آخر شمعة.

        Example:
            >>> engine = MACDSignalsEngine()
            >>> signals = engine.detect(df)
            >>> for s in signals:
            ...     print(s.signal_type.value, s.direction, s.confidence)
        """
        if df is None or len(df) < self.min_bars:
            logger.debug(f"MACDSignals: بيانات غير كافية ({len(df) if df is not None else 0} < {self.min_bars})")
            return []

        if "close" not in df.columns:
            logger.warning("MACDSignals: عمود 'close' غير موجود")
            return []

        try:
            df_calc = self._calculate_macd(df)
            signals: list[MACDSignal] = []
            signals.extend(self._detect_cross(df_calc))
            signals.extend(self._detect_divergence(df_calc))
            return signals
        except Exception as ex:
            logger.error(f"MACDSignals Error: {ex}", exc_info=True)
            return []
