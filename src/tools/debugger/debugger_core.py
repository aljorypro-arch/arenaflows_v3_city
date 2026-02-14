"""
ArenaScript Interactive Debugger Core
نواة المصحح التفاعلي (Debugger Core)

مسؤول عن:
1. إدارة نقاط التوقف (Breakpoints)
2. التحكم في التنفيذ (Pause/Resume/Step)
3. فحص المتغيرات (Variable Inspection)
"""

import asyncio
from typing import Dict, Set, Optional, Any
import logging

logger = logging.getLogger("ArenaScript.Debugger")

class ArenaDebugger:
    """
    محرك التصحيح (Debugger Engine)
    
    يتم حقنه داخل الاستراتيجية للتحكم في سير العمليات.
    """
    
    def __init__(self):
        self.breakpoints: Set[int] = set()
        self.step_mode: bool = False
        self.paused: bool = False
        
        # Async Event to control execution flow
        self.resume_event = asyncio.Event()
        self.resume_event.set() # Default to running
        
        # Current state
        self.current_line: int = 0
        self.current_vars: Dict[str, Any] = {}
        self.last_command: str = ""
        
    def set_breakpoint(self, line: int):
        """Set a breakpoint at a specific line"""
        self.breakpoints.add(line)
        logger.info(f"🛑 Breakpoint set at line {line}")
        
    def remove_breakpoint(self, line: int):
        """Remove a breakpoint"""
        self.breakpoints.discard(line)
        logger.info(f"Breakpoint removed at line {line}")
        
    def run(self):
        """Continue execution until next breakpoint"""
        self.step_mode = False
        self.resume_event.set()
        
    def pause(self):
        """Pause execution manually"""
        self.resume_event.clear()
        
    def step_over(self):
        """Execute one line and pause"""
        self.step_mode = True
        self.resume_event.set()
        
    def get_context(self) -> Dict[str, Any]:
        """Return current variables"""
        return self.current_vars
    
    async def checkpoint(self, line: int, context: Dict[str, Any]):
        """
        Hook method called by the strategy at every line (or specific lines).
        Checks if execution should pause.
        """
        # Update state
        self.current_line = line
        self.current_vars = context # Reference to live variables
        
        # Check conditions to pause
        should_pause = (line in self.breakpoints) or self.step_mode
        
        if should_pause:
            logger.info(f"⏸️ PAUSED at Line {line}")
            self.paused = True
            self.resume_event.clear() # Block execution
            
            # Wait for user command (resume/step)
            await self.resume_event.wait()
            
            self.paused = False
            # If in step mode, we paused, now we are resuming. 
            # If we want to pause again at next line, keep step_mode=True?
            # Yes, step_mode=True means "pause at the very next opportunity"
            # So we don't clear step_mode here if we want to continue stepping.
            # But if the user hit 'Run', 'run()' sets step_mode=False.
            
            if self.step_mode:
                # We just processed one step. We need to clear event immediately for the NEXT step?
                # No, checkpoint is called *before* execution of line N.
                # If we are stepping, we let this line execute.
                # But we need to pause at N+1.
                # The logic relies on checkpoint being called at each line.
                pass 

    def reset(self):
        self.breakpoints.clear()
        self.step_mode = False
        self.resume_event.set()
        self.paused = False

# Singleton Support
_debugger = None

def get_debugger() -> ArenaDebugger:
    global _debugger
    if _debugger is None:
        _debugger = ArenaDebugger()
    return _debugger
