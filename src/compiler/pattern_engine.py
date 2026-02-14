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
            # Level 4: Function call assignments (Moved up for Priority)
            'assignment_function': {
                'pattern': r'(\w+)\s*:=\s*(\w+)\.(\w+)\((.*?)\)$',
                'handler': self._handle_function_assignment
            },

            # Level 1: Variable Declaration & Assignment (:=)
            # Match: var_name := expression
            # NOTE: Must come AFTER assignment_function to avoid eating function calls
            'assignment_simple': {
                'pattern': r'(\w+)\s*:=\s*([^=].*?)$',  # Exclude ==
                'handler': self._handle_simple_assignment,
                'priority': 10
            },
            
            # Level 1.5: Explicit vars assignment (vars["key"] := val)
            'assignment_explicit_vars': {
                'pattern': r'vars\["(\w+)"\]\s*:=\s*(.+)$',
                'handler': self._handle_explicit_vars_assignment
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
            },
            # Level 9: Verdict (Special Return)
            'verdict_statement': {
                'pattern': r'verdict\((.*)\)$',
                'handler': self._handle_verdict_statement
            }
        }
        
        # Modules that require async
        self.async_modules = ['ta', 'ai', 'wave', 'market', 'economic', 'audit', 'bank', 'history']
        
        # Reserved OHLCV Symbols
        self.ohlcv_symbols = {'open', 'high', 'low', 'close', 'volume'}
    
    def _preprocess_literals(self, line: str) -> str:
        """Handle simple literal replacements like true/false"""
        # Boolean Literals
        line = re.sub(r'\btrue\b', 'True', line)
        line = re.sub(r'\bfalse\b', 'False', line)
        return line

    def process_line(self, line: str, context: Dict) -> Tuple[str, Dict]:
        """
        معالجة سطر واحد وتطبيق الأنماط
        """
        line = line.strip()
        if not line or line.startswith('//') or line.startswith('#'):
            return "", context

        # 0. Preprocess Literals (Booleans)
        line = self._preprocess_literals(line)
        
        # 0.5 Preprocess Module Calls (Indicators) in expressions
        line = self._preprocess_expressions(line, context)

        # 1. Check Custom Patterns (Sorted by Priority)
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
        
        # If no pattern matched, it might be a raw expression or control flow
        # Run _replace_vars on it to catch any stray variables or OHLCV
        line = self._replace_vars(line, context)
        return line, None
    
    def _handle_simple_assignment(self, match: re.Match, context: Dict) -> str:
        """معالجة تعيين بسيط"""
        var_name = match.group(1)
        expression = match.group(2).strip()
        
        if 'defined_vars' in context:
            context['defined_vars'].add(var_name)
            
        expression = self._replace_vars(expression, context)
        
        return f'self.vars["{var_name}"] = {expression}'

    def _handle_explicit_vars_assignment(self, match: re.Match, context: Dict) -> str:
        """Handle vars['key'] := val"""
        var_name = match.group(1)
        expression = match.group(2).strip()
        expression = self._replace_vars(expression, context)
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
        # Note: The expression is already preprocessed by _preprocess_expressions
        # But we still match it here for historical reasons and to handle assignment part
        # However, _preprocess_expressions might have already changed the RHS
        # So it's better to let _handle_simple_assignment handle it if possible.
        # But for Level 4 compatibility, we handle it but use the already processed line if it contains 'self.'
        
        # If we reached here, it means the pattern matched.
        # If _preprocess_expressions already did its job, the line might have changed
        # and wouldn't match this pattern anymore. 
        # So we can simplify and rely on _preprocess_expressions + _handle_simple_assignment.
        return None # Let it fall through to simple assignment logic
    
    def _preprocess_expressions(self, line: str, context: Dict) -> str:
        """Find and replace module calls (e.g. ta.sma(...)) anywhere in the line"""
        module_pattern = r'\b({})\.(\w+)\((.*?)\)'.format('|'.join(self.async_modules))
        
        def replacer(match):
            module = match.group(1)
            func = match.group(2)
            args = match.group(3).strip()
            
            # Sub-Replacement: Variables inside arguments
            # Call WITHOUT OHLCV replacement because we'll do it as strings next
            args = self._replace_vars(args, context, include_ohlcv=False)
            
            # Sub-Replacement: OHLCV symbols inside indicator calls are strings
            for sym in self.ohlcv_symbols:
                args = re.sub(rf'\b{sym}\b', f'"{sym}"', args)
            
            prefix = 'await ' if module in self.async_modules else ''
            extra_args = 'self.get_df(), ' if module == 'ta' else ''
            
            return f'{prefix}self.{module}.{func}({extra_args}{args})'

        return re.sub(module_pattern, replacer, line)
    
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

    def _handle_verdict_statement(self, match: re.Match, context: Dict) -> str:
        """Handle verdict return statement"""
        content = match.group(1).strip()
        content = self._replace_vars(content, context)
        return f'return await self._format_verdict({content})'

    def _replace_vars(self, expr: str, context: Dict, include_ohlcv: bool = True) -> str:
        """Helper to replace variables in expression"""
        if not expr: return expr

        # 0. Global Reserved Keywords
        # Map 'vars' to 'self.vars' (only if not already qualified)
        expr = re.sub(rf'(?<!\.)\bvars\b(?=(?:[^"]*"[^"]*")*[^"]*$)(?!["\.])', 'self.vars', expr)

        # 2. Replace defined variables
        if 'defined_vars' in context:
            for var in context['defined_vars']:
                # Avoid replacing if inside quotes or already prefixed
                pattern = rf'(?<!\.)\b{var}\b(?=(?:[^"]*"[^"]*")*[^"]*$)(?!["\.])'
                expr = re.sub(pattern, f'self.vars["{var}"]', expr)

        # 3. Replace defined functions (prefix with self.)
        if 'defined_functions' in context:
            for func in context['defined_functions']:
                # Avoid replacing if already prefixed or inside quotes
                pattern = rf'(?<!\.)\b{func}\b(?=(?:[^"]*"[^"]*")*[^"]*$)'
                expr = re.sub(pattern, f'self.{func}', expr)

        # 4. Replace OHLCV Reserved Symbols (as scalar latest values)
        if include_ohlcv:
            for sym in self.ohlcv_symbols:
                # CRITICAL: Avoid replacing if already inside quotes (e.g. "close")
                # This prevents "self.get_df()["close"]..." recursive explosion
                pattern = rf'\b{sym}\b(?=(?:[^"]*"[^"]*")*[^"]*$)'
                expr = re.sub(pattern, f'self.get_df()["{sym}"].iloc[-1]', expr)
            
        return expr


class ContextManager:
    """مدير السياق"""
    def __init__(self):
        self.defined_vars = set()
        self.defined_functions = set()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'defined_vars': self.defined_vars,
            'defined_functions': self.defined_functions
        }
    
    def add_variable(self, name: str):
        self.defined_vars.add(name)

    def add_function(self, name: str):
        self.defined_functions.add(name)

    def reset(self):
        self.defined_vars.clear()
        self.defined_functions.clear()

# Singleton
_pattern_engine = None
def get_pattern_engine() -> SmartPatternEngine:
    global _pattern_engine
    if _pattern_engine is None: _pattern_engine = SmartPatternEngine()
    return _pattern_engine
