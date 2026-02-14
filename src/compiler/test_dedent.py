
import re
import textwrap

code = """
macro check_squeeze(len, mult_bb, mult_kc):
    // BB
    bb_basis := ta.sma(close, len)
    
    // KC
    kc_basis := ta.sma(close, len)
"""

print("--- Testing Original Regex ---")
original_pattern = r'macro\s+(\w+)\((.*?)\):\s*\n((?:    .+\n?)+)'
matches = list(re.finditer(original_pattern, code, re.MULTILINE))
for match in matches:
    print(f"Matched: {match.group(1)}")
    print(f"Body Length: {len(match.group(3))}")

print("\n--- Testing New Regex 3 ---")
# Capture the ENTIRE block by wrapping the repetition in Group 3
new_pattern_3 = r'macro\s+(\w+)\((.*?)\):\s*\n((?:(?:    .*)|(?:[ \t]*)\n)+)'
matches = list(re.finditer(new_pattern_3, code, re.MULTILINE))
for match in matches:
    print(f"Matched: {match.group(1)}")
    print(f"Body:\n{repr(match.group(3))}")
