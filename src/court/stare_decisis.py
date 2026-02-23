import json
import hashlib
import os
import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger("ArenaFlows.Court.StareDecisis")

class StareDecisis:
    """
    📜 السابقة القضائية (Stare Decisis)
    نظام ذاكرة المحكمة اليافعة.
    الهدف: عدم تكرار نفس السؤال على الذكاء الاصطناعي إذا كانت الحالة مكررة.
    """
    
    DB_PATH = "data/court/stare_decisis.json"
    
    _cache: Dict[str, Dict[str, Any]] = {}
    _loaded = False

    @classmethod
    def load_db(cls):
        """تحميل قاعدة البيانات من القرص."""
        if cls._loaded: return
        
        if os.path.exists(cls.DB_PATH):
            try:
                with open(cls.DB_PATH, "r", encoding="utf-8") as f:
                    cls._cache = json.load(f)
                logger.info(f"📜 تم تحميل {len(cls._cache)} سابقة قضائية.")
            except Exception as e:
                logger.error(f"❌ خطأ في تحميل السوابق: {e}")
                cls._cache = {}
        
        # التأكد من وجود المجلد
        os.makedirs(os.path.dirname(cls.DB_PATH), exist_ok=True)
        cls._loaded = True

    @classmethod
    def save_db(cls):
        """حفظ قاعدة البيانات (يجب استدعاؤها دورياً)."""
        try:
            with open(cls.DB_PATH, "w", encoding="utf-8") as f:
                json.dump(cls._cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"❌ فشل حفظ السوابق: {e}")

    @classmethod
    def generate_hash(cls, prompt: str, context: Optional[Dict[str, Any]]) -> str:
        """
        توليد "بصمة الحالة" (Case Fingerprint).
        """
        # تجهيز النص الأساسي للهاش (ضمان أنه نص)
        core_str = str(prompt).strip().lower()
        
        if context and isinstance(context, dict):
            # 1. RSI Bucket (Safe cast)
            if 'rsi' in context:
                try:
                    rsi = float(context['rsi'])
                    rsi_bucket = int(rsi // 5) * 5
                    core_str += f"|rsi:{rsi_bucket}"
                except: pass
            
            # 2. Trend (Safe cast)
            if 'trend' in context:
                core_str += "|trend:" + str(context['trend'])
                
            # 3. Volatility (Safe cast)
            if 'volatility' in context:
                core_str += "|vol:" + str(context['volatility'])

        # توليد الهاش البرمجي
        return hashlib.md5(core_str.encode("utf-8")).hexdigest()

    @classmethod
    def consult(cls, prompt: str, context: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        البحث عن سابقة قضائية تطابق الحالة الحالية.
        """
        if not cls._loaded: cls.load_db()
        
        case_hash = cls.generate_hash(prompt, context)
        
        if case_hash in cls._cache:
            record = cls._cache[case_hash]
            log_msg = f"🔍 تم العثور على سابقة قضائية! الهاش: {case_hash[:8]} -> الحكم: {record['verdict']}"
            if record.get('outcome') == 'SUCCESS':
                log_msg += " (ناجحة ✅)"
            elif record.get('outcome') == 'FAILURE':
                log_msg += " (فاشلة ❌)"
            
            logger.info(log_msg)
            return record
            
        return None

    @classmethod
    def record_verdict(cls, prompt: str, context: Optional[Dict[str, Any]], verdict_data: Any):
        """تسجيل حكم جديد ليكون سابقة للمستقبل."""
        if not cls._loaded: cls.load_db()
        
        case_hash = cls.generate_hash(prompt, context)
        
        # تحويل verdict_data إلى Dictionary إذا كان كائناً
        if hasattr(verdict_data, "__dict__"):
            v_dict = verdict_data.__dict__
        elif isinstance(verdict_data, dict):
            v_dict = verdict_data
        else:
            v_dict = {"verdict": str(verdict_data)}

        cls._cache[case_hash] = {
            "verdict": v_dict.get("verdict", "WAIT"),
            "reasoning": v_dict.get("reasoning", ""),
            "evidence": v_dict.get("evidence", ""),
            "timestamp": datetime.now().isoformat(),
            "outcome": "UNKNOWN" # سيتم تحديثه لاحقاً
        }
        
        cls.save_db()
