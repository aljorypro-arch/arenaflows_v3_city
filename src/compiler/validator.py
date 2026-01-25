import re
from typing import List, Tuple

class ArenaScriptValidator:
    """
    المدقق السيادي لكود ArenaScript.
    يفحص الكود بحثاً عن أخطاء شائعة قبل السماح بالترجمة.
    """
    def __init__(self):
        self.errors = []
        self.warnings = []
        
        # الكلمات المحجوزة والدوال المعروفة
        self.known_functions = {
            "ta": ["rsi", "ema", "sma", "atr", "macd", "bollinger", "crossover", "crossunder", "vol_sma", "highest", "lowest", "stdev", "ha_close", "ha_open", "trend", "macd_line"],
            "chronos": ["is_active", "is_gold_window"],
            "court": ["get_testimony"],
            "ai": ["ask", "synthesize"],
            "wave": ["bias", "mss", "fvg", "order_block", "ote", "detect_weakness", "get_bias", "get_confidence", "get_wave_count"],
            "global": ["intent", "verdict"]
        }
        
    def validate(self, code: str) -> Tuple[bool, List[str]]:
        """
        فحص الكود.
        يعيد (True/False) وقائمة بالأخطاء.
        """
        self.errors = []
        lines = code.split('\n')
        
        has_strategy_def = False
        has_timeframe = False
        
        defined_vars = set()
        
        for i, line in enumerate(lines):
            line_num = i + 1
            content = line.strip()
            
            if not content or content.startswith("//"):
                continue
                
            # 1. التحقق من تعريف الاستراتيجية
            if content.startswith("Strategy"):
                has_strategy_def = True
                # No continue, check other patterns if any
                
            # 2. التحقق من الفريمات
            if content.startswith("Timeframe:"):
                has_timeframe = True
                # التحقق من صحة الفريمات
                tf_part = content.replace("Timeframe:", "").strip()
                if not tf_part:
                    self.errors.append(f"Line {line_num}: Empty Timeframe definition.")
                continue
                
            # 3. التحقق من التعيين (Assign)
            assign_match = re.match(r'(\w+)\s*:=', content)
            if assign_match:
                var_name = assign_match.group(1)
                defined_vars.add(var_name)
                # لا نحتاج لفحص الطرف الأيمن بتعمق الآن
                continue
                
            # 4. التحقق من استخدام المتغيرات
            # نبحث عن أي كلمة ليست محجوزة وليست دالة
            words = re.findall(r'\b[a-zA-Z_]\w*\b', content)
            for w in words:
                if w in ["if", "then", "else", "elif", "and", "or", "not", "intent", "verdict", "close", "open", "high", "low", "volume", "wave"]:
                    continue
                if w in self.known_functions: # ta, chronos, etc
                    continue
                if w in defined_vars:
                    continue
                # هل هي استدعاء دالة؟ ta.rsi
                if f"ta.{w}" in content: # w here would be rsi, captured by regex? No, regex captures words separately.
                    pass 
                
                # فحص بسيط جداً: إذا كانت الكمة موجودة في السطر وليست معرفة وليست كلمة مفتاحية
                # هذا الجزء معقد قليلاً بالريجيكس البسيط، لذا سنركز على الأخطاء الهيكلية الأهم حالياً.
                
            # 5. التحقق من استدعاء الدوال المعروفة
            if "ta." in content:
                # استخراج اسم الدالة بعد ta.
                func_match = re.search(r'ta\.(\w+)', content)
                if func_match:
                    func_name = func_match.group(1)
                    if func_name not in self.known_functions["ta"]:
                        self.errors.append(f"Line {line_num}: Unknown indicator function 'ta.{func_name}'.")

        if not has_strategy_def:
            self.errors.append("Missing 'Strategy \"Name\"' definition at the beginning.")
            
        if not has_timeframe:
            self.warnings.append("Missing 'Timeframe:' definition. Will default to [1m].")
            
        return len(self.errors) == 0, self.errors
