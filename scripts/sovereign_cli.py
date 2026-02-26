
import asyncio
import json
import sys
import os
import argparse
from datetime import datetime, timedelta
from prompt_toolkit import Application
from prompt_toolkit.filters import has_focus
from prompt_toolkit.layout import Layout, HSplit, VSplit, Window, FormattedTextControl
from prompt_toolkit.widgets import Frame, TextArea
from prompt_toolkit.key_binding import KeyBindings
from rich.console import Console
from rich.table import Table
from rich.text import Text
from prompt_toolkit.formatted_text import ANSI
from io import StringIO
import psutil
try:
    import winsound
except ImportError:
    winsound = None
import plotext as plt


# Configuration
IPC_HOST = '127.0.0.1'
IPC_PORT = 9999
TIMEFRAME_MINUTES = 15

class SovereignCLI:
    def __init__(self):
        self.console = Console(file=StringIO(), force_terminal=True)
        self.logs = []
        self.stats = {
            "BTC": "0.0",
            "BTC_PREV": "0.0",   # ✅ تحسين 1: تتبع السعر السابق
            "Balance": "$0.0",
            "Karma": "1.0",
            "Latency": "0ms",
            "Pulses": 0
        }
        # Session stats
        self.session = {
            "trades": 0,
            "wins": 0,
            "losses": 0,
            "pnl": 0.0,
            "last_signal": "---",
            "swings": 0,
        }
        
        # ✅ تعيين سجل المحكمة
        self.court_history = []
        
        # Structure Tracking (Swings)
        self.structure = {
            "last_high": 0.0,
            "last_low": 0.0
        }

        # ✅ تحسين: قائمة الأحداث الأخيرة للعرض
        self.event_history = []
        self.last_verdict = "WAIT"
        self.last_verdict_score = 0.0
        
        # System Health (CPU/RAM)
        self.system = {
            "cpu": 0.0,
            "ram": 0.0
        }

        # Chart Data
        self.chart_data = {
            "dates": [],
            "Open": [],
            "High": [],
            "Low": [],
            "Close": []
        }

        self.positions = []
        self.running = True
        self.start_time = datetime.now()
        self.last_pulse_time = datetime.now()
        self.last_heartbeat_log = datetime.now() - timedelta(minutes=5)  # ✅ تحسين 3

        # Build UI Components
        self.log_area = TextArea(text="Waiting for heart pulse...", read_only=True, focusable=False)
        self.stats_area     = FormattedTextControl(self.render_stats, focusable=False)
        self.session_area   = FormattedTextControl(self.render_session, focusable=False)
        self.pos_area       = FormattedTextControl(self.render_positions, focusable=False)
        self.chart_area     = FormattedTextControl(self.render_chart, focusable=False)
        self.event_view_area = FormattedTextControl(self.render_event_view, focusable=False) # ✅ قسم جديد
        self.command_input  = TextArea(height=None, prompt="📜 Decree > ", multiline=False, accept_handler=self.send_decree, focusable=True)

        self.kb = KeyBindings()
        @self.kb.add('c-c')
        @self.kb.add('q', filter=~has_focus(self.command_input))
        def _(event):
            self.running = False
            event.app.exit()

        @self.kb.add('tab')
        @self.kb.add('escape')
        def _(event):
            """العودة للـ Terminal فوراً."""
            event.app.layout.focus(self.command_input)

        from prompt_toolkit.layout.dimension import Dimension
        self.root_container = HSplit([
            Frame(Window(content=self.chart_area, height=Dimension(min=6, weight=3)), title="📊 Sovereign Live Chart"),
            
            # 🏛️ الصف الأوسط - الإحصائيات (ارتفاع ثابت تقريباً أو وزن متوسط)
            VSplit([
                Frame(Window(content=self.stats_area,   height=Dimension(min=4, weight=1)), title="🏛️ Sovereign Stats"),
                Frame(Window(content=self.session_area, height=Dimension(min=4, weight=1)), title="⚖️ Session & Judges"),
                Frame(Window(content=self.pos_area,     height=Dimension(min=4, weight=1)), title="⚔️ Active Positions"),
            ]),
            
            # 📜 قسم الأحداث والقرارات
            Frame(Window(content=self.event_view_area, height=Dimension(min=3, weight=1)), title="📜 Event & Immediate Verdict"),
            
            # 📡 سجل التصريحات (Live Feed)
            Frame(self.log_area, height=Dimension(min=3, weight=1), title="📡 Live Proclamation Feed"),
            
            # ⌨️ التيرمينال
            Frame(self.command_input, height=Dimension(min=5, weight=2), title="⌨️ Terminal (Enter to send)")
        ])

        self.app = Application(
            layout=Layout(self.root_container, focused_element=self.command_input),
            key_bindings=self.kb,
            full_screen=True,
            mouse_support=True
        )

        # ✅ مفتاح إضافي للتركيز السريع بالماوس أو الكيبورد
        @self.kb.add('f1')
        def _(event):
            event.app.layout.focus(self.command_input)
        self.ipc_writer = None
        
        # ✅ مزامنة الحالة البدائية من ملف المونيتور
        self.load_initial_state()

    # ─────────────────────────────────────────────────────────────
    def send_decree(self, buffer):
        command = buffer.text.strip()
        if command and self.ipc_writer:
            decree_data = {
                "topic": "decree.execute",
                "payload": {"command": command},
                "sender": "CLI",
                "timestamp": datetime.now().isoformat()
            }
            message = (json.dumps(decree_data) + "\n").encode()
            self.ipc_writer.write(message)
            self.add_log(f"⚔️ Decree Issued: {command}")
            buffer.text = ""
        return True

    def load_initial_state(self):
        """تحميل آخر البيانات المسجلة لتجنب الشارت الفارغ."""
        try:
            path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../src/lab/monitor.json"))
            if os.path.exists(path):
                with open(path, "r") as f:
                    data = json.load(f)
                    h = data.get("history", [])[-60:]
                    for candle in h:
                        o, hi, lo, c = candle.get("open"), candle.get("high"), candle.get("low"), candle.get("close")
                        if all(v is not None for v in [o, hi, lo, c]):
                            # ✅ تحويل الوقت إلى التوقيت المحلي للسيادة (+3 ساعات)
                            dt = datetime.fromisoformat(candle["time"]) + timedelta(hours=3)
                            self.chart_data["dates"].append(dt.strftime("%H:%M"))
                            self.chart_data["Open"].append(float(o))
                            self.chart_data["High"].append(float(hi))
                            self.chart_data["Low"].append(float(lo))
                            self.chart_data["Close"].append(float(c))
                    
                    bal = data.get("balance", [])
                    if bal:
                        self.stats["Balance"] = f"${float(bal[-1]['usdt']):,.2f}"
                    
                    # تحميل الأوزان الابتدائية
                    self.judge_weights = data.get("weights", {})
        except Exception:
            pass

    # ─────────────────────────────────────────────────────────────
    def _next_15m_info(self):
        """حساب الوقت المتبقي ونسبة الاكتمال للشمعة 15m."""
        now = datetime.now()
        minutes_in_period = now.minute % TIMEFRAME_MINUTES
        seconds_total = minutes_in_period * 60 + now.second
        total_seconds = TIMEFRAME_MINUTES * 60
        remaining = total_seconds - seconds_total
        pct_done = seconds_total / total_seconds  # 0.0 → 1.0
        m = int(remaining // 60)
        s = int(remaining % 60)
        return f"{m:02d}m {s:02d}s", pct_done

    def _progress_bar(self, pct: float, width: int = 20) -> str:
        """✅ تحسين 2: شريط تقدم ASCII."""
        filled = int(pct * width)
        empty = width - filled
        return "█" * filled + "░" * empty

    # ─────────────────────────────────────────────────────────────
    def render_stats(self):
        """🏛️ Sovereign Stats."""
        since_last = (datetime.now() - self.last_pulse_time).total_seconds()
        pulse_icon = "🟢" if since_last < 60 else "🔴"
        pulse_label = f"({since_last:.0f}s ago)" if since_last < 60 else f"⏳ Awaiting candle ({since_last:.0f}s)"

        latency = self.stats.get("Latency", "0ms")
        p_count = self.stats.get("Pulses", 0)
        uptime  = str(datetime.now() - self.start_time).split('.')[0]

        next_str, pct = self._next_15m_info()
        bar = self._progress_bar(pct, width=18)

        # ✅ تحسين 1: لون السعر بناءً على التغيير
        try:
            btc_now  = float(str(self.stats["BTC"]).replace(",", ""))
            btc_prev = float(str(self.stats["BTC_PREV"]).replace(",", ""))
            if btc_now > btc_prev:
                price_color = "green"
                arrow = "▲"
            elif btc_now < btc_prev:
                price_color = "red"
                arrow = "▼"
            else:
                price_color = "yellow"
                arrow = "━"
        except:
            price_color = "yellow"
            arrow = "━"
            btc_now = 0.0

        console = Console(width=48, file=StringIO(), force_terminal=True, color_system="standard")

        table = Table(show_header=True, header_style="bold magenta", expand=True, box=None)
        table.add_column("Field", justify="left",  style="dim")
        table.add_column("Value", justify="right")

        table.add_row("BTC/USDT",
                      f"[{price_color}]{arrow} {self.stats['BTC']}[/{price_color}]")
        table.add_row("Balance",  f"[bold yellow]{self.stats['Balance']}[/bold yellow]")
        table.add_row("Karma",    f"[bold cyan]{self.stats['Karma']}[/bold cyan]")
        console.print(table)

        console.print(f"\n[bold white]Mode:[/bold white]  [bold green]LIVE MONITOR[/bold green] | [bold white]TF:[/bold white] [yellow]{TIMEFRAME_MINUTES}m[/yellow]")
        console.print(f"[bold white]Judge:[/bold white] [cyan]V4 Supreme[/cyan]")
        
        # Structure Tracking
        h_price = f"{self.structure['last_high']:,.0f}" if self.structure['last_high'] > 0 else "---"
        l_price = f"{self.structure['last_low']:,.0f}" if self.structure['last_low'] > 0 else "---"
        console.print(f"[bold dim]Structure:[/bold dim] [green]▲ {h_price}[/green]  |  [red]▼ {l_price}[/red]")
        
        # ✅ تحسين 2: Progress bar
        console.print(f"[bold white]Next 15m:[/bold white] [{bar}] [magenta]{next_str}[/magenta]")
        console.print(f"[bold white]Pulse:[/bold white] {pulse_icon} {pulse_label}")
        
        # System Health
        cpu = self.system['cpu']
        ram = self.system['ram']
        sys_color = "green" if cpu < 50 else ("yellow" if cpu < 80 else "red")
        sys_bar = self._progress_bar(cpu/100.0, 10).replace('█', f'[{sys_color}]█[/{sys_color}]')
        console.print(f"[dim]Lat: {latency} | CPU: {sys_bar} {int(cpu)}% | RAM: {ram:.1f}GB[/dim]")

        return ANSI(console.file.getvalue())

    # ─────────────────────────────────────────────────────────────

    # ─────────────────────────────────────────────────────────────
    def render_chart(self):
        """📊 Sovereign Live Chart (Candlestick)."""
        if not self.chart_data["dates"]:
            return ANSI("\n\n\n\n[dim]Waiting for market data pulse...[/dim]")

        try:
            plt.clf()
            plt.theme("dark")
            # رفع الحجم بشكل كبير لملء الإطار
            plt.plotsize(150, 16) 
            
            indices = list(range(len(self.chart_data["dates"])))
            
            # ✅ فحص سلامة البيانات: التأكد من تساوي أطوال كافة القوائم
            lengths = [len(self.chart_data[k]) for k in ["dates", "Open", "High", "Low", "Close"]]
            if len(set(lengths)) > 1:
                return ANSI(f"\n[red]Chart Sync Error: {lengths}[/red]")

            if len(indices) > 0:
                plt.candlestick(indices, self.chart_data)
                plt.xticks(indices[::5], self.chart_data["dates"][::5])
            
            plt.title("🏛️ Sovereign Strategic View (BTCUSDT 15m)")
            plt.grid(True)
            
            # التقاط المخرجات
            chart_output = plt.build()
            return ANSI(chart_output)
        except Exception as e:
            return ANSI(f"\n[red]Chart Error: {e}[/red]")

    # ─────────────────────────────────────────────────────────────
    def render_session(self):
        """📊 Session Stats + ✅ تحسين 4: Court History."""
        s = self.session
        total = s["wins"] + s["losses"]
        win_rate = (s["wins"] / total * 100) if total > 0 else 0.0
        pnl_color = "green" if s["pnl"] >= 0 else "red"
        pnl_sign  = "+" if s["pnl"] >= 0 else ""

        console = Console(width=48, file=StringIO(), force_terminal=True, color_system="standard")

        table = Table(show_header=True, header_style="bold green", expand=True, box=None)
        table.add_column("Metric",  justify="left",  style="dim")
        table.add_column("Value",   justify="right", style="bold white")
        table.add_row("Trades",      str(s["trades"]))
        table.add_row("Wins",        f"[green]{s['wins']}[/green]")
        table.add_row("Losses",      f"[red]{s['losses']}[/red]")
        table.add_row("Win Rate",    f"[yellow]{win_rate:.1f}%[/yellow]")
        table.add_row("P&L",         f"[{pnl_color}]{pnl_sign}{s['pnl']:.2f} USDT[/{pnl_color}]")
        table.add_row("Swings",      str(s["swings"]))
        table.add_row("Last Signal", f"[cyan]{s['last_signal']}[/cyan]")
        console.print(table)

        # ✅ سجل آخر 5 قرارات للمجلس
        if hasattr(self, 'court_history') and self.court_history:
            console.print("\n[bold dim]── Court History ──[/bold dim]")
            for h in self.court_history[-5:]:
                action = h["action"]
                score  = h["score"]
                t      = h["time"]
                if action == "BUY":
                    ac = f"[green]{action}[/green]"
                elif action == "SELL":
                    ac = f"[red]{action}[/red]"
                else:
                    ac = f"[dim]{action}[/dim]"
                console.print(f"  [dim]{t}[/dim] → {ac} [dim]({score:.1f})[/dim]")

        # ✅ ميزان العدالة: القضاة النشطون وأوزانهم
        weights = getattr(self, "judge_weights", {})
        if weights:
            console.print("\n[bold dim]── Judge Weights (Justice Balance) ──[/bold dim]")
            for j_id, w_list in weights.items():
                if not w_list: continue
                # التعامل مع w_list سواء كانت قائمة أو قيمة مفردة
                curr_w = w_list[-1] if isinstance(w_list, list) else w_list
                # رسم بار صغير للوزن
                bar_w = int(float(curr_w) * 5)
                color = "cyan" if float(curr_w) > 1.0 else "dim"
                console.print(f"  {j_id[:18]:<18} : [{'#'*bar_w}{'.'*(10-bar_w)}] [bold {color}]{curr_w}[/bold {color}]")
        else:
            console.print("\n[dim]⚖️ Justice Balance: Awaiting weights...[/dim]")

        return ANSI(console.file.getvalue())

    # ─────────────────────────────────────────────────────────────
    def render_positions(self):
        """⚔️ Active Positions (Enhanced)."""
        console = Console(width=48, file=StringIO(), force_terminal=True, color_system="standard")
        
        if not self.positions:
            console.print("\n\n[dim]No open positions[/dim]")
        else:
            for p in self.positions:
                side = p.get('side', '???')
                entry = p.get('entry', 0.0)
                amount = p.get('size', p.get('amount', 200)) # افتراضي 200 كما في الرسم
                pnl_usdt = p.get('pnl_usdt', p.get('pnl', 0.0))
                
                side_str = f"[bold green]LONG[/bold green]" if side == "LONG" else f"[bold red]SHORT[/bold red]"
                pnl_color = "green" if pnl_usdt >= 0 else "red"
                pnl_sign = "+" if pnl_usdt >= 0 else ""
                
                # تنسيق مطابق للرسم: Side Amount +PnL USDT
                console.print(f"\n {side_str} {amount}  [{pnl_color}]{pnl_sign}{pnl_usdt:,.2f} USDT[/{pnl_color}]")
        
        return ANSI(console.file.getvalue())

    # ─────────────────────────────────────────────────────────────
    def render_event_view(self):
        """📜 Event List (Left) + Large Verdict Box (Center/Right)."""
        console = Console(width=140, file=StringIO(), force_terminal=True, color_system="standard")
        
        # تقسيم العرض
        v = self.last_verdict
        v_color = "green" if v == "BUY" else ("red" if v == "SELL" else "yellow")
        v_box = f"[{v_color}]╔══════════════════╗[/{v_color}]\n" \
                f"[{v_color}]║    {v:^10}    ║[/{v_color}]\n" \
                f"[{v_color}]╚══════════════════╝[/{v_color}]"
        
        # توليد قائمة الأحداث
        evt_list = []
        for e in self.event_history[-8:]:
            t = e.get("time", "")
            msg = e.get("msg", "")
            evt_list.append(f"[dim]{t}[/dim] {msg}")
        
        evt_str = "\n".join(evt_list) if evt_list else "[dim]Waiting for events...[/dim]"

        # تجميع العرض النهائي (أحداث على اليسار، قرار كبير في المنتصف)
        table = Table(show_header=False, box=None, expand=True)
        table.add_column("Events", width=80)
        table.add_column("Verdict", width=40, justify="center")
        
        table.add_row(evt_str, v_box)
        
        console.print(table)
        return ANSI(console.file.getvalue())

    # ─────────────────────────────────────────────────────────────
    async def connect_to_heart(self):
        try:
            self.add_log("🔍 Attempting to connect to heart...")
            reader, writer = await asyncio.open_connection(IPC_HOST, IPC_PORT)
            self.ipc_writer = writer
            self.add_log("🟢 SUCCESS: Connected to Sovereign Heart.")
            self.app.invalidate()

            while self.running:
                try:
                    line = await asyncio.wait_for(reader.readline(), timeout=10.0)
                    if not line:
                        self.add_log("🔌 Heart socket closed by server.")
                        break
                    event = json.loads(line.decode())
                    self.process_event(event)
                    self.app.invalidate()
                except asyncio.TimeoutError:
                    pass
                except Exception as e:
                    self.add_log(f"⚠️ Pulse Error: {e}")

        except Exception as e:
            self.ipc_writer = None
            self.add_log(f"🔴 Connection Failed: {e}")
            await asyncio.sleep(5)
            if self.running:
                asyncio.create_task(self.connect_to_heart())

    # ─────────────────────────────────────────────────────────────
    def process_event(self, event):
        topic   = event.get("topic")
        payload = event.get("payload", {})
        self.last_pulse_time = datetime.now()
        self.stats["Pulses"] += 1

        # Latency
        try:
            event_ts_str = event.get("timestamp")
            if event_ts_str:
                event_ts = datetime.fromisoformat(event_ts_str)
                diff = (datetime.now() - event_ts).total_seconds() * 1000
                self.stats["Latency"] = f"{int(diff)}ms"
        except:
            pass

        # ── Route Events ──────────────────────────────────────────
        if "market" in topic:
            symbol = payload.get('symbol', '')
            tf = payload.get('timeframe', '')
            if symbol == 'BTCUSDT' or not symbol:
                price = payload.get('close', payload.get('price'))
                if price:
                    # ✅ تحسين 1: حفظ السعر السابق قبل التحديث
                    self.stats["BTC_PREV"] = self.stats["BTC"]
                    self.stats["BTC"] = f"{float(price):,.2f}" if isinstance(price, (int, float)) else str(price)

                if tf == "15m" or tf == "5m":
                    # تحديث بيانات الشارت
                    t_str = payload.get("timestamp")
                    if t_str:
                        # ✅ تحويل الوقت إلى التوقيت المحلي للسيادة (+3 ساعات)
                        dt = datetime.fromisoformat(t_str) + timedelta(hours=3)
                        time_only = dt.strftime("%H:%M")
                        if not self.chart_data["dates"] or self.chart_data["dates"][-1] != time_only:
                            # ✅ ضمان المزامنة: لا تضف إلا إذا كانت كافة البيانات موجودة
                            o, h, l, c = payload.get("open"), payload.get("high"), payload.get("low"), payload.get("close")
                            if all(v is not None for v in [o, h, l, c]):
                                self.chart_data["dates"].append(time_only)
                                self.chart_data["Open"].append(float(o))
                                self.chart_data["High"].append(float(h))
                                self.chart_data["Low"].append(float(l))
                                self.chart_data["Close"].append(float(c))
                            else:
                                logger.debug(f"⚠️ Skipping candle sync due to missing OHLC: {payload}")
                            
                            # الحفاظ على حجم البيانات
                            max_bars = 60
                            if len(self.chart_data["dates"]) > max_bars:
                                 for k in self.chart_data:
                                     self.chart_data[k] = self.chart_data[k][-max_bars:]
                        else:
                            # تحديث آخر شمعة
                            self.chart_data["Open"][-1] = payload.get("open")
                            self.chart_data["High"][-1] = payload.get("high")
                            self.chart_data["Low"][-1] = payload.get("low")
                            self.chart_data["Close"][-1] = payload.get("close")

        elif topic == "court.proclamation":
            self.add_log(f"⚖️ {payload.get('message', '---')}")

        elif topic == "karma.update":
            new_karma = payload.get('karma', '1.0')
            # ✅ إظهار ٚڪر فقط إذا تغيّرت
            if str(new_karma) != str(self.stats["Karma"]):
                self.add_log(f"💫 Karma: {self.stats['Karma']} → {new_karma}")
            self.stats["Karma"] = f"{new_karma}"

        elif topic == "monitor.update":
            balance = payload.get("balance")
            if balance is not None:
                self.stats["Balance"] = f"${float(balance):,.2f}" if isinstance(balance, (int, float)) else f"${balance}"
            
            # ✅ تحديث القضاة من المونيتور
            weights = payload.get("weights")
            if weights:
                self.judge_weights = weights

        elif topic == "monitor.positions":
            self.positions = payload.get("positions", [])

        elif topic == "court.session_report":
            result = payload.get("result", {})
            action = result.get("action", "WAIT")
            score  = result.get("score", 0)
            self.session["last_signal"] = action
            self.session["swings"] += 1
            
            # ✅ تحديث القرار الكبير
            self.last_verdict = action
            self.last_verdict_score = score

            self.court_history.append({
                "time": datetime.now().strftime("%H:%M"),
                "action": action,
                "score": score
            })
            if len(self.court_history) > 5:
                self.court_history.pop(0)

            # ✅ تنبيه صوتي طويل + طباعة مميزة للقرار
            if action != "WAIT" and winsound:
                winsound.Beep(800 if action == "BUY" else 400, 1000)
            
            icon = "🟢" if action == "BUY" else ("🔴" if action == "SELL" else "⏸️")
            if action != "WAIT":
                self.add_log("="*40)
                self.add_log(f"🚨 ACT: {icon} {action} (Score: {score:.1f}) 🚨")
                self.add_log("="*40)
            else:
                self.add_log(f"🏛️ Council: {icon} {action} (Score: {score:.1f})")
                
            votes = payload.get("votes", [])
            for v in votes:
                # إظهار صوت القاضي والتعليق في جميع الحالات لفهم السبب
                direction = v.get('dir', v.get('decision', 'WAIT'))
                comment = v.get('comment', v.get('justification', ''))
                self.add_log(f"  └─ {v.get('judge_id', v.get('judge', '?'))}: {direction} — {comment}")

        elif topic == "trade.filled":
            self.session["trades"] += 1
            pnl = payload.get("pnl", 0.0)
            self.session["pnl"] += pnl
            if pnl > 0:
                self.session["wins"] += 1
                self.add_log(f"✅ TRADE CLOSED +{pnl:.2f} USDT")
            else:
                self.session["losses"] += 1
                self.add_log(f"❌ TRADE CLOSED {pnl:.2f} USDT")

        # ✅ أحداث إضافية مهمة
        elif topic == "swing.detected":
            evt_type = payload.get("type", "SWING")
            price    = payload.get("price", 0)
            
            # Sound alert
            if winsound:
                winsound.Beep(500, 300)
                
            # Update structure
            if "HIGH" in evt_type.upper():
                self.structure["last_high"] = float(price)
            elif "LOW" in evt_type.upper():
                self.structure["last_low"] = float(price)
                
            self.add_log(f"🟡 {evt_type} @ {float(price):,.0f}")

        elif topic == "system.candle_closed":
            tf = payload.get("timeframe", "15m")
            if winsound:
                winsound.Beep(300, 150) # Light tick
            self.add_log(f"🕐 Candle [{tf}] closed")

        elif topic not in [
            "market.ohlcv", "chronos.set_sim_time", "system.heartbeat",
            "decree.execute",
            "court.testimony", "court.verdict", "court.vote",
            "trade.order_status", "agent.state",
            "monitor.update", "karma.update"
        ]:
            self.add_log(f"🌀 {topic}")

    # ─────────────────────────────────────────────────────────────
    # ─────────────────────────────────────────────────────────────
    def add_log(self, msg):
        now = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{now}] {msg}")
        
        # ✅ إضافة للأحداث في القسم السفلي الجديد أيضاً
        self.event_history.append({"time": now, "msg": msg})
        if len(self.event_history) > 20: self.event_history.pop(0)

        # ✅ تحسين: حد 20 حدث مرئي في الفيد القديم
        if len(self.logs) > 20:
            self.logs.pop(0)
        self.log_area.text = "\n".join(self.logs)

    # ─────────────────────────────────────────────────────────────
    async def refresh_loop(self):
        """✅ تحسين 3: نبضة في الفيد كل 5 دقائق (300 ثانية)."""
        while self.running:
            await asyncio.sleep(1)
            
            # Update resources
            self.system['cpu'] = psutil.cpu_percent()
            self.system['ram'] = psutil.virtual_memory().used / (1024 ** 3)
            
            self.app.invalidate()

            # ✅ تحسين 3: طباعة نبضة كل 5 دقائق
            now = datetime.now()
            since_hb = (now - self.last_heartbeat_log).total_seconds()
            if since_hb >= 300:  # كل 5 دقائق
                next_str, _ = self._next_15m_info()
                btc = self.stats.get("BTC", "---")
                karma = self.stats.get("Karma", "---")
                self.add_log(f"💓 BTC: {btc} | Next 15m: {next_str} | Karma: {karma}")
                self.last_heartbeat_log = now
                self.app.invalidate()

    async def run(self):
        asyncio.create_task(self.connect_to_heart())
        asyncio.create_task(self.refresh_loop())
        await self.app.run_async()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ArenaFlows Sovereign Command Center (TUI)")
    parser.add_argument("--host", default="127.0.0.1", help="IPC Host")
    parser.add_argument("--port", type=int, default=9999, help="IPC Port")
    args = parser.parse_args()
    
    # تحديث الإعدادات عالمياً
    IPC_HOST = args.host
    IPC_PORT = args.port
    
    cli = SovereignCLI()
    asyncio.run(cli.run())
