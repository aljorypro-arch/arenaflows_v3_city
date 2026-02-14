
import pandas as pd
import pandas_ta as ta
import asyncio

async def probe():
    df = pd.DataFrame({
        "open": [1, 2, 3, 4, 5],
        "high": [1.5, 2.5, 3.5, 4.5, 5.5],
        "low": [0.5, 1.5, 2.5, 3.5, 4.5],
        "close": [1, 2, 3, 4, 5]
    })
    print(f"Attributes of df.ta: {[attr for attr in dir(df.ta) if not attr.startswith('_')]}")
    try:
        res = df.ta.tr()
        print("df.ta.tr() works")
    except AttributeError:
        print("df.ta.tr() DOES NOT exist")
        
    try:
        res = df.ta.true_range()
        print("df.ta.true_range() works")
    except AttributeError:
        print("df.ta.true_range() DOES NOT exist")

if __name__ == "__main__":
    asyncio.run(probe())
