import os
import sys
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from typing import List, Dict

# Add parent to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.insert(0, project_root)

from lab.SwingMACD_Sovereign import SwingMACD_Sovereign


def generate_test_data(num_candles=500) -> pd.DataFrame:
    """Generate realistic test data with trends and swings"""
    np.random.seed(42)
    
    base_price = 50000
    data = {
        'timestamp': [datetime.now() + timedelta(minutes=i) for i in range(num_candles)],
        'price': [base_price + (i * 10 - num_candles // 2 * 50) for i in range(num_candles)]
    }
    
    df = pd.DataFrame(data)
    df['macd'] = np.random.normal(0, 0.1, size=num_candles).cumsum()
    df['signal'] = np.random.normal(0, 0.1, size=num_candles).cumsum()
    df['histogram'] = df['macd'] - df['signal']
    df['color'] = ['green' if h > 0 else 'red' for h in df['histogram']]
    
    return df


def run_forensic(context: dict) -> dict:
    mode = context.get('mode', 'FULL_RECONSTRUCTION')
    
    # Initialize SwingMACD
    swingmacd = SwingMACD_Sovereign()
    candles = generate_test_data(500)
    
    # Perform full reconstruction if no specific mode is provided
    if mode == 'FULL_RECONSTRUCTION':
        results = {
            'candles': candles.to_dict('records'),
            'crossover': None,
            'divergences': [],
            'waves': [],
            'market_context': None
        }
        
        # Detect crossover
        last_candle = candles.iloc[-1]
        prev_candle = candles.iloc[-2]
        
        if (prev_candle['macd'] <= prev_candle['signal']) and (last_candle['macd'] > last_candle['signal']):
            results['crossover'] = "BULLISH"
        elif (prev_candle['macd'] >= prev_candle['signal']) and (last_candle['macd'] < last_candle['signal']):
            results['crossover'] = "BEARISH"
        
        # Detect divergences
        bullish_divs = [div for div in swingmacd.divergences if 'BULLISH' in div.divergence_type and div.confidence > 0.7]
        bearish_divs = [div for div in swingmacd.divergences if 'BEARISH' in div.divergence_type and div.confidence > 0.7]
        
        results['divergences'] = bullish_divs + bearish_divs
        
        # Detect waves
        waves = swingmacd.waves
        last_wave = waves[-1] if waves else None
        
        results['waves'] = [wave.to_dict() for wave in waves]
        results['market_context'] = {
            'trend': swingmacd.trend,
            'wave': swingmacd.current_wave,
            'momentum': swingmacd.momentum,
            'market_intent': swingmacd.market_intent,
            'confidence': swingmacd.confidence,
            'reliability': swingmacd.reliability
        }
        
    # Simulate judge decision logic
    decision = "WAIT"
    confidence = 0
    reasons = []
    
    if results['crossover'] == "BULLISH":
        reasons.append("Bullish Crossover")
        confidence += 30
        
        bullish_divs = [d for d in results['divergences'] if 'BULLISH' in d.divergence_type and d.confidence > 0.7]
        if bullish_divs:
            reasons.append(f"Bullish Divergence (conf={bullish_divs[-1].confidence:.2f})")
            confidence += 30
        
        if results['waves'] and any(wave.wave_type == 'IMPULSE' for wave in results['waves']):
            reasons.append("Impulse Wave")
            confidence += 20
        
        if results['waves'] and any(wave.is_trap_candidate and wave.trap_score > 0.7 for wave in results['waves']):
            reasons.append("⚠️ TRAP DETECTED - Entry Rejected")
            confidence = 0
        
        if confidence >= 60:
            decision = "LONG"
    
    elif results['crossover'] == "BEARISH":
        reasons.append("Bearish Crossover")
        confidence += 30
        
        bearish_divs = [d for d in results['divergences'] if 'BEARISH' in d.divergence_type and d.confidence > 0.7]
        if bearish_divs:
            reasons.append(f"Bearish Divergence (conf={bearish_divs[-1].confidence:.2f})")
            confidence += 30
        
        if results['waves'] and any(wave.wave_type == 'CORRECTION' for wave in results['waves']):
            reasons.append("Correction Wave")
            confidence += 20
        
        if results['waves'] and any(wave.is_trap_candidate and wave.trap_score > 0.7 for wave in results['waves']):
            reasons.append("⚠️ TRAP DETECTED - Entry Rejected")
            confidence = 0
        
        if confidence >= 60:
            decision = "SHORT"
    
    return {
        'decision': decision,
        'confidence': confidence,
        'reasons': '+'.join(reasons) if reasons else 'No strong signals'
    }

if __name__ == "__main__":
    context = {'mode': 'FULL_RECONSTRUCTION'}
    result = run_forensic(context)
    print(result)