"""
Enhanced Error Reporter for ArenaScript
نظام تقارير الأخطاء المُحسَّن

التطوير #2 من مشروع تطوير قلب ArenaScript
"""

import re
from typing import List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Error:
    """هيكل الخطأ"""
    line_number: int
    column: int
    error_type: str
    message: str
    code_snippet: str
    suggestion: str = ""
    

class SmartErrorReporter:
    """
    مُبلّغ الأخطاء الذكي (Smart Error Reporter)
    
    يوفر:
    1. رسائل خطأ تفصيلية مع رقم السطر والعمود
    2. عرض الكود المُسبب للخطأ
    3. اقتراحات لحل المشكلة
    4. روابط للتوثيق
    """
    
    def __init__(self):
        # قاموس الاقتراحات الشائعة
        self.suggestions_db = {
            'verdict_keyword_args': {
                'pattern': r'verdict\([^{]',
                'suggestion': 'verdict() يجب أن يستقبل dict. استخدم: verdict({"action": "BUY", "confidence": 0.9})'
            },
            'missing_semicolon': {
                'pattern': r':=\s*$',
                'suggestion': 'التعيين غير مكتمل. تأكد من وجود قيمة بعد :='
            },
            'undefined_function': {
                'pattern': r'(\w+)\.(\w+)\(',
                'suggestion': 'تأكد من أن الدالة موجودة في الوحدة المحددة'
            }
        }
    
    def report(
        self, 
        error_type: str, 
        line_number: int

, 
        line_content: str,
        full_code: str,
        additional_msg: str = ""
    ) -> str:
        """
        إنشاء تقرير خطأ مفصل
        
        Args:
            error_type: نوع الخطأ (SyntaxError, NameError, etc.)
            line_number: رقم السطر
            line_content: محتوى السطر
            full_code: الكود الكامل
            additional_msg: رسالة إضافية
        
        Returns:
            تقرير الخطأ المُنسّق
        """
        # Find column (best guess)
        column = self._find_error_column(line_content, error_type)
        
        # Get code context (3 lines before + after)
        context = self._get_code_context(full_code, line_number)
        
        # Get suggestion
        suggestion = self._get_suggestion(line_content, error_type)
        
        # Build report
        report = self._format_report(
            error_type=error_type,
            line_number=line_number,
            column=column,
            line_content=line_content,
            context=context,
            suggestion=suggestion,
            additional_msg=additional_msg
        )
        
        return report
    
    def _find_error_column(self, line: str, error_type: str) -> int:
        """محاولة تحديد موقع الخطأ في السطر"""
        # Simple heuristics based on error type
        if 'verdict' in error_type.lower():
            match = re.search(r'verdict\(', line)
            return match.start() if match else 0
        
        if 'assignment' in error_type.lower():
            match = re.search(r':=', line)
            return match.start() if match else 0
        
        return 0
    
    def _get_code_context(self, full_code: str, line_number: int, context_lines: int = 3) -> str:
        """الحصول على سياق الكود (قبل وبعد السطر)"""
        lines = full_code.split('\n')
        
        start = max(0, line_number - context_lines - 1)
        end = min(len(lines), line_number + context_lines)
        
        context = []
        for i in range(start, end):
            marker = '→' if i == line_number - 1 else ' '
            context.append(f"{marker} {i+1:3d} | {lines[i]}")
        
        return '\n'.join(context)
    
    def _get_suggestion(self, line: str, error_type: str) -> str:
        """الحصول على اقتراح لحل المشكلة"""
        # Check known patterns
        for key, info in self.suggestions_db.items():
            if re.search(info['pattern'], line):
                return info['suggestion']
        
        # Generic suggestions based on error type
        if 'syntax' in error_type.lower():
            return "تحقق من syntax الكود. تأكد من استخدام := للتعيين و if/then/else للشروط"
        
        if 'name' in error_type.lower():
            return "المتغير غير معرّف. تأكد من تعريفه قبل الاستخدام باستخدام :="
        
        return "راجع التوثيق على: https://docs.arenaflows.ai"
    
    def _format_report(
        self,
        error_type: str,
        line_number: int,
        column: int,
        line_content: str,
        context: str,
        suggestion: str,
        additional_msg: str
    ) -> str:
        """تنسيق التقرير النهائي"""
        
        # Build pointer to error column
        pointer = ' ' * (column + 7) + '^'  # 7 = "   | " spacing
        
        report = f"""
{'='*60}
❌ ArenaScript Error
{'='*60}

Error Type: {error_type}
Location: Line {line_number}, Column {column}

{context}
{pointer}

{error_type}: {additional_msg if additional_msg else 'Syntax error detected'}

💡 Suggestion:
{suggestion}

📚 Documentation:
https://docs.arenaflows.ai/errors/{error_type.lower().replace(' ', '-')}

{'='*60}
"""
        return report


# Singleton instance
_error_reporter = None

def get_error_reporter() -> SmartErrorReporter:
    """Get singleton error reporter instance"""
    global _error_reporter
    if _error_reporter is None:
        _error_reporter = SmartErrorReporter()
    return _error_reporter


def report_error(error_type: str, line_number: int, line_content: str, full_code: str, msg: str = "") -> str:
    """Convenience function to report an error"""
    reporter = get_error_reporter()
    return reporter.report(error_type, line_number, line_content, full_code, msg)
