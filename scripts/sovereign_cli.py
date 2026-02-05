
import asyncio
import json
import sys
import os
from datetime import datetime
from prompt_toolkit import Application
from prompt_toolkit.filters import has_focus
from prompt_toolkit.layout import Layout, HSplit, VSplit, Window, FormattedTextControl
from prompt_toolkit.widgets import Frame, TextArea
from prompt_toolkit.key_binding import KeyBindings
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich.text import Text
from prompt_toolkit.formatted_text import ANSI
from io import StringIO

# Configuration
IPC_HOST = '127.0.0.1'
IPC_PORT = 9999

class SovereignCLI:
    def __init__(self):
        self.console = Console(file=StringIO(), force_terminal=True)
        self.logs = []
        self.stats = {
            "BTC": "0.0",
            "Balance": "$0.0",
            "Karma": "1.0",
            "Active": "0",
            "Latency": "0ms",
            "Pulses": 0
        }
        self.positions = [] # List of active positions
        self.running = True
        self.last_pulse_time = datetime.now()
        
        # Build UI Components
        self.log_area = TextArea(text="Waiting for heart pulse...", read_only=True)
        self.stats_area = FormattedTextControl(self.render_stats)
        self.pos_area = FormattedTextControl(self.render_positions)
        self.command_input = TextArea(height=1, prompt="📜 Decree > ", multiline=False, accept_handler=self.send_decree)
        
        self.kb = KeyBindings()
        @self.kb.add('c-c')
        @self.kb.add('q', filter=~has_focus(self.command_input))
        def _(event):
            self.running = False
            event.app.exit()

        self.root_container = HSplit([
            VSplit([
                 Frame(Window(content=self.stats_area, height=10), title="🏛️ Sovereign Stats"),
                 Frame(Window(content=self.pos_area, height=10), title="⚔️ Active Positions"),
            ]),
            Frame(self.log_area, title="📡 Live Proclamation Feed"),
            Frame(self.command_input, title="⌨️ Terminal (Enter to send)")
        ])
        
        self.app = Application(layout=Layout(self.root_container), key_bindings=self.kb, full_screen=True)
        self.ipc_writer = None

    def send_decree(self, buffer):
        """Sends a command (decree) to the Engine's heart."""
        command = buffer.text.strip()
        if command and self.ipc_writer:
            decree_data = {
                "topic": "decree.execute",
                "payload": {"command": command},
                "sender": "CLI",
                "timestamp": datetime.now().isoformat()
            }
            # البث العكسي إلى القلب
            message = (json.dumps(decree_data) + "\n").encode()
            self.ipc_writer.write(message)
            self.add_log(f"⚔️ Decree Issued: {command}")
            buffer.text = "" # Clear input
        return True

    def render_stats(self):
        """Generates the stats table using Rich."""
        table = Table(show_header=True, header_style="bold magenta", expand=True, box=None)
        table.add_column("Asset", justify="center")
        table.add_column("Value", justify="center", style="bold yellow")
        
        table.add_row("BTC/USDT", self.stats["BTC"])
        table.add_row("Balance", self.stats["Balance"])
        table.add_row("Karma", self.stats["Karma"])
        
        # Pulse Indicator & Latency
        since_last = (datetime.now() - self.last_pulse_time).total_seconds()
        pulse_icon = "🟢" if since_last < 5 else "🔴"
        latency = self.stats.get("Latency", "0ms")
        p_count = self.stats.get("Pulses", 0)
        
        # Capture rich output and convert to ANSI for prompt-toolkit
        console = Console(width=50, file=StringIO(), force_terminal=True, color_system="standard")
        console.print(table)
        console.print(f"\n[bold white]Pulse:[/bold white] {pulse_icon} ({since_last:.1f}s ago)")
        console.print(f"[bold cyan]Latency:[/bold cyan] {latency} | [bold blue]Count:[/bold blue] {p_count}")
        return ANSI(console.file.getvalue())

    def render_positions(self):
        """Generates the position table using Rich."""
        table = Table(show_header=True, header_style="bold green", expand=True, box=None)
        table.add_column("Side", justify="center")
        table.add_column("Entry", justify="center")
        table.add_column("PnL", justify="center")
        
        if not self.positions:
            table.add_row("---", "---", "---")
        else:
            for p in self.positions:
                side = f"[cyan]{p['side']}[/cyan]" if p['side'] == "LONG" else f"[magenta]{p['side']}[/magenta]"
                pnl = f"[green]+{p['pnl']}%[/green]" if p['pnl'] > 0 else f"[red]{p['pnl']}%[/red]"
                table.add_row(side, str(p['entry']), pnl)
        
        console = Console(width=50, file=StringIO(), force_terminal=True, color_system="standard")
        console.print(table)
        return ANSI(console.file.getvalue())

    async def connect_to_heart(self):
        """Connects to the MessageBus IPC Server."""
        try:
            self.add_log("🔍 Attempting to connect to heart...")
            reader, writer = await asyncio.open_connection(IPC_HOST, IPC_PORT)
            self.ipc_writer = writer
            self.add_log("🟢 SUCCESS: Connected to Sovereign Heart.")
            self.app.invalidate()
            
            while self.running:
                # نستخدم timeout لتجنب التعليق اللانهائي
                try:
                    line = await asyncio.wait_for(reader.readline(), timeout=10.0)
                    if not line: 
                        self.add_log("🔌 Heart socket closed by server.")
                        break
                    
                    # Log raw pulse for debugging
                    event = json.loads(line.decode())
                    self.process_event(event)
                    self.app.invalidate()
                except asyncio.TimeoutError:
                    # Heart check: if nothing for 10s, it's a bit suspicious
                    # but we keep waiting unless we want to reconnect
                    pass
                except Exception as e:
                    self.add_log(f"⚠️ Pulse Error: {e}")
                    
        except Exception as e:
            self.ipc_writer = None
            self.add_log(f"🔴 Connection Failed: {e}")
            await asyncio.sleep(5)
            if self.running:
                asyncio.create_task(self.connect_to_heart())

    def process_event(self, event):
        """Processes events from the MessageBus."""
        topic = event.get("topic")
        payload = event.get("payload", {})
        self.last_pulse_time = datetime.now()
        self.stats["Pulses"] += 1
        
        # Calculate Latency (Sovereign Speed Check)
        try:
            event_ts_str = event.get("timestamp")
            if event_ts_str:
                event_ts = datetime.fromisoformat(event_ts_str)
                diff = (datetime.now() - event_ts).total_seconds() * 1000
                self.stats["Latency"] = f"{int(diff)}ms"
        except:
            pass

        # 💰 Update Stats
        if "market" in topic:
            price = payload.get('close', payload.get('price'))
            if price:
                self.stats["BTC"] = f"{price}"
        elif topic == "court.proclamation":
            msg = payload.get("message", "---")
            self.add_log(f"⚖️ {msg}")
        elif topic == "karma.update":
            self.stats["Karma"] = f"{payload.get('karma', '1.0')}"
        elif topic == "monitor.update":
             balance = payload.get("balance")
             if balance:
                 self.stats["Balance"] = f"${balance}"
        elif topic == "monitor.positions":
             self.positions = payload.get("positions", [])
        elif topic == "court.session_report":
             # 🧠 Show internal dialogue (Aggression Check)
             result = payload.get("result", {})
             action = result.get("action")
             score = result.get("score", 0)
             self.add_log(f"🏛️ Council: {action} (Score: {score:.1f})")
             
             # Show judge comments summary
             votes = payload.get("votes", [])
             for v in votes:
                 if v['dir'] != "WAIT":
                     self.add_log(f"  └─ {v['judge']}: {v['dir']} - {v['comment']}")
        elif topic not in ["market.ohlcv", "chronos.set_sim_time", "system.heartbeat", "decree.execute"]:
             # Log only important system pulses (Quiet professional mode)
             self.add_log(f"🌀 {topic}")
            
    def add_log(self, msg):
        now = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{now}] {msg}")
        if len(self.logs) > 50: self.logs.pop(0)
        self.log_area.text = "\n".join(self.logs)

    async def refresh_loop(self):
        """Forces UI refresh every second to keep clocks/timers alive."""
        while self.running:
            await asyncio.sleep(1)
            self.app.invalidate()

    async def run(self):
        asyncio.create_task(self.connect_to_heart())
        asyncio.create_task(self.refresh_loop())
        await self.app.run_async()

if __name__ == "__main__":
    cli = SovereignCLI()
    asyncio.run(cli.run())
