"""Test Match Parser"""
import sys
sys.path.insert(0, '../..')
from src.compiler.match_parser import MatchParser

def test_match():
    parser = MatchParser()
    
    code = """
trend := "BULLISH"

match trend:
    case "BULLISH":
        log("Buying mode")
    case "BEARISH":
        log("Selling mode")
    case _ if rsi > 70:
        log("Overbought fallback")
    case _:
        log("Neutral")
"""

    print("\n--- Testing Match Parser ---")
    processed = parser.parse_matches(code)
    print("Processed Code:")
    print(processed)
    
    if "match self.vars[\"trend\"]:" in processed:
        print("✅ Match statement converted correctly")
    else:
        print("❌ Match statement failed")
        
    if 'case "BULLISH":' in processed:
        print("✅ Case literal passed")
        
    if 'case _ if' in processed: # Guard check
         print("✅ Case guard passed") # Need to check logic

if __name__ == "__main__":
    test_match()
