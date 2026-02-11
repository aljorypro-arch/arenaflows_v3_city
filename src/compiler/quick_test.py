from pattern_engine import SmartPatternEngine

engine = SmartPatternEngine()
result, error = engine.process_line('rsi_val := ta.rsi(close, 14)', {'defined_vars': set()})
print(f'Result: [{result}]')
print(f'Error: [{error}]')
