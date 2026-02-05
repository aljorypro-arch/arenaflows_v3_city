# ==============================================================================
# 📚 SwingMACD Sovereign - Advanced Usage Examples
# ==============================================================================
"""
This file contains advanced usage examples for SwingMACD_Sovereign.
Each example demonstrates a different use case and best practices.
"""

import pandas as pd
import numpy as np
from SwingMACD_Sovereign import SwingMACD_Sovereign
from datetime import datetime, timedelta


# ==============================================================================
# EXAMPLE 1: Basic MACD Crossover Strategy
# ==============================================================================

def example_1_basic_crossover():
    """
    Simple MACD crossover strategy with confidence filtering.
    
    Entry Rules:
    - Buy: MACD crosses above Signal with confidence > 0.6
    - Sell: MACD crosses below Signal with confidence > 0.6
    """
    print("=" * 80)
    print("EXAMPLE 1: Basic MACD Crossover Strategy")
    print("=" * 80)
    
    # Generate sample data
    df = generate_sample_data(1000)
    
    # Initialize Sovereign
    sovereign = SwingMACD_Sovereign()
    results = sovereign.calculate(df)
    
    # Detect crossovers
    signals = []
    for i in range(1, len(results)):
        prev = results[i-1]
        curr = results[i]
        
        # Get confidence (default to 0.5 if not available)
        confidence = curr.get('market_state', {}).get('confidence', 0.5)
        
        # Bullish Crossover
        if prev['macd'] <= prev['signal'] and curr['macd'] > curr['signal']:
            if confidence > 0.6:
                signals.append({
                    'index': i,
                    'timestamp': curr['timestamp'],
                    'type': 'BUY',
                    'price': curr['close'],
                    'macd': curr['macd'],
                    'signal': curr['signal'],
                    'confidence': confidence
                })
        
        # Bearish Crossover
        elif prev['macd'] >= prev['signal'] and curr['macd'] < curr['signal']:
            if confidence > 0.6:
                signals.append({
                    'index': i,
                    'timestamp': curr['timestamp'],
                    'type': 'SELL',
                    'price': curr['close'],
                    'macd': curr['macd'],
                    'signal': curr['signal'],
                    'confidence': confidence
                })
    
    # Print results
    print(f"\nTotal Signals: {len(signals)}")
    print(f"Buy Signals: {sum(1 for s in signals if s['type'] == 'BUY')}")
    print(f"Sell Signals: {sum(1 for s in signals if s['type'] == 'SELL')}")
    
    if signals:
        print(f"\nFirst 3 Signals:")
        for sig in signals[:3]:
            print(f"  {sig['type']}: Price={sig['price']:.2f}, Confidence={sig['confidence']:.2f}")
    
    print("\n" + "=" * 80 + "\n")
    return signals


# ==============================================================================
# EXAMPLE 2: Divergence-Based Strategy
# ==============================================================================

def example_2_divergence_strategy():
    """
    Advanced strategy using divergence detection.
    
    Entry Rules:
    - Buy: Regular Bullish Divergence with confidence > 0.7
    - Sell: Regular Bearish Divergence with confidence > 0.7
    - Avoid: Hidden divergences (continuation signals)
    """
    print("=" * 80)
    print("EXAMPLE 2: Divergence-Based Strategy")
    print("=" * 80)
    
    df = generate_sample_data(2000)
    
    sovereign = SwingMACD_Sovereign()
    results = sovereign.calculate(
        df,
        output_format='dataclass',
        include_divergence=True
    )
    
    # Filter high-confidence divergences
    high_conf_divs = [
        div for div in results['divergences']
        if div.confidence > 0.7 and 'REGULAR' in div.divergence_type
    ]
    
    # Generate signals
    signals = []
    for div in high_conf_divs:
        if div.divergence_type == 'REGULAR_BULLISH':
            signals.append({
                'type': 'BUY',
                'timestamp': div.swing_2.timestamp,
                'price': div.swing_2.price,
                'confidence': div.confidence,
                'reason': div.description
            })
        elif div.divergence_type == 'REGULAR_BEARISH':
            signals.append({
                'type': 'SELL',
                'timestamp': div.swing_2.timestamp,
                'price': div.swing_2.price,
                'confidence': div.confidence,
                'reason': div.description
            })
    
    # Print results
    print(f"\nTotal Divergences Detected: {len(results['divergences'])}")
    print(f"High-Confidence Divergences: {len(high_conf_divs)}")
    print(f"Trading Signals Generated: {len(signals)}")
    
    if signals:
        print(f"\nFirst 3 Signals:")
        for sig in signals[:3]:
            print(f"  {sig['type']}: Confidence={sig['confidence']:.2f}")
            print(f"    Reason: {sig['reason']}")
    
    print("\n" + "=" * 80 + "\n")
    return signals


