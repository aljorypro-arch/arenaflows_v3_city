import re
import os
from typing import List, Dict, Any, Optional
import logging

# V7 Core Modules
try:
    from src.compiler.pattern_engine import SmartPatternEngine, ContextManager
    from src.compiler.error_reporter import SmartErrorReporter
    from src.compiler.type_inferencer import TypeInferencer, ArenaType
    from src.compiler.async_optimizer import AsyncOptimizer
    from src.compiler.function_parser import FunctionParser
    # V8 New Modules
    from src.compiler.macro_processor import MacroProcessor
    from src.compiler.import_resolver import ImportResolver
    from src.compiler.macro_processor import MacroProcessor
    from src.compiler.import_resolver import ImportResolver
    from src.compiler.macro_processor import MacroProcessor
    from src.compiler.import_resolver import ImportResolver
    from src.compiler.loop_parser import LoopParser
    from src.compiler.match_parser import MatchParser
    from src.compiler.code_optimizer import CodeOptimizer
except ImportError as e:
    logger = logging.getLogger("ArenaScript")
    logger.warning(f"Could not import enhanced modules: {e}")

logger = logging.getLogger("ArenaScript.TranspilerV8")


class ArenascriptTranspilerV8:
    """
    مترجم Arenascript V8.0 - Advanced Edition (Phase 2)
    
    التحسينات الجديدة (V8):
    6. ✅ Macro System (Pre-processor)
    7. ✅ Import System (Pre-processor)
    8. ✅ Loops Support (Transpilation Phase)
    9. ✅ Pattern Matching (Transpilation Phase)
    10. ✅ Code Optimizer (Post-processor)
    """
    
    def __init__(self, use_legacy=False):
        self.indent = "    "
        self.use_legacy = use_legacy
        
        if not use_legacy:
            try:
                # Initialize V7 modules
                self.pattern_engine = SmartPatternEngine()
                self.error_reporter = SmartErrorReporter()
                self.type_inferencer = TypeInferencer()
                self.async_optimizer = AsyncOptimizer()
                self.function_parser = FunctionParser()
                self.context = ContextManager()
                
                # Initialize V8 modules
                self.macro_processor = MacroProcessor()
                self.import_resolver = ImportResolver()
                self.loop_parser = LoopParser()
                self.match_parser = MatchParser()
                self.code_optimizer = CodeOptimizer()
                
                logger.info("✅ ArenaScript V8 Advanced Mode activated")
            except Exception as e:
                logger.warning(f"Failed to initialize V8 mode: {e}. Falling back to legacy.")
                self.use_legacy = True
        
        # Legacy regex rules (fallback)
        self.legacy_rules = [
            (r'(\w+)\s*:=\s*(.*)', r'self.vars["\1"] = \2'),
            (r'ta\.(\w+)\((.*)\)', r'await self.ta.\1(self.get_df(), \2)'),
            (r'wave\.(\w+)\((.*)\)', r'await self.wave.\1(\2)'),
            (r'verdict\(', r'return self._format_verdict('),
            (r'\b(open|high|low|close|volume)\b(?!(\[|"))', r'self.get_ohlcv("\1", 0)'),
        ]
    
    def transpile(self, strategy_name: str, code: str) -> str:
        """تحويل الكود الخام إلى كلاس بايثون متكامل"""
        
        if self.use_legacy:
            return self._transpile_legacy(strategy_name, code)
        
        return self._transpile_enhanced(strategy_name, code)
    
    def _calculate_indent(self, line: str) -> str:
        """Calculate python indentation based on original line indent"""
        original_indent = len(line) - len(line.lstrip())
        # Base indent (setup/get_verdict is level 2) + extra levels
        return self.indent * (2 + (original_indent // 4))

    def _transpile_enhanced(self, strategy_name: str, code: str) -> str:
        """النسخة المُحسّنة (V8 Pipeline)"""
        
        try:
            # Reset state
            self.context.reset()
            self.type_inferencer.reset()
            self.function_parser.reset()
            self.macro_processor.reset()
            # self.import_resolver.reset() # Keep imports cached? Or reset per file? best reset per strategy build
            self.import_resolver.reset()
            self.loop_parser.reset()
            self.match_parser.reset()
            self.code_optimizer.reset()
            
            # --- V8 Pre-processing ---
            
            # Step 0.1: Resolve Imports
            code_with_imports = self.import_resolver.resolve_imports(code, strategy_name)

            # Step 0.2: Expand Macros
            code_expanded = self.macro_processor.process(code_with_imports)
            
            # Step 0.3: Process Loops (Syntax Transformation)
            code_loops = self.loop_parser.parse_loops(code_expanded)
            
            # Step 0.4: Process Match/Case (Syntax Transformation)
            code_match = self.match_parser.parse_matches(code_loops)
            
            # --- V7 Pipeline ---
            
            # Step 1: Parse functions
            functions, code_clean = self.function_parser.parse_functions(code_match)
            
            # Step 2: Extract metadata
            timeframes = self._extract_timeframes(code)
            
            # Step 3: Process lines
            lines = code_clean.split('\n')
            python_lines = []
            
            # Build class header
            python_lines.extend(self._build_header(strategy_name, timeframes))
            
            # Build functions
            for func_name, func in functions.items():
                func_code = self.function_parser.generate_python_function(func)
                python_lines.append("")
                python_lines.append(func_code)
            
            # Build get_verdict method
            python_lines.append("")
            python_lines.append(f"{self.indent}async def get_verdict(self, symbol=None):")
            python_lines.append(f'{self.indent}{self.indent}"""V3 Council Entry Point (Enhanced V8)"""')
            
            # Process strategy logic
            logic_lines = []
            for i, line in enumerate(lines):
                if self._should_skip_line(line):
                    continue
                
                # Calculate correct indentation for this line
                current_indent = self._calculate_indent(line)
                
                try:
                    processed_line, error = self.pattern_engine.process_line(
                        line,
                        self.context.to_dict()
                    )
                    
                    if error:
                        error_report = self.error_reporter.report(
                            "TranspilationError", i + 1, line, code, error
                        )
                        logger.error(error_report)
                    
                    if processed_line:
                        logic_lines.append(f"{current_indent}{processed_line}")
                    else:
                        # Fallback to legacy rule for this line
                        # But use the CORRECT calculated indent!
                        processed = self._apply_legacy_rules(line)
                        if processed:
                            logic_lines.append(f"{current_indent}{processed}")
                
                except Exception as e:
                    logger.error(f"Error processing line {i+1}: {e}")
                    # Fallback to legacy rule for this line
                    processed = self._apply_legacy_rules(line)
                    if processed:
                        logic_lines.append(f"{current_indent}{processed}")
            
            # Step 4: Optimize async calls
            optimized_logic = self.async_optimizer.optimize_code_block(logic_lines)
            python_lines.extend(optimized_logic)
            
            # Add helper methods
            python_lines.extend(self._build_helpers())
            
            final_code = '\n'.join(python_lines)
            
            # Step 5: Code Optimization (New in V8)
            # Optimize the generated Python code
            optimized_code = self.code_optimizer.optimize(final_code)
            
            return optimized_code
        
        except Exception as e:
            logger.error(f"V8 Transpilation failed: {e}. Falling back to legacy.")
            return self._transpile_legacy(strategy_name, code)
    
    def _transpile_legacy(self, strategy_name: str, code: str) -> str:
        """النسخة القديمة (fallback)"""
        # (Same as V7 legacy)
        lines = code.split('\n')
        python_lines = []
        
        python_lines.append("import asyncio")
        python_lines.append("from src.core.agent import BaseAgent")
        python_lines.append("")
        python_lines.append(f"class Strategy_{strategy_name}(BaseAgent):")
        python_lines.append(f"{self.indent}async def setup(self):")
        python_lines.append(f"{self.indent}{self.indent}self.vars = {{}}")
        
        timeframes_match = re.search(r'Timeframe:\s*(.*)', code)
        if timeframes_match:
            tf_str = timeframes_match.group(1).strip()
            tfs = [t.strip() for t in tf_str.split(",")]
            python_lines.append(f'{self.indent}{self.indent}self.required_timeframes = {tfs}')
        
        python_lines.append(f"{self.indent}{self.indent}self.logger.info(f'[{strategy_name}] جاهز (Legacy).')") 
        python_lines.append("")
        python_lines.append(f"{self.indent}async def get_verdict(self, symbol=None):")
        python_lines.append(f'{self.indent}{self.indent}"""V3 Council Entry Point"""')
        
        defined_vars = re.findall(r'(\w+)\s*:=', code)
        
        for line in lines:
            if self._should_skip_line(line):
                continue
            
            processed = self._apply_legacy_rules(line.strip())
            
            for var in defined_vars:
                if f'self.vars["{var}"]' not in processed:
                    processed = re.sub(rf'\b{var}\b(?!["\.])', f'self.vars["{var}"]', processed)
            
            if processed.startswith('if ') or processed.startswith('elif '):
                if not processed.endswith(':'):
                    processed += ':'
            
            if processed:
                python_lines.append(f"{self.indent}{self.indent}{processed}")
        
        python_lines.extend(self._build_helpers())
        return '\n'.join(python_lines)
    
    def _build_header(self, strategy_name: str, timeframes: List[str]) -> List[str]:
        lines = [
            "import asyncio",
            "from src.core.agent import BaseAgent",
            "",
            f"class Strategy_{strategy_name}(BaseAgent):",
            f"{self.indent}\"\"\"",
            f"{self.indent}ArenaScript V8 Strategy: {strategy_name}",
            f"{self.indent}Generated with V8 Transpiler (Phases 1+2)",
            f"{self.indent}\"\"\"",
            f"{self.indent}async def setup(self):",
            f"{self.indent}{self.indent}self.vars = {{}}",
        ]
        
        if timeframes:
            lines.append(f'{self.indent}{self.indent}self.required_timeframes = {timeframes}')
        
        lines.append(f"{self.indent}{self.indent}self.logger.info(f'[{strategy_name}] ✅ جاهز (V8 Enhanced)')")
        return lines
    
    def _build_helpers(self) -> List[str]:
        return [
            "",
            f"{self.indent}def _format_verdict(self, details):",
            f"{self.indent}{self.indent}\"\"\"Helper to normalize verdict\"\"\"",
            f"{self.indent}{self.indent}return {{",
            f"{self.indent}{self.indent}{self.indent}'direction': details.get('action', 'WAIT'),",
            f"{self.indent}{self.indent}{self.indent}'confidence': details.get('confidence', 0),",
            f"{self.indent}{self.indent}{self.indent}'comment': details.get('basis', '')",
            f"{self.indent}{self.indent}}}",
        ]
    
    def _extract_timeframes(self, code: str) -> List[str]:
        match = re.search(r'Timeframe:\s*(.*)', code)
        if match:
            tf_str = match.group(1).strip()
            return [t.strip() for t in tf_str.split(",")]
        return ['15m']
    
    def _should_skip_line(self, line: str) -> bool:
        stripped = line.strip()
        if not stripped or stripped.startswith('//'):
            return True
        if stripped.startswith(('Strategy', 'Timeframe:', 'Agent', 'name', 'version')):
            return True
        return False
    
    def _apply_legacy_rules(self, line: str) -> str:
        processed = line
        for pattern, replacement in self.legacy_rules:
            processed = re.sub(pattern, replacement, processed)
        return processed
