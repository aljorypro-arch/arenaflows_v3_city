"""
Function Parser for ArenaScript
محلل الدوال (Functions Support)

التطوير #5 من مشروع تطوير قلب ArenaScript
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Function:
    """تمثيل دالة ArenaScript"""
    name: str
    params: List[str]
    body: str  # Body as raw ArenaScript code
    
    def __repr__(self):
        return f"Function({self.name}, params={self.params})"


class FunctionParser:
    """
    محلل الدوال (Function Parser)
    
    يدعم تعريف functions داخل ArenaScript واستخدامها
    """
    
    def __init__(self):
        self.functions: Dict[str, Function] = {}
    
    def parse_functions(self, code: str) -> Tuple[Dict[str, Function], str]:
        """
        استخراج function definitions من الكود
        
        Args:
            code: الكود الأصلي
        
        Returns:
            (functions_dict, code_without_functions)
        """
        functions = {}
        
        # Pattern: function name(param1, param2):
        #              body line 1
        #              body line 2
        # Support blank lines inside body (4 spaces or empty)
        pattern = r'function\s+(\w+)\((.*?)\):\s*\n((?:(?:    .*)|(?:[ \t]*)\n)+)'
        
        matches = list(re.finditer(pattern, code, re.MULTILINE))
        
        for match in matches:
            func_name = match.group(1)
            params_str = match.group(2).strip()
            body = match.group(3)
            
            # Parse parameters
            params = [p.strip() for p in params_str.split(',')] if params_str else []
            
            # Store function
            func = Function(name=func_name, params=params, body=body)
            functions[func_name] = func
            self.functions[func_name] = func
        
        # Remove function definitions from code
        code_clean = re.sub(pattern, '', code, flags=re.MULTILINE)
        
        return functions, code_clean
    
    def generate_python_function(self, func: Function) -> str:
        """
        توليد Python function من ArenaScript function
        
        Args:
            func: Function object
        
        Returns:
            Python code للدالة
        """
        # Build parameter list
        params_str = ', '.join(func.params) if func.params else ''
        
        # Build function signature
        python_code = [
            f"    def {func.name}(self, {params_str}):",
            f'        """Generated from ArenaScript function"""'
        ]
        
        # Process body (needs to be translated)
        body_lines = func.body.split('\n')
        
        # Determine base indent from first non-empty line
        base_indent = 0
        for line in body_lines:
            if line.strip():
                base_indent = len(line) - len(line.lstrip())
                break
                
        for line in body_lines:
            if line.strip():
                # Calculate relative indent
                current_indent = len(line) - len(line.lstrip())
                relative_indent = max(0, current_indent - base_indent)
                
                # Remove base indent and keep relative
                trimmed = line.strip() 
                # Note: trimmed loses internal relative processing if we just strip. 
                # We need: line[base_indent:] roughly, but line might be processed already.
                
                # Actually, if we trust the input body_lines to be clean:
                content = line.lstrip()
                
                # Re-construct with Method Indent (8 spaces) + Relative Indent
                indent_space = " " * (8 + relative_indent)
                python_code.append(f"{indent_space}{content}")
        
        return '\n'.join(python_code)
    
    def translate_function_call(self, call_str: str) -> str:
        """
        ترجمة استدعاء function
        
        Args:
            call_str: استدعاء الدالة (e.g., "is_oversold(rsi, 30)")
        
        Returns:
            Python code (e.g., "self.is_oversold(rsi, 30)")
        """
        # Pattern: function_name(args)
        match = re.match(r'(\w+)\((.*)\)', call_str)
        if match:
            func_name = match.group(1)
            args = match.group(2)
            
            # Check if it's a defined function
            if func_name in self.functions:
                return f'self.{func_name}({args})'
        
        # Not a function call we recognize
        return call_str
    
    def is_function_defined(self, func_name: str) -> bool:
        """التحقق من أن دالة معرّفة"""
        return func_name in self.functions
    
    def get_function(self, func_name: str) -> Optional[Function]:
        """الحصول على كائن Function"""
        return self.functions.get(func_name)
    
    def reset(self):
        """إعادة تعيين السياق"""
        self.functions.clear()


# Singleton instance
_function_parser = None

def get_function_parser() -> FunctionParser:
    """Get singleton function parser instance"""
    global _function_parser
    if _function_parser is None:
        _function_parser = FunctionParser()
    return _function_parser
