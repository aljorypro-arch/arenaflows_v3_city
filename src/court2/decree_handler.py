"""
⚖️ Sovereign Decree Manager — Modular Component
=============================================
مكون مستقل لإدارة المراسيم السيادية وفصل منطق الأوامر عن المحرك الأساسي.
"""

import logging
from typing import Dict, Any, Callable, Awaitable

logger = logging.getLogger("ArenaFlows.Court.DecreeManager")

class DecreeManager:
    """إدارة وتنفيذ المراسيم السيادية."""
    
    def __init__(self, bus, judges, karma, trigger_queue, context: Dict[str, Any]):
        self.bus = bus
        self.judges = judges
        self.karma = karma
        self.trigger_queue = trigger_queue
        self.context = context  # لتبادل المتغيرات مثل COUNCIL_ACTIVE
        self.commands: Dict[str, Callable[..., Awaitable[None]]] = {}
        self._register_default_commands()

    def _register_default_commands(self):
        """تسجيل الأوامر الافتراضية."""
        self.commands["/status"] = self._cmd_status
        self.commands["/halt"] = self._cmd_halt
        self.commands["/resume"] = self._cmd_resume
        self.commands["/judges"] = self._cmd_judges
        self.commands["/events"] = self._cmd_events
        self.commands["/panic"] = self._cmd_panic
        self.commands["/set_weight"] = self._cmd_set_weight
        self.commands["/help"] = self._cmd_help

    async def execute(self, command_raw: str):
        """تنفيذ المرسوم المستلم."""
        parts = command_raw.strip().split()
        if not parts: return
        
        command = parts[0].lower()
        args = parts[1:]
        
        handler = self.commands.get(command)
        if handler:
            try:
                logger.console(f"⚔️ [DECREE] Executing: {command} {args}")
                await handler(args)
            except Exception as e:
                logger.error(f"❌ Error executing decree {command}: {e}", exc_info=True)
                await self._proclaim(f"❌ Error during execution: {str(e)}")
        else:
            logger.console(f"❓ [DECREE] Unknown command ignored: {command}")
            await self._proclaim(f"❓ Unknown Decree: {command}. Type /help for assistance.")

    async def _proclaim(self, message: str):
        """نشر بلاغ سيادي."""
        await self.bus.publish("court.proclamation", {"message": message}, "Sovereign_Core")

    # --- Command Handlers ---

    async def _cmd_help(self, args):
        """قائمة المساعدة."""
        msg = "📜 **Sovereign Decrees Help Menu**:\n"
        msg += "- `/status`: Show system & council status.\n"
        msg += "- `/halt`: Suspend all court sessions.\n"
        msg += "- `/resume`: Reactivate event monitoring.\n"
        msg += "- `/judges`: List active judges and weights.\n"
        msg += "- `/events`: Show pending trigger queue.\n"
        msg += "- `/set_weight <name> <val>`: Manual karma override.\n"
        msg += "- `/panic`: Emergency halt protocol.\n"
        await self._proclaim(msg)

    async def _cmd_status(self, args):
        is_active = self.context.get("COUNCIL_ACTIVE", False)
        msg = f"Council: {'ACTIVE' if is_active else 'HALTED'} | Judges: {len(self.judges)} | Mode: Event-Driven"
        await self._proclaim(msg)

    async def _cmd_halt(self, args):
        self.context["COUNCIL_ACTIVE"] = False
        await self._proclaim("🚫 COUNCIL HALTED: New sessions suspended.")

    async def _cmd_resume(self, args):
        self.context["COUNCIL_ACTIVE"] = True
        await self._proclaim("⚖️ COUNCIL RESUMED: Event monitoring active.")

    async def _cmd_judges(self, args):
        report = "🏛️ Active Judges Summary:\n"
        for j in self.judges:
            w = await self.karma.get_judge_weight(j.name)
            report += f"- {j.name}: Weight={w:.2f}\n"
        await self._proclaim(report)

    async def _cmd_events(self, args):
        pending = len(self.trigger_queue.event_queue)
        last_time = self.trigger_queue.last_convene_time
        report = f"📊 Event Queue Status:\n"
        report += f"- Pending events: {pending}\n"
        report += f"- Last session: {last_time}\n"
        await self._proclaim(report)

    async def _cmd_panic(self, args):
        self.context["COUNCIL_ACTIVE"] = False
        await self._proclaim("🔥 PANIC PROTOCOL: Halted.")

    async def _cmd_set_weight(self, args):
        if len(args) < 2:
            await self._proclaim("❌ Usage: /set_weight <name> <value>")
            return
        j_name, val = args[0], args[1]
        try:
            await self.karma.update_reputation(j_name, float(val))
            await self._proclaim(f"⚖️ Manual Override: {j_name} weight set to {val}")
        except:
            await self._proclaim("❌ Invalid weight value.")
