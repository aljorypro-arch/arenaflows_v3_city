"""
Match/Case Parser for ArenaScript
معالج نمط المطابقة (Pattern Matching Support)

التطوير #8 من مشروع تطوير قلب ArenaScript (Phase 2)
"""

import re
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger("ArenaScript.MatchParser")

class MatchParser:
    """
    محلل المطابقة (Match Parser)
    
    المسؤوليات:
    1. تحليل جمل match/case
    2. تحويلها إلى Python >= 3.10 match/case syntax
    3. دعم Guard conditions (if)
    4. دعم Default case (_)
    """
    
    def __init__(self):
        pass
        
    def parse_matches(self, code: str) -> str:
        """
        تحويل match/case من ArenaScript إلى Python
        
        Syntax:
        match <expression>:
            case <pattern> [if <condition>]:
                <body>
            case _:
                <default body>
                
        Note: ArenaScript syntax is almost identical to Python for this feature,
        but we process it to ensure variables are correctly scoped (self.vars).
        """
        lines = code.split('\n')
        processed_lines = []
        
        in_match_block = False
        
        for line in lines:
            stripped = line.strip()
            
            # 1. Match statement
            match_header = re.match(r'^match\s+(.+):$', stripped)
            
            # 2. Case statement
            case_header = re.match(r'^case\s+(.+):$', stripped)
            
            if match_header:
                expr = match_header.group(1)
                indent = line[:len(line) - len(stripped)]
                
                # Ensure expression uses self.vars if it's a variable
                processed_expr = self._process_expression(expr)
                
                processed_lines.append(f"{indent}match {processed_expr}:")
                in_match_block = True
                
            elif case_header:
                pattern_part = case_header.group(1)
                indent = line[:len(line) - len(stripped)]
                
                # Check for guard condition "if"
                if ' if ' in pattern_part:
                    pattern, condition = pattern_part.split(' if ', 1)
                    pattern = pattern.strip()
                    condition = condition.strip()
                    
                    # Process guard condition vars
                    processed_cond = self._process_expression(condition)
                    
                    # Process pattern??
                    # Patterns in python match are "bindings" mostly, except literals
                    # If pattern is a literal string/number, keep as is
                    # If pattern is variable name (capture), python handles it
                    
                    processed_lines.append(f"{indent}case {pattern} if {processed_cond}:")
                else:
                    pattern = pattern_part.strip()
                    processed_lines.append(f"{indent}case {pattern}:")
                    
            elif stripped == 'end match':
                # Optional end marker
                processed_lines.append(f"{line} # End Match")
                in_match_block = False
                
            else:
                processed_lines.append(line)
                
        return '\n'.join(processed_lines)

    def _process_expression(self, expr: str) -> str:
        """Helper to inject self.vars into expressions"""
        # Simple heuristic: if word is identifier and not keyword/digit -> self.vars
        # This is risky without full tokenizer, but consistent with V1 design
        
        # Don't touch literals
        if expr.startswith('"') or expr.startswith("'") or expr.replace('.', '', 1).isdigit():
            return expr
            
        # Don't touch function calls (handled by pattern engine mostly?)
        # Actually pattern engine runs AFTER this.
        # But for 'match variable', we need self.vars['variable']
        
        if expr.isidentifier():
             return f'self.vars["{expr}"]'
             
        return expr

    def reset(self):
        pass

# Singleton
_match_parser = None

def get_match_parser() -> MatchParser:
    global _match_parser
    if _match_parser is None:
        _match_parser = MatchParser()
    return _match_parser
