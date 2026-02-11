"""
Async Optimizer for ArenaScript
محسّن async calls

التطوير #4 من مشروع تطوير قلب ArenaScript
"""

import re
from typing import List, Tuple, Dict, Optional
import logging

logger = logging.getLogger("ArenaScript.AsyncOptimizer")


class AsyncCall:
    """تمثيل async call واحد"""
    def __init__(self, var_name: str, module: str, func: str, args: str):
        self.var_name = var_name
        self.module = module
        self.func = func
        self.args = args
    
    def __repr__(self):
        return f"AsyncCall({self.var_name} = {self.module}.{self.func}({self.args}))"


class AsyncOptimizer:
    """
    محسّن async calls (Async Optimizer)
    
    يجمع async calls المتتالية ويُنفذها بالتوازي باستخدام asyncio.gather()
    مما يُحسّن الأداء بـ 3-5x
    """
    
    def __init__(self):
        # Modules that require async
        self.async_modules = ['ta', 'ai', 'wave', 'market', 'economic', 'audit', 'bank', 'history']
    
    def optimize_code_block(self, lines: List[str]) -> List[str]:
        """
        تحسين block من الكود بجمع async calls
        """
        optimized = []
        async_batch = []
        
        i = 0
        while i < len(lines):
            line = lines[i] # Don't strip yet, we need to preserve indent
            stripped_line = line.strip()
            
            # Check if this is an async call
            async_call = self._parse_async_call(stripped_line)
            
            if async_call:
                # Add to batch
                # We assume all batched calls have same indentation, or we take the first one's indent
                current_indent = line[:len(line) - len(stripped_line)]
                async_call.indent = current_indent # Store indent
                async_batch.append(async_call)
                logger.debug(f"Batched async call: {async_call}")
            else:
                # If we have batched calls, flush them
                if async_batch:
                    optimized.extend(self._generate_batch_code(async_batch))
                    async_batch = []
                
                # Add current line as is (preserving indent)
                if line:
                    optimized.append(line)
            
            i += 1
        
        # Flush remaining batch
        if async_batch:
            optimized.extend(self._generate_batch_code(async_batch))
        
        return optimized
    
    def _parse_async_call(self, line: str) -> Optional[AsyncCall]:
        """
        تحليل سطر للكشف عن async call
        
        Returns:
            AsyncCall object or None
        """
        # Pattern: self.vars["var"] = await self.module.func(args)
        pattern = r'self\.vars\["(\w+)"\]\s*=\s*await\s+self\.(\w+)\.(\w+)\((.*)\)'
        match = re.match(pattern, line)
        
        if match:
            var_name = match.group(1)
            module = match.group(2)
            func = match.group(3)
            args = match.group(4)
            
            # Only optimize if it's a known async module
            if module in self.async_modules:
                return AsyncCall(var_name, module, func, args)
        
        return None
    
    def _generate_batch_code(self, async_calls: List[AsyncCall]) -> List[str]:
        """توليد كود لتنفيذ async calls بالتوازي"""
        if not async_calls:
            return []
            
        indent = getattr(async_calls[0], 'indent', '        ')
        
        if len(async_calls) == 1:
            # Single call - restore original line structure (roughly)
            call = async_calls[0]
            # Verify if it was a property access or method call from the object
            # For now re-construct the assignment
            return [f'{indent}self.vars["{call.var_name}"] = await self.{call.module}.{call.func}({call.args})']
        
        # Multiple calls - use asyncio.gather()
        code = []
        
        # Comment
        code.append(f"{indent}# Batched {len(async_calls)} async calls for performance")
        
        # Build gather call
        var_names = [call.var_name for call in async_calls]
        var_names_str = ', '.join([f'self.vars["{v}"]' for v in var_names])
        
        # Build function calls
        func_calls = []
        for call in async_calls:
            func_calls.append(f'self.{call.module}.{call.func}({call.args})')
        
        # Generate gather statement
        if len(func_calls) <= 3:
            # Short form - single line
            gather_call = ', '.join(func_calls)
            code.append(f'{indent}{var_names_str} = await asyncio.gather({gather_call})')
        else:
            # Long form - multi-line for readability
            code.append(f'{indent}{var_names_str} = await asyncio.gather(')
            for i, func_call in enumerate(func_calls):
                comma = ',' if i < len(func_calls) - 1 else ''
                code.append(f'{indent}    {func_call}{comma}')
            code.append(f'{indent})')
        
        return code
    
    def estimate_speedup(self, async_calls: List[AsyncCall]) -> float:
        """
        تقدير تحسين السرعة
        
        Args:
            async_calls: async calls المُجمّعة
        
        Returns:
            نسبة التحسين (e.g., 3.0 = 3x faster)
        """
        if len(async_calls) <= 1:
            return 1.0
        
        # تقدير بسيط: التحسين = عدد الـ calls (max 5x)
        return min(len(async_calls), 5.0)


# Singleton instance
_async_optimizer = None

def get_async_optimizer() -> AsyncOptimizer:
    """Get singleton async optimizer instance"""
    global _async_optimizer
    if _async_optimizer is None:
        _async_optimizer = AsyncOptimizer()
    return _async_optimizer
