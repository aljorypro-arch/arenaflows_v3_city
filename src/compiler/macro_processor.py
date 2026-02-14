"""
Macro Processor for ArenaScript
نظام الماكرو (Macro System)

التطوير #7 من مشروع تطوير قلب ArenaScript (Phase 2)
"""

import re
from typing import Dict, List, Tuple
from dataclasses import dataclass
import logging
import textwrap

logger = logging.getLogger("ArenaScript.MacroProcessor")


@dataclass
class Macro:
    """تمثيل الـ Macro"""
    name: str
    params: List[str]
    body: str
    
    def __repr__(self):
        return f"Macro({self.name}, params={self.params})"


class MacroProcessor:
    """
    معالج الماكرو (Macro Processor)
    
    يقوم بـ:
    1. استخراج تعريفات الماكرو
    2. استبدال استدعاءات الماكرو بالكود الفعلي (Expansion)
    3. استبدال المعاملات (Parameter Substitution)
    
    يعمل *قبل* الترجمة الفعلية (Pre-processor).
    """
    
    def __init__(self):
        self.macros: Dict[str, Macro] = {}
        self.max_expansion_depth = 10  # حماية من التكرار اللانهائي
    
    def process(self, code: str) -> str:
        """
        معالجة الكود بالكامل: استخراج وتوسيع الماكرو
        
        Args:
            code: الكود الأصلي
        
        Returns:
            الكود بعد توسيع الماكرو
        """
        # 1. Extract definitions
        self.macros, code_cleaned = self._extract_macros(code)
        
        if not self.macros:
            return code
        
        logger.info(f"Found {len(self.macros)} macros: {list(self.macros.keys())}")
        
        # 2. Expand calls
        expanded_code = self._expand_macros_in_code(code_cleaned)
        
        return expanded_code
    
    def _extract_macros(self, code: str) -> Tuple[Dict[str, Macro], str]:
        """استخراج تعريفات الماكرو وحذفها من الكود"""
        macros = {}
        
        # Pattern: macro name(p1, p2):
        #              body...
        # Matches lines starting with 4 spaces OR lines containing only whitespace, followed by newline
        pattern = r'macro\s+(\w+)\((.*?)\):\s*\n((?:(?:    .*)|(?:[ \t]*)\n)+)'
        
        matches = list(re.finditer(pattern, code, re.MULTILINE))
        
        for match in matches:
            name = match.group(1)
            params_str = match.group(2).strip()
            body = match.group(3)
            
            params = [p.strip() for p in params_str.split(',')] if params_str else []
            
            # Unindent body for storage (relative indentation)
            # Use textwrap.dedent for robust handling
            clean_body = textwrap.dedent(body)
            
            macros[name] = Macro(name, params, clean_body)
        
        # Remove macro definitions
        code_without_macros = re.sub(pattern, '', code, flags=re.MULTILINE)
        
        return macros, code_without_macros

    def _expand_macros_in_code(self, code: str, depth: int = 0) -> str:
        """توسيع الماكرو في النص البرمجي"""
        if depth > self.max_expansion_depth:
            logger.warning("Max macro expansion depth reached. Possible infinite recursion.")
            return code
        
        lines = code.split('\n')
        expanded_lines = []
        
        for line in lines:
            # Check for macro call
            # Simple heuristic: name(args)
            # We need to be careful not to match standard functions or keywords
            
            processed_line = line
            macro_found = False
            
            # Try to match known macros
            for name, macro in self.macros.items():
                # Regex to match macro call: name(arg1, arg2)
                # Handles nested parenthesis crudely
                call_pattern = rf'\b{name}\((.*?)\)'
                
                # Find all calls in line
                matches = list(re.finditer(call_pattern, line))
                if matches:
                    macro_found = True
                    # We only support one macro call per line for simplicity in V1
                    # Or replacing the whole line if it's a statement macro
                    match = matches[0]
                    args_str = match.group(1)
                    
                    # Basic csv split (flawed for nested calls, but good for V1)
                    args = self._split_args(args_str)
                    
                    if len(args) != len(macro.params):
                        logger.error(f"Macro {name} expects {len(macro.params)} args, got {len(args)}")
                        expanded_lines.append(line) # Keep original if error
                        continue
                    
                    # Expand body
                    expanded_body = self._substitute_params(macro, args)
                    
                    # Handle indentation of the call site
                    indent = re.match(r'^\s*', line).group(0)
                    indented_body = self._indent_block(expanded_body, indent)
                    
                    # If macro is used as statement (occupies full line)
                    if line.strip() == match.group(0):
                        expanded_lines.append(indented_body)
                    else:
                        # Inline expansion (complex, maybe V2)
                        # For now, assume macros are statement blocks mostly
                        logger.warning(f"Inline macro expansion for {name} partially supported")
                        # Simple replacement for single-line macros could go here
                        expanded_lines.append(line) # Fallback
                    
                    break # Process next line (assuming one macro per line)
            
            if not macro_found:
                expanded_lines.append(line)
        
        return '\n'.join(expanded_lines)

    def _substitute_params(self, macro: Macro, args: List[str]) -> str:
        """استبدال المعاملات في جسم الماكرو"""
        body = macro.body
        for param, arg in zip(macro.params, args):
            # Replace param with arg using word boundaries to avoid partial matches
            # e.g. param 'ma' should not match 'ma_val'
            pattern = re.compile(rf'\b{re.escape(param)}\b')
            body = pattern.sub(arg, body)
        return body

    def _split_args(self, args_str: str) -> List[str]:
        """تقسيم المعاملات مع مراعاة الفواصل"""
        # Simple split for now, robust parser needed for nested calls
        return [a.strip() for a in args_str.split(',')]

    def _indent_block(self, block: str, indent: str) -> str:
        """تطبيق الإزاحة على بلوك كامل"""
        lines = block.split('\n')
        return '\n'.join([f"{indent}{line}" if line.strip() else line for line in lines])

    def reset(self):
        self.macros.clear()


# Singleton
_macro_processor = None

def get_macro_processor() -> MacroProcessor:
    global _macro_processor
    if _macro_processor is None:
        _macro_processor = MacroProcessor()
    return _macro_processor
