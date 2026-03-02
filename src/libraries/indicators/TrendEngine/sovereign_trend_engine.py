import pandas as pd
import numpy as np

# ==============================================
# SOVEREIGN TREND ENGINE
# Timeframe: 15m
# Warmup candles: 200
# Working candles: 150-170
# ==============================================

class SovereignTrendEngine:
    def __init__(self,
                 structure_w=3,
                 volatility_w=2,
                 volume_w=1.5,
                 bias_w=2,
                 fatigue_w=2,
                 fvg_w=1.5,       # 👑 Sovereign Event: FVG Propulsion
                 bos_w=2.0,       # 👑 Sovereign Event: Structure Break
                 chop_w=-2.0,     # 👑 Sovereign Event: Contracting Range Penalty
                 trend_threshold=3,
                 chop_threshold=0):

        self.structure_w = structure_w
        self.volatility_w = volatility_w
        self.volume_w = volume_w
        self.bias_w = bias_w
        self.fatigue_w = fatigue_w
        self.fvg_w = fvg_w
        self.bos_w = bos_w
        self.chop_w = chop_w
        self.trend_threshold = trend_threshold
        self.chop_threshold = chop_threshold

    # ==============================================
    # -------- CORE HELPERS ------------------------
    # ==============================================

    def compute_atr(self, df, period=14):
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        return true_range.rolling(period).mean()

    def detect_structure(self, df):
        df['HH'] = df['high'] > df['high'].shift(1)
        df['HL'] = df['low'] > df['low'].shift(1)
        df['LH'] = df['high'] < df['high'].shift(1)
        df['LL'] = df['low'] < df['low'].shift(1)

        structure_strength = (
            df['HH'].astype(int) + df['HL'].astype(int)
            - df['LH'].astype(int) - df['LL'].astype(int)
        ) / 2

        return structure_strength.fillna(0)

    def volatility_expansion(self, df):
        atr = self.compute_atr(df)
        atr_change = atr / atr.shift(5)
        return atr_change.fillna(0)

    def volume_spike(self, df):
        return (df['volume'] / df['volume'].rolling(20).mean()).fillna(0)

    # ==============================================
    # -------- TREND SCORE -------------------------
    # ==============================================

    def compute_trend_score(self, df):
        df = df.copy()

        df['structure_strength'] = self.detect_structure(df)
        df['volatility'] = self.volatility_expansion(df)
        df['volume_factor'] = self.volume_spike(df)

        score = (
            self.structure_w * df['structure_strength'] +
            self.volatility_w * df['volatility'] +
            self.volume_w * df['volume_factor']
        )

        # Bias
        if 'bias' in df.columns:
            score += self.bias_w * df['bias']

        # Fatigue
        if 'fatigue_index' in df.columns:
            score -= self.fatigue_w * df['fatigue_index']
            
        # 👑 Sovereign Events (Propulsion & Suppression)
        if 'fvg' in df.columns:
            # Expected: +1 (Bullish), -1 (Bearish), 0 (None)
            score += self.fvg_w * df['fvg']
            
        if 'bos' in df.columns:
            # Expected: +1 (Bullish Break), -1 (Bearish Break), 0 (None)
            score += self.bos_w * df['bos']
            
        if 'chop_state' in df.columns:
            # Expected: 1 (COIL/Contracting Range present), 0 (None)
            # Penalty applied absolute to suppress score
            score -= self.chop_w * df['chop_state']

        df['trend_score'] = score
        return df

    # ==============================================
    # -------- REGIME DETECTOR ---------------------
    # ==============================================

    def detect_regime(self, df):
        df = self.compute_trend_score(df)

        conditions = [
            df['trend_score'] > self.trend_threshold,
            df['trend_score'] < self.chop_threshold
        ]

        choices = ['TREND', 'SIDEWAYS']
        df['regime'] = np.select(conditions, choices, default='NEUTRAL')

        # Direction (Sovereign V2: Macro-Awareness)
        # If bias is present, use it to dictate macro direction. 
        # Otherwise fallback to local structure strength.
        if 'bias' in df.columns:
            # bias is expected to be mapped as: + (UP), - (DOWN), 0 (NONE)
            df['direction'] = np.where(df['bias'] > 0,
                                       'UP',
                                       np.where(df['bias'] < 0,
                                                'DOWN',
                                                'NONE'))
        else:
            df['direction'] = np.where(df['structure_strength'] > 0,
                                       'UP',
                                       np.where(df['structure_strength'] < 0,
                                                'DOWN',
                                                'NONE'))

        return df

    # ==============================================
    # -------- MTF CONFLUENCE DETECTOR -------------
    # ==============================================

    def evaluate_confluence(self, trends_dict: dict) -> dict:
        """
        👑 Sovereign Alignment Protocol: 
        Evaluates trend alignment across multiple timeframes (e.g. 15m, 1h, 4h).
        Requires trends_dict = {'15m': df_15m, '1h': df_1h, '4h': df_4h}
        """
        if not trends_dict:
            return {'state': 'UNKNOWN', 'score': 0}

        directions = []
        regimes = []
        
        for tf, df_tf in trends_dict.items():
            if df_tf is not None and not df_tf.empty:
                last_row = df_tf.iloc[-1]
                directions.append(last_row.get('direction', 'NONE'))
                regimes.append(last_row.get('regime', 'NEUTRAL'))
        
        up_count = directions.count('UP')
        down_count = directions.count('DOWN')
        total_frames = len(directions)
        
        state = 'CONFLICTING'
        score = 0
        
        if up_count == total_frames and total_frames > 1:
            state = 'SOVEREIGN_GOLD_TRADE_UP'
            score = 100
        elif down_count == total_frames and total_frames > 1:
            state = 'SOVEREIGN_GOLD_TRADE_DOWN'
            score = -100
        elif up_count > down_count:
            state = 'MACRO_BULLISH_MIXED'
            score = 50
        elif down_count > up_count:
            state = 'MACRO_BEARISH_MIXED'
            score = -50

        return {
            'state': state,
            'score': score,
            'directions': directions,
            'regimes': regimes
        }

    # ==============================================
    # -------- HUMAN READABLE REPORT ---------------
    # ==============================================

    def speak(self, row):
        msg = []

        if row['regime'] == 'TREND':
            msg.append('🔥 Trend detected')
            msg.append(f"Direction: {row['direction']}")
            msg.append(f"Score: {round(row['trend_score'],2)}")
            
            # Sovereign Event Announcer
            if 'fvg' in row and row['fvg'] != 0:
                msg.append('⚡ FVG Propelled')
            if 'bos' in row and row['bos'] != 0:
                msg.append('🔨 Structure Broken')

        elif row['regime'] == 'SIDEWAYS':
            msg.append('⚠️ Market in chop / range')
            msg.append(f"Score: {round(row['trend_score'],2)}")
            if 'chop_state' in row and row['chop_state'] > 0:
                msg.append('🗜️ COIL Contracting')

        else:
            msg.append('⏳ Waiting... no clear regime')
            msg.append(f"Score: {round(row['trend_score'],2)}")

        return ' | '.join(msg)


# ==============================================
# -------- USAGE EXAMPLE ------------------------
# ==============================================

if __name__ == '__main__':
    # Example dataframe columns required:
    # open high low close volume bias fatigue_index

    df = pd.read_csv('candles.csv')

    engine = SovereignTrendEngine()
    df = engine.detect_regime(df)

    last = df.iloc[-1]
    print(engine.speak(last))
