
import sqlite3
import pandas as pd
import os
import asyncio
from datetime import datetime
import httpx
import sys

db_path = r"d:\SovereignCanvas\arenaflows_v2_city\data\court_live\sovereign_court.db"

async def fetch_price_from_binance(symbol: str, timestamp_str: str):
    """جلب السعر التاريخي من بينانس لشمعة واحدة."""
    try:
        # تحويل الوقت إلى ميلي ثانية
        # timestamp_str format: "2026-02-09 23:36" or "2026-02-09T23:36:..."
        dt = datetime.fromisoformat(timestamp_str.replace(" ", "T"))
        ts_ms = int(dt.timestamp() * 1000)
        
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol.upper()}&interval=1m&startTime={ts_ms}&limit=1"
        
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=10.0)
            if resp.status_code == 200:
                klines = resp.json()
                if klines:
                    # k[4] is the close price
                    return float(klines[0][4])
    except Exception as e:
        pass
    return None

async def repair_history():
    if not os.path.exists(db_path):
        print("❌ Database not found.")
        return

    print("⚖️ [REPARATION DECREE] Starting forensic repair of court history...")
    
    try:
        # استخدام timeout أكبر للتعامل مع انشغال قاعدة البيانات
        conn = sqlite3.connect(db_path, timeout=60)
        cursor = conn.cursor()
        
        # 1. جلب السجلات المصابة مع رمز العملة (Symbol)
        query = """
        SELECT v.id, s.symbol, v.timestamp 
        FROM votes v
        JOIN sessions s ON v.session_id = s.id OR v.timestamp = s.timestamp
        WHERE v.entry_price <= 0 AND v.direction != 'WAIT'
        """
        cursor.execute(query)
        corrupted_records = list(set(cursor.fetchall())) # Remove duplicates
        
        if not corrupted_records:
            print("✅ No corrupted records found (entry_price <= 0).")
            conn.close()
            return
            
        print(f"🕵️‍♂️ Found {len(corrupted_records)} unique corrupted records. Initiating global repair...")
        
        repaired_count = 0
        failed_count = 0
        
        # Batch processing to avoid overwhelming Binance
        batch_size = 20
        total_batches = (len(corrupted_records) + batch_size - 1) // batch_size
        
        for i in range(0, len(corrupted_records), batch_size):
            batch = corrupted_records[i:i+batch_size]
            current_batch_num = (i // batch_size) + 1
            print(f"📦 Processing Batch {current_batch_num}/{total_batches}...")
            
            tasks = []
            for vid, symbol, ts in batch:
                tasks.append(fetch_price_from_binance(symbol, ts))
            
            prices = await asyncio.gather(*tasks)
            
            for (vid, symbol, ts), price in zip(batch, prices):
                if price and price > 0:
                    try:
                        cursor.execute("UPDATE votes SET entry_price = ? WHERE id = ?", (price, vid))
                        repaired_count += 1
                    except sqlite3.OperationalError as e:
                        if "locked" in str(e).lower():
                            print("⚠️ Database is locked. Waiting 5s and retrying...")
                            await asyncio.sleep(5)
                            cursor.execute("UPDATE votes SET entry_price = ? WHERE id = ?", (price, vid))
                            repaired_count += 1
                        else:
                            raise e
                else:
                    failed_count += 1
            
            conn.commit()
            print(f"🛠️ Subtotal: {repaired_count} repaired, {failed_count} skipped.")
            await asyncio.sleep(1.0) # حماية من الـ Rate Limit
                
        conn.close()
        print(f"✅ Forensic Reparation Complete!")
        print(f"📊 Summary: Repaired: {repaired_count} | Failed: {failed_count}")
        
    except Exception as e:
        print(f"❌ Critical Error during reparation: {e}")

if __name__ == "__main__":
    asyncio.run(repair_history())
