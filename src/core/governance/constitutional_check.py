"""
ArenaFlows Constitutional Guard
حارس الدستور (Constitutional Guard)

المسؤولية:
تنفيذ القوانين السيادية (Sovereign Rules) على الكود قبل تجميعه أو تشغيله.
"""

import re
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger("ArenaScript.ConstitutionalGuard")

class ConstitutionalGuard:
    """
    حارس الدستور: يمنع المخالفات قبل وقوعها.
    """
    
    def __init__(self):
        # Rule-021: Logging Law
        self.forbidden_patterns = [
            (r'print\(', "Rule-021: violation. Use 'log()' instead of 'print()'."),
            (r'exec\(', "Security Violation: 'exec()' is forbidden."),
            (r'eval\(', "Security Violation: 'eval()' is forbidden."),
            (r'__import__', "Security Violation: Dynamic imports are forbidden."),
            (r'open\(', "Security Violation: File I/O is restricted to core system."),
            (r'sys\.exit', "Security Violation: Process termination is forbidden.")
        ]
        
        # Rule-022: Live Trade Safety (Semantic check)
        self.safety_patterns = [
            # If explicit trading logic exists, ensure some safety (hard to regex reliably)
            # Maybe check for 'stop_loss' definition if 'verdict' is present?
        ]

    def check_constitution(self, code: str, strategy_name: str) -> List[str]:
        """
        فحص دستوري للكود (Constitutional Check)
        يعيد قائمة بالمخالفات (Violations)
        """
        violations = []
        
        # 1. Check for Forbidden Patterns
        for pattern, message in self.forbidden_patterns:
            if re.search(pattern, code):
                # Ignore comments? Simple check first
                # Check lines
                lines = code.split('\n')
                for i, line in enumerate(lines):
                    if re.search(pattern, line):
                        # Skip comment lines
                        if line.strip().startswith("//") or line.strip().startswith("#"):
                            continue
                        
                        violations.append(f"[{strategy_name}] Line {i+1}: {message}")

        # 2. Rule-050: Structural Integrity (Implicit)
        # Check if strategy returns a verdict
        if "verdict(" not in code:
             violations.append(f"[{strategy_name}] Rule-050: Strategy must return a 'verdict(...)'.")

        return violations

# Singleton
_guard = None

def get_constitutional_guard() -> ConstitutionalGuard:
    global _guard
    if _guard is None:
        _guard = ConstitutionalGuard()
    return _guard
