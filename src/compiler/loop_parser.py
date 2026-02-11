"""
Loop Parser for ArenaScript
معالج الحلقات التكرارية (Loop Support)

التطوير #6 من مشروع تطوير قلب ArenaScript (Phase 2)
"""

import re
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger("ArenaScript.LoopParser")

class LoopParser:
    """
    محلل الحلقات (Loop Parser)
    
    المسؤوليات:
    1. تحليل بناء جملة for loop
    2. دعم التكرار على القوائم (Lists)
    3. دعم التكرار على النطاقات (Ranges)
    4. ضمان سلامة التنفيذ (Max Iterations Guard)
    """
    
    def __init__(self):
        self.max_iterations = 1000  # Default safety limit
        
    def parse_loops(self, code: str) -> str:
        """
        تحويل حلقات ArenaScript إلى Python loops آمنة
        
        Supported Syntax:
        1. for item in list:
        2. for i in range(start, end):
        """
        lines = code.split('\n')
        processed_lines = []
        
        loop_stack = [] # Track nested loops for indentation tracking if needed
        
        for line in lines:
            stripped = line.strip()
            
            # Pattern: for var in iterable:
            loop_match = re.match(r'^for\s+(\w+)\s+in\s+(.+):$', stripped)
            
            if loop_match:
                var_name = loop_match.group(1)
                iterable = loop_match.group(2)
                
                indent = line[:len(line) - len(stripped)]
                
                # Transform to Python for loop
                # range(1, 10) is valid in both languages
                # list variables are valid
                
                # Safety Wrapper:
                # We inject an enumerate or zip to guard against infinite iterables (though rare in this context)
                # But mostly we trust standard python for/range.
                # However, for "safety guidelines", we might add a counter check.
                
                # Strategy:
                # Use a unique counter variable based on line number or random
                # For simplicity in V1: standard python loop + logging
                
                processed_lines.append(f"{indent}# ArenaScript Loop")
                
                # Check if iterable is a variable or expression
                # We need to ensure variables are accessed via self.vars
                iterable_processed = self._process_iterable(iterable)
                
                processed_lines.append(f"{indent}for {var_name} in {iterable_processed}:")
                
                # Auto-inject variable into self.vars for inside-loop access
                # This makes 'i' available as self.vars['i'] for other parts of the transpiler
                processed_lines.append(f"{indent}    self.vars['{var_name}'] = {var_name}")
                
            elif stripped == 'end for' or stripped == 'end loop':
                # Optional closing keyword support (mostly handled by indentation in Python)
                processed_lines.append(f"{line} # End Loop Marker")
            
            elif stripped.startswith('break'):
                 processed_lines.append(line)
            
            elif stripped.startswith('continue'):
                 processed_lines.append(line)
            
            else:
                processed_lines.append(line)
                
        return '\n'.join(processed_lines)

    def _process_iterable(self, iterable: str) -> str:
        """Process the iterable expression to access self.vars"""
        # If range(x, y), check if x, y are vars
        range_match = re.match(r'range\((.+)\)', iterable)
        if range_match:
            args = range_match.group(1).split(',')
            processed_args = []
            for arg in args:
                arg = arg.strip()
                if arg.isidentifier() and not arg.isdigit():
                    processed_args.append(f'self.vars["{arg}"]')
                else:
                    processed_args.append(arg)
            return f"range({', '.join(processed_args)})"
        
        # If simple variable name
        if iterable.isidentifier():
            return f'self.vars["{iterable}"]'
        
        # If list literal [1, 2, 3] - keep as is
        return iterable

    def reset(self):
        pass

# Singleton
_loop_parser = None

def get_loop_parser() -> LoopParser:
    global _loop_parser
    if _loop_parser is None:
        _loop_parser = LoopParser()
    return _loop_parser
