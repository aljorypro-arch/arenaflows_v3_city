"""
Advanced Pattern Engine for ArenaScript Transpiler
محرك Regex متقدم مع Context Awareness

التطوير #1 من مشروع تطوير قلب ArenaScript
"""

import re
from typing import Dict, Tuple, Callable, Optional, Any
import logging

logger = logging.getLogger("ArenaScript.PatternEngine")


class SmartPatternEngine:
    """
    محرك الأنماط الذكي (Smart Pattern Engine)
    """
    
    def __init__(self):
        # تصنيف الأنماط حسب المستوى (Order matters! Specific first)
        self.patterns = {
            # Level 4: Function call assignments (Moved slightly up logic-wise)
            'assignment_function': {
                'pattern': r'(\w+)\s*:=\s*(\w+)\.(\w+)\((.*?)\)$',
                'handler': self._handle_function_assignment
            },
            
            # Level 2: Dict assignments
            'assignment_dict': {
                'pattern': r'(\w+)\s*:=\s*\{([^}]*)\}$',
                'handler': self._handle_dict_assignment
            },
            
            # Level 3: List assignments
            'assignment_list': {
                'pattern': r'(\w+)\s*:=\s*\[([^\]]*)\]$',
                'handler': self._handle_list_assignment
            },
            
            # Level 5: Conditional assignments (ternary)
            'assignment_ternary': {
                'pattern': r'(\w+)\s*:=\s*(.+?)\s+if\s+(.+?)\s+else\s+(.+)$',
                'handler': self._handle_ternary_assignment
            },
            
            # Level 1: Simple assignments (Last fallback for assignments)
            'assignment_simple': {
                'pattern': r'(\w+)\s*:=\s*([^:\n{}\[\]]+)$',
                'handler': self._handle_simple_assignment
            },
            
            # Level 7: If Statements (NEW)
            'if_statement': {
                'pattern': r'if\s+(.+):?$',
                'handler': self._handle_if_statement
            },
            
            # Level 8: Elif Statements (NEW)
            'elif_statement': {
                'pattern': r'elif\s+(.+):?$',
                'handler': self._handle_elif_statement
            },

            # Level 6: Comparison expressions (for conditions)
            # This might be used recursively/manually, usually not top-level
            'comparison': {
                'pattern': r'(\w+)\s*([<>=!]+)\s*(.+)$',
                'handler': self._handle_comparison
            }
        }
        
        # Modules that require async
        self.async_modules = ['ta', 'ai', 'wave', 'market', 'economic', 'audit', 'bank', 'history']
    
    def process_line(self, line: str, context: Dict[str, Any]) -> Tuple[str, Optional[str]]:
        """معالجة سطر واحد من الكود"""
        line = line.strip()
        
        if not line or line.startswith('//'):
            return '', None
            
        # Try patterns in order
        for pattern_name, pattern_info in self.patterns.items():
            match = re.match(pattern_info['pattern'], line)
            if match:
                try:
                    result = pattern_info['handler'](match, context)
                    # logger.debug(f"Pattern '{pattern_name}' matched: {line[:50]}...")
                    return result, None
                except Exception as e:
                    error_msg = f"Error in pattern '{pattern_name}': {str(e)}"
                    logger.error(error_msg)
                    return line, error_msg
        
        return None, None # Return None if no match, so V8 can fallback or handle it
    
    def _handle_simple_assignment(self, match: re.Match, context: Dict) -> str:
        """معالجة تعيين بسيط"""
        var_name = match.group(1)
        expression = match.group(2).strip()
        
        if 'defined_vars' in context:
            context['defined_vars'].add(var_name)
        
        return f'self.vars["{var_name}"] = {expression}'
    
    def _handle_dict_assignment(self, match: re.Match, context: Dict) -> str:
        var_name = match.group(1)
        dict_content = match.group(2).strip()
        if 'defined_vars' in context: context['defined_vars'].add(var_name)
        return f'self.vars["{var_name}"] = {{{dict_content}}}'
    
    def _handle_list_assignment(self, match: re.Match, context: Dict) -> str:
        var_name = match.group(1)
        list_content = match.group(2).strip()
        if 'defined_vars' in context: context['defined_vars'].add(var_name)
        return f'self.vars["{var_name}"] = [{list_content}]'
    
    def _handle_function_assignment(self, match: re.Match, context: Dict) -> str:
        var_name = match.group(1)
        module = match.group(2)
        func = match.group(3)
        args = match.group(4).strip()
        
        if 'defined_vars' in context: context['defined_vars'].add(var_name)
        
        prefix = 'await ' if module in self.async_modules else ''
        extra_args = 'self.get_df(), ' if module == 'ta' else ''
        
        # Check args for variables
        args = self._replace_vars(args, context)

        return f'self.vars["{var_name}"] = {prefix}self.{module}.{func}({extra_args}{args})'
    
    def _handle_ternary_assignment(self, match: re.Match, context: Dict) -> str:
        var_name = match.group(1)
        true_val = match.group(2).strip()
        condition = match.group(3).strip()
        false_val = match.group(4).strip()
        
        if 'defined_vars' in context: context['defined_vars'].add(var_name)
        
        condition = self._replace_vars(condition, context)
        
        return f'self.vars["{var_name}"] = {true_val} if {condition} else {false_val}'
    
    def _handle_comparison(self, match: re.Match, context: Dict) -> str:
        left = match.group(1)
        operator = match.group(2)
        right = match.group(3).strip()
        
        if 'defined_vars' in context and left in context['defined_vars']:
            left = f'self.vars["{left}"]'
        
        return f'{left} {operator} {right}'

    def _handle_if_statement(self, match: re.Match, context: Dict) -> str:
        """New: Handle if statements with variable replacement"""
        condition = match.group(1).strip()
        if condition.endswith(':'): condition = condition[:-1]
        condition = self._replace_vars(condition, context)
        return f'if {condition}:'

    def _handle_elif_statement(self, match: re.Match, context: Dict) -> str:
        """New: Handle elif statements"""
        condition = match.group(1).strip()
        if condition.endswith(':'): condition = condition[:-1]
        condition = self._replace_vars(condition, context)
        return f'elif {condition}:'

    def _replace_vars(self, expr: str, context: Dict) -> str:
        """Helper to replace variables in expression"""
        if 'defined_vars' not in context:
            return expr
            
        # Naive replacement - can be improved with tokenization
        # Replace whole words that match defined vars
        for var in context['defined_vars']:
            # Use regex to replace matching words that are not inside quotes or part of properties
            # This is complex, but for V1 we do simple replacements
             expr = re.sub(rf'\b{var}\b(?!["\.])', f'self.vars["{var}"]', expr)
        
        return expr


class ContextManager:
    """مدير السياق"""
    def __init__(self):
        self.defined_vars = set()
    
    def to_dict(self) -> Dict[str, Any]:
        return {'defined_vars': self.defined_vars}
    
    def reset(self):
        self.defined_vars.clear()

# Singleton
_pattern_engine = None
def get_pattern_engine() -> SmartPatternEngine:
    global _pattern_engine
    if _pattern_engine is None: _pattern_engine = SmartPatternEngine()
    return _pattern_engine