# ==============================================================================
# EXAMPLE 3: Trap Detection Strategy (Short Selling)
# ==============================================================================

def example_3_trap_detection():
    """
    Strategy focused on detecting dead bounces (traps) for short selling.
    
    Entry Rules:
    - Short: Dead bounce detected (trap_score > 0.7)
    - Exit: When price recovers above 50% retracement
    """
    print("=" * 80)
    print("EXAMPLE 3: Trap Detection Strategy (Short Selling)")
    print("=" * 80)
    
    df = generate_sample_data(1500)
    
    sovereign = SwingMACD_Sovereign()
    results = sovereign.calculate(
        df,
        output_format='dataclass',
        include_waves=True
    )
    
    # Find trap candidates
    traps = [
        wave for wave in results['waves']
        if wave.is_trap_candidate and wave.trap_score > 0.7
    ]
    
    # Generate short signals
    signals = []
    for trap in traps:
        signals.append({
            'type': 'SHORT',
            'timestamp': trap.end_time,
            'entry_price': trap.price_end,
            'trap_score': trap.trap_score,
            'retracement': trap.retracement_ratio,
            'stop_loss': trap.price_peak * 1.02,  # 2% above bounce peak
            'take_profit': trap.price_peak * 0.95  # 5% below bounce peak
        })
    
    # Print results
    print(f"\nTotal Waves Analyzed: {len(results['waves'])}")
    print(f"Trap Candidates Found: {len(traps)}")
    print(f"Short Signals Generated: {len(signals)}")
    
    if signals:
        print(f"\nFirst 3 Short Opportunities:")
        for sig in signals[:3]:
            print(f"  Entry: {sig['entry_price']:.2f}")
            print(f"  Trap Score: {sig['trap_score']:.2f}")
            print(f"  Retracement: {sig['retracement']:.1%}")
            print(f"  Stop Loss: {sig['stop_loss']:.2f}")
            print(f"  Take Profit: {sig['take_profit']:.2f}")
            print()
    
    print("=" * 80 + "\n")
    return signals


# ==============================================================================
# EXAMPLE 4: Multi-Timeframe Analysis
# ==============================================================================

def example_4_multi_timeframe():
    """
    Analyze multiple timeframes for confluence.
    
    Strategy:
    - Use 5m for entry timing
    - Use 15m for trend confirmation
    - Use 1h for overall direction
    """
    print("=" * 80)
    print("EXAMPLE 4: Multi-Timeframe Analysis")
    print("=" * 80)
    
    # Simulate different timeframes
    df_5m = generate_sample_data(500, freq='5min')
    df_15m = generate_sample_data(200, freq='15min')
    df_1h = generate_sample_data(100, freq='1h')
    
    sovereign = SwingMACD_Sovereign()
    
    # Analyze each timeframe
    results_5m = sovereign.calculate(df_5m)
    results_15m = sovereign.calculate(df_15m)
    results_1h = sovereign.calculate(df_1h)
    
    # Get latest market state from each timeframe
    state_5m = results_5m[-1].get('market_state', {})
    state_15m = results_15m[-1].get('market_state', {})
    state_1h = results_1h[-1].get('market_state', {})
    
    # Check for confluence
    all_bullish = all([
        state_5m.get('trend') == 'BULLISH',
        state_15m.get('trend') == 'BULLISH',
        state_1h.get('trend') == 'BULLISH'
    ])
    
    all_bearish = all([
        state_5m.get('trend') == 'BEARISH',
        state_15m.get('trend') == 'BEARISH',
        state_1h.get('trend') == 'BEARISH'
    ])
    
    # Print analysis
    print("\nTimeframe Analysis:")
    print(f"  5m:  Trend={state_5m.get('trend', 'N/A')}, Confidence={state_5m.get('confidence', 0):.2f}")
    print(f"  15m: Trend={state_15m.get('trend', 'N/A')}, Confidence={state_15m.get('confidence', 0):.2f}")
    print(f"  1h:  Trend={state_1h.get('trend', 'N/A')}, Confidence={state_1h.get('confidence', 0):.2f}")
    
    print("\nConfluence Analysis:")
    if all_bullish:
        print("  ✅ STRONG BUY SIGNAL - All timeframes bullish")
    elif all_bearish:
        print("  ✅ STRONG SELL SIGNAL - All timeframes bearish")
    else:
        print("  ⚠️ NO CONFLUENCE - Mixed signals across timeframes")
    
    print("\n" + "=" * 80 + "\n")


