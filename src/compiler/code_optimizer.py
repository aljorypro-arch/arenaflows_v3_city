"""
Code Optimizer for ArenaScript
محسن الكود (Code Optimizer)

التطوير #10 من مشروع تطوير قلب ArenaScript (Phase 2)
"""

import re
from typing import Dict, List, Tuple, Optional, Any
import logging
import ast

logger = logging.getLogger("ArenaScript.CodeOptimizer")

class CodeOptimizer:
    """
    محسن الكود (Code Optimizer)
    
    المسؤوليات:
    1. Constant Folding (دمج الثوابت)
    2. Dead Code Elimination (إزالة الكود الميت)
    3. Redundant Assignment Removal (إزالة التعيين المتكرر)
    
    Note: For V1, we use simple regex/heuristic based optimization on the Generated Python code 
    or the intermediate representation. Here we optimize the Generated Python Code.
    """
    
    def __init__(self):
        pass
        
    def optimize(self, python_code: str) -> str:
        """
        تحسين كود بايثون الناتج
        """
        # 1. Constant Folding (Simple arithmetic)
        code = self._fold_constants(python_code)
        
        # 2. Dead Code Elimination
        # code = self._eliminate_dead_code(code) # Risky without AST analysis
        
        return code

    def _fold_constants(self, code: str) -> str:
        """
        Simple constant folding for arithmetic operations
        e.g., 1 + 2 -> 3
        """
        lines = code.split('\n')
        optimized_lines = []
        
        # Pattern for simple binary operations between numbers (ints or floats)
        # We look for: <anything> = <num> <op> <num>
        # e.g. self.vars["x"] = 10 + 20
        # e.g. x = 10.5 * 2
        
        for line in lines:
            # Check for binary op
            # We want to capture the operation part only: 10 + 20
            # Regex: (number)(\s*[+\-*/]\s*)(number)
            # number can be: \d+(\.\d+)?
            
            # This regex captures the whole operation pattern
            match = re.search(r'(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)', line)
            
            # Skip if inside quotes (strings) - crude check
            if match and not ('"' in line[match.start():] or "'" in line[match.start():]):
                try:
                    left_str = match.group(1)
                    op = match.group(2)
                    right_str = match.group(3)
                    
                    left = float(left_str)
                    right = float(right_str)
                    
                    val = 0
                    if op == '+': val = left + right
                    elif op == '-': val = left - right
                    elif op == '*': val = left * right
                    elif op == '/': 
                        if right == 0: raise ValueError("Division by zero")
                        val = left / right
                    
                    # Format result (remove .0 if integer)
                    res_str = str(val)
                    if res_str.endswith('.0') and not '.' in left_str and not '.' in right_str and op != '/':
                         res_str = res_str[:-2]
                    
                    # Replace only the operation part in the line
                    # We need to be careful not to replace parts of variable names
                    # But the regex requires digits, so var names are safe unless they start with digits (invalid)
                    
                    # Construct new line
                    new_line = line[:match.start()] + res_str + line[match.end():]
                    
                    optimized_lines.append(new_line)
                    logger.debug(f"Optimized: {line.strip()} -> {new_line.strip()}")
                    continue
                except Exception as e:
                    # logger.debug(f"Optimization skipped for line '{line.strip()}': {e}")
                    pass
            
            optimized_lines.append(line)
            
        return '\n'.join(optimized_lines)

    def reset(self):
        pass

# Singleton
_optimizer = None

def get_code_optimizer() -> CodeOptimizer:
    global _optimizer
    if _optimizer is None:
        _optimizer = CodeOptimizer()
    return _optimizer
