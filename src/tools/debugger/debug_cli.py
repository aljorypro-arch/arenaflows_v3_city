"""
ArenaScript Debugger CLI
واجهة سطر الأوامر للمصحح (Debugger CLI)

يتيح للمستخدم التحكم في المصحح عبر الأوامر النصية.
"""

import asyncio
from typing import Optional
import sys
import logging

# Ensure src is in path
sys.path.insert(0, '../../..')
from src.tools.debugger.debugger_core import ArenaDebugger, get_debugger

logger = logging.getLogger("ArenaScript.DebugCLI")

class DebugCLI:
    """
    واجهة التحكم (CLI)
    """
    
    def __init__(self, debugger: ArenaDebugger):
        self.debugger = debugger
        self.running = True
        
    async def start_interactive_session(self):
        """Start the interactive loop"""
        print("\n🐞 ArenaScript Debugger Attached 🐞")
        print("Commands: (n)ext, (c)ontinue, (p)rint <var>, (q)uit")
        
        while self.running:
            if self.debugger.paused:
                # Get user input
                try:
                    cmd_line = await asyncio.get_event_loop().run_in_executor(None, input, "debug> ")
                    await self._handle_command(cmd_line.strip())
                except EOFError:
                    self.running = False
            else:
                # Wait for pause or finish
                await asyncio.sleep(0.1)
                
    async def _handle_command(self, cmd_line: str):
        """Process user command"""
        parts = cmd_line.split()
        if not parts: return
        
        cmd = parts[0].lower()
        
        if cmd in ['n', 'next', 's', 'step']:
            self.debugger.step_over()
            
        elif cmd in ['c', 'continue', 'r', 'run']:
            self.debugger.run()
            
        elif cmd in ['p', 'print', 'i', 'inspect']:
            if len(parts) > 1:
                var_name = parts[1]
                ctx = self.debugger.get_context()
                val = ctx.get(var_name, "Undefined")
                print(f"{var_name} = {val}")
            else:
                print(f"Vars: {self.debugger.get_context()}")
                
        elif cmd in ['q', 'quit', 'exit']:
            print("Detaching debugger...")
            self.debugger.run() # Resume to exit gracefully
            self.running = False
            sys.exit(0)
            
        elif cmd in ['b', 'break']:
            if len(parts) > 1:
                try:
                    line = int(parts[1])
                    self.debugger.set_breakpoint(line)
                except:
                    print("Invalid line number")
            else:
                print(f"Breakpoints: {self.debugger.breakpoints}")
                
        else:
            print("Unknown command. Try: n, c, p <var>, b <line>, q")

# Helper to run CLI in a separate task
async def run_cli(debugger):
    cli = DebugCLI(debugger)
    await cli.start_interactive_session()