# ==============================================================================
# EXAMPLE 5: Risk Management Integration
# ==============================================================================

def example_5_risk_management():
    """
    Integrate Sovereign with risk management rules.
    
    Rules:
    - Position size based on confidence
    - Dynamic stop-loss based on swing points
    - Take-profit at next swing level
    """
    print("=" * 80)
    print("EXAMPLE 5: Risk Management Integration")
    print("=" * 80)
    
    df = generate_sample_data(1000)
    
    sovereign = SwingMACD_Sovereign()
    results = sovereign.calculate(df)
    
    # Get last candle
    last = results[-1]
    market_state = last.get('market_state', {})
    
    # Find recent swings for stop-loss/take-profit
    recent_swings = [r for r in results[-50:] if r['swing_type']]
    
    if market_state.get('trend') == 'BULLISH' and market_state.get('confidence', 0) > 0.7:
        # Find last low swing for stop-loss
        low_swings = [s for s in recent_swings if s['swing_type'] == 'Low Swing']
        high_swings = [s for s in recent_swings if s['swing_type'] == 'High Swing']
        
        if low_swings and high_swings:
            stop_loss = low_swings[-1]['price_at_swing']
            take_profit = high_swings[-1]['price_at_swing'] * 1.02  # 2% above last high
            
            # Calculate position size based on confidence
            base_position = 1000  # Base position in USD
            confidence_multiplier = market_state['confidence']
            position_size = base_position * confidence_multiplier
            
            # Calculate risk/reward
            entry_price = last['close']
            risk = entry_price - stop_loss
            reward = take_profit - entry_price
            risk_reward_ratio = reward / risk if risk > 0 else 0
            
            print("\n📊 Trade Setup (LONG):")
            print(f"  Entry Price: ${entry_price:.2f}")
            print(f"  Stop Loss: ${stop_loss:.2f} ({(risk/entry_price)*100:.1f}%)")
            print(f"  Take Profit: ${take_profit:.2f} ({(reward/entry_price)*100:.1f}%)")
            print(f"  Risk/Reward: 1:{risk_reward_ratio:.2f}")
            print(f"\n💰 Position Sizing:")
            print(f"  Confidence: {market_state['confidence']:.2f}")
            print(f"  Position Size: ${position_size:.2f}")
            print(f"  Risk Amount: ${(position_size * risk / entry_price):.2f}")
    
    print("\n" + "=" * 80 + "\n")


# ==============================================================================
# EXAMPLE 6: Backtesting Framework
# ==============================================================================

