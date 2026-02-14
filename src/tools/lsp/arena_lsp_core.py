"""
ArenaScript Language Server Core
خادم اللغة (Language Server Core) لـ ArenaScript.

المسؤوليات:
1. توفير تشخيصات الأخطاء (Diagnostics) لحظياً.
2. توفير الإكمال التلقائي (Auto-Completion).
3. تقديم معلومات التلميح (Hover Information).

مصمم للعمل مع أي بروتوكول نقل (Standard IO, TCP, WebSocket).
"""

import logging
from typing import List, Dict, Any, Optional
import sys
import re

# Ensure path
sys.path.insert(0, '../../..')

# Import Core Components
try:
    from src.compiler.transpiler_v8 import ArenascriptTranspilerV8
    from src.core.governance.constitutional_check import get_constitutional_guard
except ImportError:
    # Fallback for standalone run without full env
    pass

logger = logging.getLogger("ArenaScript.LSP")

class ArenaLSPCore:
    """
    قلب خادم اللغة.
    """
    
    def __init__(self):
        self.transpiler = None
        self.guard = None
        try:
            self.transpiler = ArenascriptTranspilerV8()
            self.guard = get_constitutional_guard()
        except:
            logger.warning("LSP running in limited mode (Transpiler not found)")
            
        # Completion Cache
        self.completions = self._build_completions()
        
    def _build_completions(self) -> List[Dict[str, str]]:
        """Static list of completions"""
        items = []
        
        # TA Lib
        ta_funcs = ["ema", "sma", "rsi", "macd", "bb", "atr", "adx", "stoch", "vwap", "crossover", "crossunder"]
        for func in ta_funcs:
            items.append({
                "label": f"ta.{func}",
                "kind": 3, # Function
                "detail": f"Technical Analysis: {func.upper()}",
                "insertText": f"ta.{func}(close, ${{1:length}})"
            })
            
        # Wave Lib
        wave_funcs = ["trend", "structure", "fractal", "zigzag"]
        for func in wave_funcs:
            items.append({
                "label": f"wave.{func}",
                "kind": 3, 
                "detail": f"Wave Analysis: {func.title()}",
                "insertText": f"wave.{func}(${{1:param}})"
            })
            
        # Keywords
        keywords = ["verdict", "log", "if", "else", "match", "case", "for", "in", "import", "macro", "function"]
        for kw in keywords:
            items.append({
                "label": kw,
                "kind": 14, # Keyword
                "detail": "Keyword"
            })
            
        return items

    def get_completions(self, prefix: str = "") -> List[Dict[str, Any]]:
        """Return completion items filtering by prefix"""
        if not prefix:
            return self.completions
            
        return [item for item in self.completions if item["label"].startswith(prefix)]

    def validate_document(self, uri: str, content: str) -> List[Dict[str, Any]]:
        """
        Validate document content.
        Returns list of Diagnostic objects.
        """
        diagnostics = []
        
        if not self.guard or not self.transpiler:
            return []
            
        # 1. Constitutional Check
        violations = self.guard.check_constitution(content, "LSP_Check")
        for v in violations:
            # Parse violation string: "[Strategy] Line X: Msg"
            # Regex to extract line number
            match = re.search(r'Line (\d+): (.*)', v)
            line = 0
            msg = v
            if match:
                line = int(match.group(1)) - 1 # LSP uses 0-based lines
                msg = match.group(2)
            
            diagnostics.append({
                "range": {
                    "start": {"line": line, "character": 0},
                    "end": {"line": line, "character": 100}
                },
                "severity": 1, # Error
                "message": f"⚖️ {msg}",
                "source": "ConstitutionalGuard"
            })
            
        # 2. Transpilation Check (Syntax Errors)
        # Only run if Constitutional Check passed (to avoid redundant noise)
        if not diagnostics:
            try:
                self.transpiler.transpile("LSP_Check", content)
            except Exception as e:
                # Try to extract line number from exception if possible
                # Basic error reporting
                msg = str(e)
                line = 0
                # Try to find line number in error message if pattern engine put it there
                # Or just mark line 0
                
                diagnostics.append({
                    "range": {
                        "start": {"line": line, "character": 0},
                        "end": {"line": line, "character": 100}
                    },
                    "severity": 1, 
                    "message": f"Syntax Error: {msg}",
                    "source": "ArenaScriptV8"
                })
                
        return diagnostics

# Singleton
_lsp_core = None
def get_lsp_core() -> ArenaLSPCore:
    global _lsp_core
    if _lsp_core is None: _lsp_core = ArenaLSPCore()
    return _lsp_core
