import json
import os
from datetime import datetime

def log_event(event):
    """تسجيل الحدث في ملف سجل سريع"""
    log_path = "events.log"
    timestamp = datetime.utcnow().isoformat()
    log_entry = f"[{timestamp}] {json.dumps(event)}\n"
    
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(log_entry)
    
    print(f"📝 Event Logged: {event['type']} | {event['change_percent']}%")