def example_6_backtesting():
    """
    Simple backtesting framework using Sovereign.
    
    Tests a basic MACD crossover strategy with confidence filtering.
    """
    print("=" * 80)
    print("EXAMPLE 6: Backtesting Framework")
    print("=" * 80)
    
    df = generate_sample_data(2000)
    
    sovereign = SwingMACD_Sovereign()
    results = sovereign.calculate(df)
    
    # Backtest parameters
    initial_capital = 10000
    capital = initial_capital
    position = None
    trades = []
    
    # Run backtest
    for i in range(1, len(results)):
        prev = results[i-1]
        curr = results[i]
        
        confidence = curr.get('market_state', {}).get('confidence', 0.5)
        
        # Entry logic
        if position is None and confidence > 0.7:
            # Bullish crossover
            if prev['macd'] <= prev['signal'] and curr['macd'] > curr['signal']:
                position = {
                    'type': 'LONG',
                    'entry_price': curr['close'],
                    'entry_index': i,
                    'confidence': confidence
                }
            # Bearish crossover
            elif prev['macd'] >= prev['signal'] and curr['macd'] < curr['signal']:
                position = {
                    'type': 'SHORT',
                    'entry_price': curr['close'],
                    'entry_index': i,
                    'confidence': confidence
                }
        
        # Exit logic
        elif position is not None:
            exit_signal = False
            
            if position['type'] == 'LONG':
                # Exit on bearish crossover
                if prev['macd'] >= prev['signal'] and curr['macd'] < curr['signal']:
                    exit_signal = True
            else:  # SHORT
                # Exit on bullish crossover
                if prev['macd'] <= prev['signal'] and curr['macd'] > curr['signal']:
                    exit_signal = True
            
            if exit_signal:
                # Calculate P&L
                if position['type'] == 'LONG':
                    pnl = (curr['close'] - position['entry_price']) / position['entry_price']
                else:
                    pnl = (position['entry_price'] - curr['close']) / position['entry_price']
                
                capital *= (1 + pnl)
                
                trades.append({
                    'type': position['type'],
                    'entry_price': position['entry_price'],
                    'exit_price': curr['close'],
                    'pnl_pct': pnl * 100,
                    'confidence': position['confidence']
                })
                
                position = None
    
    # Calculate statistics
    total_trades = len(trades)
    winning_trades = sum(1 for t in trades if t['pnl_pct'] > 0)
    losing_trades = sum(1 for t in trades if t['pnl_pct'] < 0)
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    total_return = ((capital - initial_capital) / initial_capital) * 100
    avg_win = np.mean([t['pnl_pct'] for t in trades if t['pnl_pct'] > 0]) if winning_trades > 0 else 0
    avg_loss = np.mean([t['pnl_pct'] for t in trades if t['pnl_pct'] < 0]) if losing_trades > 0 else 0
    
    # Print results
    print(f"\n📈 Backtest Results:")
    print(f"  Initial Capital: ${initial_capital:,.2f}")
    print(f"  Final Capital: ${capital:,.2f}")
    print(f"  Total Return: {total_return:.2f}%")
    print(f"\n📊 Trade Statistics:")
    print(f"  Total Trades: {total_trades}")
    print(f"  Winning Trades: {winning_trades}")
    print(f"  Losing Trades: {losing_trades}")
    print(f"  Win Rate: {win_rate:.1f}%")
    print(f"  Average Win: {avg_win:.2f}%")
    print(f"  Average Loss: {avg_loss:.2f}%")
    
    if total_trades > 0:
        print(f"\n🎯 Sample Trades:")
        for trade in trades[:5]:
            print(f"  {trade['type']}: {trade['pnl_pct']:+.2f}% (Confidence: {trade['confidence']:.2f})")
    
    print("\n" + "=" * 80 + "\n")


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def generate_sample_data(num_candles: int, freq: str = '5min') -> pd.DataFrame:
    """Generate realistic sample OHLCV data for testing"""
    np.random.seed(42)
    
    base_price = 50000
    trend = np.linspace(0, 5000, num_candles)
    noise = np.random.randn(num_candles) * 500
    
    close = base_price + trend + noise
    high = close + np.abs(np.random.randn(num_candles) * 200)
    low = close - np.abs(np.random.randn(num_candles) * 200)
    volume = np.random.randint(100, 1000, num_candles)
    
    df = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=num_candles, freq=freq),
        'close': close,
        'high': high,
        'low': low,
        'volume': volume
    })
    
    return df


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

def main():
    """Run all examples"""
    print("\n")
    print("👑" * 40)
    print("   SWINGMACD SOVEREIGN - ADVANCED USAGE EXAMPLES")
    print("👑" * 40)
    print("\n")
    
    # Run examples
    example_1_basic_crossover()
    example_2_divergence_strategy()
    example_3_trap_detection()
    example_4_multi_timeframe()
    example_5_risk_management()
    example_6_backtesting()
    
    print("=" * 80)
    print("✅ ALL EXAMPLES COMPLETED")
    print("=" * 80)
    print("\n")


if __name__ == "__main__":
    main()
