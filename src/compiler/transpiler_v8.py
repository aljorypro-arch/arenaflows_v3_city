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
    # Tools
    from src.tools.debugger.debugger_core import get_debugger
    # Governance
    from src.core.governance.constitutional_check import get_constitutional_guard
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
    11. ✅ Interactive Debugger (Runtime Hook)
    12. ✅ Rule Engine Integration (Governance)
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
                
                # Initialize Governance
                self.guard = get_constitutional_guard()
                
                logger.info("✅ ArenaScript V8 Advanced Mode activated")
            except Exception as e:
                logger.warning(f"Failed to initialize V8 mode: {e}. Falling back to legacy.")
                self.use_legacy = True
        
        # Legacy regex rules (fallback)
        self.legacy_rules = [
            (r'(\w+)\s*:=\s*(.*)', r'self.vars["\1"] = \2'),
            (r'ta\.(\w+)\((.*)\)', r'await self.ta.\1(self.get_df(), \2)'),
            (r'wave\.(\w+)\((.*)\)', r'await self.wave.\1(\2)'),
            (r'verdict\(', r'return await self._format_verdict('),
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
            # Step 0: Constitutional Check (Rule Engine)
            violations = self.guard.check_constitution(code, strategy_name)
            if violations:
                error_msg = "\n".join(violations)
                logger.error(f"🛑 Constitutional Violation:\n{error_msg}")
                raise ValueError(f"Constitutional Violation: {error_msg}")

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
            
            # Step 1.1: Register functions in context for self-prefixing
            for func_name in functions:
                self.context.add_function(func_name)
            
            # Step 2: Extract metadata
            timeframes = self._extract_timeframes(code)
            
            # Step 3: Process lines
            lines = code_clean.split('\n')
            python_lines = []
            
            # Build class header (Modified for Debugger)
            python_lines.append("import asyncio")
            python_lines.append("from src.core.agent import BaseAgent")
            python_lines.append("# Debugger Hook")
            python_lines.append("from src.tools.debugger.debugger_core import get_debugger")
            python_lines.append("")
            python_lines.append(f"class Strategy_{strategy_name}(BaseAgent):")
            python_lines.append(f"{self.indent}async def setup(self):")
            python_lines.append(f"{self.indent}{self.indent}self.vars = {{}}")
            # Inject Debugger Init
            python_lines.append(f"{self.indent}{self.indent}self.debugger = get_debugger()")
            
            if timeframes:
                 python_lines.append(f'{self.indent}{self.indent}self.required_timeframes = {timeframes}')
            
            python_lines.append(f"{self.indent}{self.indent}self.logger.info(f'[{strategy_name}] جاهز للمحاكمة (V3 Judge).')")
            python_lines.append("")
            
            # Build functions
            for func_name, func in functions.items():
                # Process function body lines with Pattern Engine
                body_lines = func.body.split('\n')
                transpiled_lines = []
                for line in body_lines:
                    stripped = line.strip()
                    if not stripped: 
                        continue
                    
                    # Capture Indentation
                    indent = len(line) - len(line.lstrip())
                    indent_str = line[:indent]

                    if stripped.startswith('//'):
                        transpiled_lines.append(f"{indent_str}# {stripped[2:]}")
                        continue
                    
                    processed_line, _ = self.pattern_engine.process_line(line, self.context.to_dict())
                    
                    if not processed_line:
                        # Fallback to legacy rules or raw line if no pattern matched
                        # This ensures control flow statements like 'else:' are preserved
                        processed_line = self._apply_legacy_rules(line.strip())
                    
                    # Restore Indentation
                    transpiled_lines.append(f"{indent_str}{processed_line}")
                
                # Update function body
                func.body = '\n'.join(transpiled_lines)
                
                func_code = self.function_parser.generate_python_function(func)
                python_lines.append("")
                python_lines.append(func_code)
            
            # Build get_verdict method
            python_lines.append("")
            python_lines.append(f"{self.indent}async def get_verdict(self, symbol=None, **kwargs):")
            python_lines.append(f'{self.indent}{self.indent}"""V3 Council Entry Point (Enhanced V8)"""')
            
            # Process strategy logic
            logic_lines = []
            for i, line in enumerate(lines):
                if self._should_skip_line(line):
                    continue
                
                # Check Debug Info (Line Number) - Naive approach
                # We want to inject: await self.debugger.checkpoint(LINE_NUM, self.vars)
                # But we need to know the SOURCE line number.
                # 'code_clean' has been processed, so lines don't match source exactly.
                # For V1, we track the line index of the PROCESSED code to allow breaking.
                line_idx = i + 1
                
                # Calculate indentation
                current_indent = self._calculate_indent(line)
                
                # KNIVES: Debug Indentation
                # if i >= 60 and i <= 100:
                #      orig_indent = len(line) - len(line.lstrip())
                #      logger.debug(f"Line {line_idx} Indent Calc: Orig={orig_indent}, Base=2, Calc={2 + (orig_indent // 4)}, ResultLen={len(current_indent)}")
                
                # Check if line is a structural continuation (cannot have code before it)
                stripped_line = line.strip()
                structural_keywords = ('else:', 'elif', 'except:', 'except ', 'finally:', 'case ', 'default:')
                is_structural = stripped_line.startswith(structural_keywords)
                
                # KNIVES: Debug Logging
                logger.warning(f"Line {line_idx}: {repr(stripped_line)} | Structural: {is_structural}")
                
                # Inject Hook BEFORE line execution (unless structural)
                if not is_structural:
                    logic_lines.append(f"{current_indent}await self.debugger.checkpoint({line_idx}, self.vars)")
                else:
                    logger.warning(f"Skipping checkpoint for structural line {line_idx}")
                    pass
                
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
                        # Log final output for debug
                        final_line = f"{current_indent}{processed_line}"
                        if i >= 60 and i <= 100:
                            logger.debug(f"Line {line_idx} Output: {repr(final_line)}")
                        logic_lines.append(final_line)
                    else:
                        # Fallback to legacy rule for this line
                        # But use the CORRECT calculated indent!
                        processed = self._apply_legacy_rules(line)
                        if processed:
                            final_line = f"{current_indent}{processed}"
                            if i >= 60 and i <= 100:
                                logger.debug(f"Line {line_idx} Output (Legacy): {repr(final_line)}")
                            logic_lines.append(final_line)
                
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
            # If it's a Rule Violation, DO NOT FALLBACK. Stop immediately.
            if "Constitutional Violation" in str(e):
                logger.critical(f"🛑 BLOCKED: {e}")
                raise e
                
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
        python_lines.append(f"{self.indent}async def get_verdict(self, symbol=None, **kwargs):")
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
            f"{self.indent}async def _format_verdict(self, details, symbol=None):",
            f"{self.indent}{self.indent}\"\"\"Helper to normalize verdict and apply sovereignty filter\"\"\"",
            f"{self.indent}{self.indent}raw = {{",
            f"{self.indent}{self.indent}{self.indent}'direction': details.get('action', 'WAIT'),",
            f"{self.indent}{self.indent}{self.indent}'confidence': details.get('confidence', 0),",
            f"{self.indent}{self.indent}{self.indent}'comment': details.get('basis', '')",
            f"{self.indent}{self.indent}}}",
            f"{self.indent}{self.indent}return await self.can_i_vote(raw, symbol)",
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
        processed = line.strip()
        for pattern, replacement in self.legacy_rules:
            processed = re.sub(pattern, replacement, processed)
        return processed
