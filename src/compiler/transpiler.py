import re
import os
from typing import List, Dict, Any

class ArenascriptTranspiler:
    """
    مترجم Arenascript V6.1.
    يحول كود الاستراتيجيات السيادي إلى كلاسات Python متوافقة مع BaseAgent.
    """
    def __init__(self):
        self.indent = "    "
        self.rules = [
            # 1. التعيين المتجرد (: = -> self.vars)
            (r'(\w+)\s*:=\s*(.*)', r'self.vars["\1"] = \2'),
            
            # 2. المؤشرات التقنية والواجهات المساعدة
            # ta.method(...) -> await self.ta.method(self.get_df(), ...)
            (r'ta\.(\w+)\((.*)\)', r'await self.ta.\1(self.get_df(), \2)'),
            
            # economic.method(...) -> await self.economic.method(...)
            (r'economic\.(\w+)\((.*)\)', r'await self.economic.\1(\2)'),
            
            # market.method(...) -> await self.market.method(...) (Assuming ALL market calls are async)
            (r'market\.(\w+)\((.*)\)', r'await self.market.\1(\2)'),
            
            # history.method(...) -> await self.history.\1(\2)
            (r'history\.(\w+)\((.*)\)', r'await self.history.\1(\2)'),
            
            # audit.method(...) -> await self.audit.method(...)
            (r'audit\.(\w+)\((.*)\)', r'await self.audit.\1(\2)'),
            
            # bank.method(...) -> await self.bank.method(...)
            (r'bank\.(\w+)\((.*)\)', r'await self.bank.\1(\2)'),

            # wave.method(...) -> await self.wave.method(...)
            (r'wave\.(\w+)\((.*)\)', r'await self.wave.\1(\2)'),

            # 3. الذكاء الاصطناعي (Relaxed Regex for multi-line)
            (r'ai\.ask\(', r'await self.ai.ask('),
            (r'ai\.synthesize\(', r'await self.ai.synthesize('),

            # 4. استدعاءات الوكلاء الآخرين
            (r'(chronos|court)\.(\w+)\((.*)\)', r'(await self.ask_agent("\1", "\2", \3))'),

            # 5. الوصول لبيانات السوق
            (r'(\w+)\[(\d+)\]', r'self.get_ohlcv("\1", \2)'),
            
            # 6. الكلمات المحجوزة للبيانات
            (r'\b(open|high|low|close|volume)\b(?!(\[|"))', r'self.get_ohlcv("\1", 0)'),

            # 7. بروتوكول التقاضي السيادي (Veto & Testimony & Intent)
            # 7. بروتوكول التقاضي السيادي (V3 Council)
            (r'verdict\(', r'return self._format_verdict('),
            
            # Legacy Intent (Flagged)
            (r'intent\(', r'# LEGACY: '),
            (r'veto\(', r'# LEGACY VETO: '),
            (r'testimony\(', r'# LEGACY TESTIMONY: '),
            
            # 8. السجلات
            (r'log\((.*)\)', r'self.logger.info(\1)'),

            # 9. العمليات الثلاثية
            (r'if\s+(.*)\s+then\s+(.*)\s+else\s+(.*)', r'if \1: \2\n\t\telse: \3'),
            
            # 10. تجاهل كلمات الإغلاق (end, end if, end loop)
            (r'^\s*end(\s+\w+)?\s*$', r'pass # \g<0>')
        ]

    def transpile(self, strategy_name: str, code: str) -> str:
        """تحويل الكود الخام إلى كلاس بايثون متكامل مع دعم الإزاحة المتداخلة."""
        lines = code.split('\n')
        python_lines = []
        
        # ترويسة الكلاس
        python_lines.append("import asyncio")
        python_lines.append("from src.core.agent import BaseAgent")
        python_lines.append("")
        python_lines.append(f"class Strategy_{strategy_name}(BaseAgent):")
        python_lines.append(f"{self.indent}async def setup(self):")
        python_lines.append(f"{self.indent}{self.indent}self.vars = {{}}")
        
        # استخراج الفريمات المطلوبة
        # البحث عن: Timeframe: 1m, 5m
        timeframes_match = re.search(r'Timeframe:\s*(.*)', code)
        if timeframes_match:
            tf_str = timeframes_match.group(1).strip()
            # تحويل "1m, 5m" -> ["1m", "5m"]
            tfs = [t.strip() for t in tf_str.split(",")]
            python_lines.append(f'{self.indent}{self.indent}self.required_timeframes = {tfs}')
        
        python_lines.append(f"{self.indent}{self.indent}self.logger.info(f'[{strategy_name}] جاهز للمحاكمة (V3 Judge).')")
        python_lines.append(f"{self.indent}{self.indent}# self.subscribe('market.ohlcv', self.on_tick) # V3: Logic moved to get_verdict")
        python_lines.append("")
        python_lines.append(f"{self.indent}async def get_verdict(self, symbol=None):")
        python_lines.append(f"{self.indent}{self.indent}\"\"\"V3 Council Entry Point\"\"\"")
        
        # رصد المتغيرات المعرفة بـ :=
        defined_vars = re.findall(r'(\w+)\s*:=', code)
        
        in_comment_block = False
        
        # ترجمة منطق الاستراتيجية
        for line in lines:
            # تجاهل سطور التعريف الخاصة (مثل Timeframe: و Strategy و Agent)
            stripped_line = line.strip()
            if "Timeframe:" in line or stripped_line.startswith(("Strategy", "Agent", "name", "version", "author", "description")):
                continue
            # 1. حساب الإزاحة الأصلية
            original_indent_len = len(line) - len(line.lstrip())
            # كل 4 مسافات في الأصل تساوي مستوى واحد إضافي في بايثون (بحد أدنى مستويين للـ setup/on_tick)
            current_indent = self.indent * (2 + (original_indent_len // 4))
            
            trimmed = line.strip()
            
            # التعامل مع بداية/نهاية التعليقات متعددة الأسطر
            if trimmed.startswith("/*"):
                in_comment_block = True
            
            if in_comment_block:
                if trimmed.endswith("*/"):
                    in_comment_block = False
                continue

            # تجاهل التعليقات العربية والـ emoji والسطور الفارغة
            if not trimmed or trimmed.startswith("//") or in_comment_block:
                continue
            # إزالة التعليقات من نهاية السطر
            if "//" in trimmed:
                trimmed = trimmed[:trimmed.index("//")].strip()
                
            processed_line = trimmed
            
            # 2. تطبيق القواعد الأساسية
            for pattern, replacement in self.rules:
                processed_line = re.sub(pattern, replacement, processed_line)
            
            for var in defined_vars:
                if f'self.vars["{var}"] =' not in processed_line:
                    # تعديل Regex للسماح بالوصول للخصائص مثل var.property
                    processed_line = re.sub(rf'\b{var}\b(?!["\.])', f'self.vars["{var}"]', processed_line)
                    # دعم الوصول للخصائص في الديكشنري المحول
                    processed_line = re.sub(rf'self\.vars\["{var}"\]\.(\w+)', f'self.vars["{var}"].get("\\1")', processed_line)

            # 3.5. معالجة تحويل الأنواع عند الجمع مع النصوص (Fix TypeError)
            # إذا وجدنا + بين نص ومتغير، نغلف المتغير بـ str()
            if '"' in processed_line or "'" in processed_line:
                processed_line = re.sub(r'(\+\s*)(self\.vars\["[^"]+"\])', r'\1str(\2)', processed_line)
                processed_line = re.sub(r'(self\.vars\["[^"]+"\])(\s*\+)', r'str(\1)\2', processed_line)

            # 4. معالجة الروابط البرمجية (if/else if/elif/then)
            # تحويل "else if" إلى "elif" قبل أي معالجة
            processed_line = processed_line.replace("else if ", "elif ")
            processed_line = processed_line.replace(" then", ":")
            
            if (processed_line.startswith("if ") or processed_line.startswith("elif ") or processed_line.startswith("else")) and not processed_line.endswith(":"):
                processed_line += ":"
            
            # 5. إضافة السطر بالإزاحة الصحيحة
            python_lines.append(f"{current_indent}{processed_line}")

        # الدوال المساعدة للمحكمة السيادية
        python_lines.append("")

        
        python_lines.append("")
        python_lines.append(f"{self.indent}def _format_verdict(self, details):")
        python_lines.append(f"{self.indent}{self.indent}# Helper to normalize verdict")
        python_lines.append(f"{self.indent}{self.indent}return {{")
        python_lines.append(f"{self.indent}{self.indent}{self.indent}'direction': details.get('action', 'WAIT'),")
        python_lines.append(f"{self.indent}{self.indent}{self.indent}'confidence': details.get('confidence', 0),")
        python_lines.append(f"{self.indent}{self.indent}{self.indent}'comment': details.get('basis', '')")
        python_lines.append(f"{self.indent}{self.indent}}}")

        return '\n'.join(python_lines)
