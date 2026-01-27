import asyncio
import pandas_ta as ta
import numpy as np
import os
from datetime import datetime
from src.core.agent import BaseAgent

class Strategy_SovereignRubberBand_v3(BaseAgent):
    """
    ⚔️ SovereignRubberBand V3 (Mean Reversion Master)
    --------------------------------------------------
    Designed for CHOPPY/RANGING markets.
    Logic:
    1. Bollinger Bands (20, 2.0): Buy Low, Sell High.
    2. RSI (14) < 30 & Rising (Long) / > 70 & Falling (Short).
    3. ADX (14) < 25 (Weak Trend Only).
    4. SMA (200) Distance < 0.5% (Range Confirmation).
    5. Volume > SMA(20) * 1.2 (Activity Confirmation).
    6. Candlestick Patterns (Hammer, Engulfing).
    """

    async def setup(self):
        self.vars = {}
        self.required_timeframes = ['5m']
        self.logger.info(f'[RubberBand_v2] جاهز للارتداد (Mean Reversion).')

    async def get_verdict(self, symbol=None):
        try:
            # 1. Get Data
            df = self.get_df()
            if df is None or len(df) < 200:
                # Need 200 candles for SMA(200)
                return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'Insufficient Data (<200)'}, symbol)

            # Extract Series
            close = df['close']
            high = df['high']
            low = df['low']
            open_ = df['open']
            volume = df['volume']
            
            # --- INDICATORS ---                                
            
            # 1. Bollinger Bands (20, 2.0)
            bb = ta.bbands(close, length=20, std=2.0)
            if bb is None: 
                return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': 'BB Error'}, symbol)

            col_lower = [c for c in bb.columns if c.startswith('BBL')][0]
            col_upper = [c for c in bb.columns if c.startswith('BBU')][0]
            col_basis = [c for c in bb.columns if c.startswith('BBM')][0]

            lower = bb[col_lower].iloc[-1]
            upper = bb[col_upper].iloc[-1]
            basis = bb[col_basis].iloc[-1] # SMA 20
            
            # 2. RSI (14)
            rsi = ta.rsi(close, length=14)
            curr_rsi = rsi.iloc[-1]
            prev_rsi = rsi.iloc[-2]


            # 2. MA (5)
            ma5 = ta.sma(close, length=5)
            curr_ma5 = ma5.iloc[-1]
            prev_ma5 = ma5.iloc[-2]

            # 2. MA (10)
            ma10 = ta.sma(close, length=10)
            curr_ma10 = ma10.iloc[-1]
            prev_ma10 = ma10.iloc[-2]
            
            # 3. ADX (14)
            adx_df = ta.adx(high, low, close, length=14)
            col_adx = [c for c in adx_df.columns if c.startswith('ADX')][0]
            curr_adx = adx_df[col_adx].iloc[-1] if adx_df is not None else 0
            
            # 4. SMA(200) - For Filtering
            sma200 = ta.sma(close, length=200).iloc[-1]
            
            # 5. Volume SMA(20)
            vol_sma20 = ta.sma(volume, length=20).iloc[-1]
            
            # --- CURRENT CANDLE DATA ---
            curr_close = close.iloc[-1]
            curr_open = open_.iloc[-1]
            curr_high = high.iloc[-1]
            curr_low = low.iloc[-1]
            curr_vol = volume.iloc[-1]
            
            prev_close = close.iloc[-2]
            prev_open = open_.iloc[-2]

            # --- PATTERN RECOGNITION (Manual) ---
            body = abs(curr_close - curr_open)
            upper_wick = curr_high - max(curr_close, curr_open)
            lower_wick = min(curr_close, curr_open) - curr_low
            
            # Bullish Hammer: Long lower wick, small body
            is_hammer = (lower_wick > 1.8 * body) and (upper_wick < body)
            
            # Bullish Engulfing: Prev Red, Curr Green, Engulfs
            is_bull_engulfing = (prev_close < prev_open) and (curr_close > curr_open) and \
                                (curr_open <= prev_close) and (curr_close >= prev_open)
                                
            # Bearish Shooting Star: Long upper wick, small body
            is_shooting_star = (upper_wick > 1.8 * body) and (lower_wick < body)
            
            # Bearish Engulfing: Prev Green, Curr Red, Engulfs
            is_bear_engulfing = (prev_close > prev_open) and (curr_close < curr_open) and \
                                (curr_close <= prev_open) and (curr_open >= prev_close)

            # --- FILTERS ---
            # 1. Trend Filter: ADX < 25 (Choppy/Ranging)
            is_choppy = (curr_adx < 25)
            
            # 2. Range Filter: Price within 0.5% of SMA200
            dist = abs(curr_close - sma200) / sma200
            is_ranging = (dist <= 0.005)
            
            # 3. Volume Filter: Curr Vol > 1.2 * SMA(Vol)
            is_vol_ok = (curr_vol > vol_sma20 * 1.2)


            # --- POSITION LOGIC ---
            my_pos = await self.market.get_position(symbol)
            is_flat = (my_pos.size == 0)
            is_long = (my_pos.amount > 0)
            is_short = (my_pos.amount < 0)

            verdict = {
                'direction': 'WAIT', 
                'confidence': 0, 
                'comment': f"ADX:{curr_adx:.1f} | DistSMA200:{dist:.2%} | Vol:{curr_vol:.0f}",
                'source': 'MEAN_REVERSION' 
            }
            
            # --- OPENING POSITIONS ---
            if is_flat:
                if not is_choppy:
                    verdict['comment'] = f"WAIT: Strong Trend (ADX {curr_adx:.1f} > 25)"
                elif not is_ranging:
                    verdict['comment'] = f"WAIT: Not Ranging (Dist {dist:.2%} > 0.5%)"
                elif not is_vol_ok:
                    verdict['comment'] = f"WAIT: Low Volume ({curr_vol:.0f} < {vol_sma20*1.2:.0f})"
                else:
                    # ENTRY LONG (Relaxed)
                    # 4. Price touches OR nears LOWER BB (0.1% tolerance)
                    # 5. RSI < 35 and Rising
                    # 6. Bullish Pattern OR Extreme RSI (<25) + Green Candle
                    check_long_bb = (curr_low <= lower * 1.001) 
                    check_long_rsi = (curr_rsi < 35) and (curr_rsi > prev_rsi)
                    is_green = (curr_close > curr_open)
                    check_long_pat = (is_hammer or is_bull_engulfing or (curr_rsi < 25 and is_green))
                    
                    # ENTRY SHORT (Relaxed)
                    check_short_bb = (curr_high >= upper * 0.999)
                    check_short_rsi = (curr_rsi > 65) and (curr_rsi < prev_rsi)
                    is_red = (curr_close < curr_open)
                    check_short_pat = (is_shooting_star or is_bear_engulfing or (curr_rsi > 75 and is_red))
                    
                    if check_long_bb and check_long_rsi and check_long_pat: 
                         verdict["direction"] = "LONG"
                         verdict["confidence"] = 0.95
                         verdict["comment"] = "RubberBand V2 LONG: Relaxed Entry (Valid)"
                         
                    elif check_short_bb and check_short_rsi and check_short_pat:
                         verdict["direction"] = "SHORT"
                         verdict["confidence"] = 0.95
                         verdict["comment"] = "RubberBand V2 SHORT: Relaxed Entry (Valid)"
                    else:
                         # Detailed Debug
                         miss = []
                         if not check_long_bb and not check_short_bb: miss.append("BB-Touch")
                         if not check_long_rsi and not check_short_rsi: miss.append("RSI-Trigger")
                         if not check_long_pat and not check_short_pat: miss.append("Candle-Pattern")
                         verdict['comment'] += f" | Waiting for: {','.join(miss)}"

            # --- MANAGING POSITIONS ---
            else:
                entry_price = my_pos.entry_price
                bb_width = upper - lower
                # TP: Basis (SMA20)
                # SL: Entry - (1.5 * Width) for LONG
                
                if is_long:
                     sl_level = entry_price - (1.5 * bb_width)
                     if curr_high >= basis:
                         verdict = {"direction": "EXIT", "confidence": 1.0, "comment": "TP: Median Reached", "source": "MEAN_REVERSION"}
                     elif curr_low <= sl_level:
                         verdict = {"direction": "EXIT", "confidence": 1.0, "comment": "SL: 1.5x BB Width", "source": "MEAN_REVERSION"}
                         
                elif is_short:
                     sl_level = entry_price + (1.5 * bb_width)
                     if curr_low <= basis:
                         verdict = {"direction": "EXIT", "confidence": 1.0, "comment": "TP: Median Reached", "source": "MEAN_REVERSION"}
                     elif curr_high >= sl_level:
                         verdict = {"direction": "EXIT", "confidence": 1.0, "comment": "SL: 1.5x BB Width", "source": "MEAN_REVERSION"}

            # ⚙️ PASS THROUGH SOVEREIGN CONSENSUS

            final_v = await self.can_i_vote(verdict, symbol)

            # 📜 محاكاة ملف السجل (Debug Log sanctuary)
            try:
                base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                log_dir = os.path.join(base_dir, "logs_strategy")
                if not os.path.exists(log_dir):
                    os.makedirs(log_dir)
                    
                debug_log_path = os.path.join(log_dir, f"{self.name}_debug.log")
                with open(debug_log_path, "a", encoding="utf-8") as f:
                    timestamp = datetime.now().strftime('%H:%M:%S')
                    f.write(f"[{timestamp}] {symbol}: Decision={verdict['direction']} | Final={final_v['direction']} | Msg={final_v['comment']}\n")
            except Exception as e:
                self.logger.error(f"Failed to write to sanctuary log: {e}")

            return final_v

        except Exception as e:
            return await self.can_i_vote({'direction': 'WAIT', 'confidence': 0, 'comment': f'Error: {e}'}, symbol)
