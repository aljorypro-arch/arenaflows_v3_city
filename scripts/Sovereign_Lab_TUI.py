"""
🏛️ SOVEREIGN FORENSIC LAB — TUI (Terminal User Interface)
============================================================
واجهة تفاعلية مستقلة لـ Sovereign Lab بأسلوب Trinity Rescue Kit.
يستورد SovereignLab class فقط من القلب — لا يُعدِّل فيه شيئاً.

التشغيل:
    python scripts/Sovereign_Lab_TUI.py

للعودة للقديم احذف هذا الملف فقط.
"""
import os
import sys
import asyncio
import json

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.dirname(__file__))

from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout.containers import HSplit, VSplit, Window, FloatContainer, Float
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.layout.layout import Layout
from prompt_toolkit.layout.dimension import D
from prompt_toolkit.styles import Style
from prompt_toolkit.formatted_text import HTML, merge_formatted_text
from prompt_toolkit.widgets import Dialog, Button, Label, TextArea

# استيراد القلب
try:
    from Sovereign_Lab import SovereignLab
    CORE_OK = True
except ImportError as e:
    CORE_OK = False
    CORE_ERR = str(e)


# ──────────────────────────────────────────────
# THEME — SOVEREIGN DARK
# ──────────────────────────────────────────────
SOVEREIGN_STYLE = Style.from_dict({
    # خلفية الشاشة
    "screen":           "bg:#0a0a0f #00ff88",
    # الهيدر
    "header":           "bg:#001a0a bold #00ff88",
    "header-title":     "bg:#001a0a bold #00ffcc",
    "header-sub":       "bg:#001a0a #005533",
    # القائمة الجانبية
    "sidebar":          "bg:#050510 #00cc66",
    "sidebar-border":   "#003322",
    # عنصر مختار
    "selected":         "bg:#003322 bold #00ff88 reverse",
    "unselected":       "bg:#050510 #007744",
    # لوحة المعلومات
    "panel":            "bg:#080815 #00aa55",
    "panel-border":     "#002211",
    "panel-title":      "bold #00ffcc",
    "panel-key":        "#005533",
    "panel-val":        "#00cc66",
    # الفوتر
    "footer":           "bg:#001a0a #004422",
    "footer-key":       "bg:#001a0a bold #00ff88",
    "footer-sep":       "bg:#001a0a #00cc66",
    # الحالة
    "status-ok":        "bold #00ff88",
    "status-warn":      "bold #ffaa00",
    "status-err":       "bold #ff4444",
    # مربع الإدخال
    "input-label":      "#00cc66",
    "text-area":        "bg:#0a0a12 #00cc66",
})


# ──────────────────────────────────────────────
# SOVEREIGN TUI APP
# ──────────────────────────────────────────────
class SovereignTUI:
    """الواجهة التفاعلية السيادية — مستقلة."""

    def __init__(self):
        self.lab = SovereignLab() if CORE_OK else None
        self.plugins: list[dict] = self._load_plugins()

        # ── القوائم الرئيسية ──
        self.main_menu = [
            ("[1]  Show Registered Plugins     ",  self._screen_plugins),
            ("[2]  Run a Plugin                ",  self._screen_run),
            ("[3]  Ingest Script (Absorb)       ",  self._screen_ingest),
            ("[4]  Find Plugin (Semantic Search)",  self._screen_find),
            ("[5]  Archive Originals            ",  self._screen_archive),
            ("[6]  Launch Sovereign Web Portal  ",  self._screen_web),
            ("[7]  Git Snapshot                 ",  self._screen_snapshot),
            ("[Q]  Exit                         ",  self._quit),
        ]
        self.selected_main = 0

        # ── Snapshot state ──
        self.last_snapshot_msg = "Sovereign Manual Sync"
        self.snapshot_input_mode = False
        self.snapshot_input_text = ""

        # ── Plugin submenu ──
        self.plugin_selected = 0
        self.current_screen = "main"   # main | plugins | run | ingest | find | output
        self.output_text = ""
        self.input_val = ""
        self.input_label = ""
        self.input_callback = None
        self.show_input = False

        # ── Key bindings ──
        self.kb = KeyBindings()
        self._bind_keys()

        # ── Layout ──
        self.app = self._build_app()

    # ─────────────────────────────────────────
    # DATA HELPERS
    # ─────────────────────────────────────────
    def _load_plugins(self) -> list[dict]:
        registry_path = os.path.join(PROJECT_ROOT, "data", "lab_plugin_registry.json")
        if not os.path.exists(registry_path):
            return []
        try:
            with open(registry_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [
                {"id": pid, **pdata}
                for pid, pdata in data.get("plugins", {}).items()
            ]
        except Exception:
            return []

    def _reload_plugins(self):
        self.plugins = self._load_plugins()
        if self.lab:
            self.lab.registry = self.lab._load_registry()

    # ─────────────────────────────────────────
    # LAYOUT BUILDERS
    # ─────────────────────────────────────────
    def _get_header(self):
        line1 = "  SOVEREIGN FORENSIC LABORATORY  v1.0-TUI"
        line2 = "-" * 60
        status = f"  Plugins: {len(self.plugins)} | CORE: {'[ONLINE]' if CORE_OK else '[OFFLINE]'}"
        return HTML(
            f"<header-title>{line1}</header-title>\n"
            f"<header>{status}</header>\n"
            f"<header-sub>{line2}</header-sub>"
        )

    def _get_footer(self):
        if self.current_screen == "main":
            return HTML(
                "<footer-key> UP/DOWN </footer-key><footer-sep> Navigate   </footer-sep>"
                "<footer-key> ENTER </footer-key><footer-sep> Select   </footer-sep>"
                "<footer-key> Q </footer-key><footer-sep> Quit </footer-sep>"
            )
        elif self.current_screen == "plugins":
            return HTML(
                "<footer-key> UP/DOWN </footer-key><footer-sep> Navigate   </footer-sep>"
                "<footer-key> ENTER </footer-key><footer-sep> Run Plugin   </footer-sep>"
                "<footer-key> ESC </footer-key><footer-sep> Back </footer-sep>"
            )
        else:
            return HTML("<footer-key> ESC </footer-key><footer-sep> Back to Main Menu </footer-sep>")

    def _get_main_menu_text(self):
        if self.snapshot_input_mode:
            safe_text = self.snapshot_input_text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            return [
                HTML("<panel-title>\n  [ GIT SNAPSHOT ]\n</panel-title>"),
                HTML("<panel>  ------------------------------------\n</panel>"),
                HTML("<panel>  Type snapshot message, then ENTER to save\n</panel>"),
                HTML("<panel>  ESC to cancel\n</panel>"),
                HTML("<panel>  ------------------------------------\n</panel>"),
                HTML(f"<panel-title>  &gt; {safe_text}_</panel-title>"),
            ]
        lines = []
        for i, (label, _) in enumerate(self.main_menu):
            if i == self.selected_main:
                lines.append(HTML(f"<selected>  > {label}</selected>"))
            else:
                lines.append(HTML(f"<unselected>    {label}</unselected>"))
        return lines

    def _get_plugins_text(self):
        if not self.plugins:
            return [HTML("<status-warn>  [!] No plugins registered yet.</status-warn>")]
        lines = []
        for i, p in enumerate(self.plugins):
            name = p.get("name", p["id"]).upper()
            ver = p.get("version", "?")[:20]
            date = p.get("registered_at", "")[:10]
            modes = ", ".join(p.get("modes", []))
            if i == self.plugin_selected:
                lines.append(HTML(
                    f"<selected>  ❯ [{i+1:>2}] {name:<35} {ver:<22} {date}</selected>"
                ))
            else:
                lines.append(HTML(
                    f"<unselected>     [{i+1:>2}] {name:<35} {ver:<22} {date}</unselected>"
                ))
            if modes and i == self.plugin_selected:
                lines.append(HTML(f"<panel-key>         Modes: {modes}</panel-key>"))
        return lines

    def _get_output_text(self):
        if not self.output_text:
            return [HTML("<panel>  Waiting for execution...</panel>")]
        lines = self.output_text.split("\n")
        result = []
        for line in lines[-40:]:
            safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            if "SUCCESS" in safe or "OK" in safe or "PASS" in safe:
                result.append(HTML(f"<status-ok>  {safe}</status-ok>"))
            elif "ERROR" in safe or "FAIL" in safe:
                result.append(HTML(f"<status-err>  {safe}</status-err>"))
            elif "WARN" in safe or "DEGRADED" in safe or "SKIP" in safe:
                result.append(HTML(f"<status-warn>  {safe}</status-warn>"))
            else:
                result.append(HTML(f"<panel>  {safe}</panel>"))
        return result

    def _render_lines(self, lines):
        def _text():
            parts = []
            for line in lines:
                if hasattr(line, "__pt_formatted_text__"):
                    parts.append(line)
                else:
                    parts.append(("", str(line)))
                parts.append(("", "\n"))
            return parts
        return FormattedTextControl(lambda: lines)

    # ─────────────────────────────────────────
    # KEY BINDINGS
    # ─────────────────────────────────────────
    def _bind_keys(self):
        kb = self.kb

        @kb.add("up", eager=True)
        def _up(event):
            if self.current_screen == "main":
                self.selected_main = max(0, self.selected_main - 1)
            elif self.current_screen == "plugins":
                self.plugin_selected = max(0, self.plugin_selected - 1)

        @kb.add("down", eager=True)
        def _down(event):
            if self.current_screen == "main":
                self.selected_main = min(len(self.main_menu) - 1, self.selected_main + 1)
            elif self.current_screen == "plugins":
                self.plugin_selected = min(len(self.plugins) - 1, self.plugin_selected + 1)

        @kb.add("enter", eager=True)
        def _enter(event):
            if self.snapshot_input_mode:
                self._execute_snapshot()
                return
            if self.show_input:
                return
            if self.current_screen == "main":
                _, fn = self.main_menu[self.selected_main]
                fn()
            elif self.current_screen == "plugins":
                self._run_selected_plugin()

        @kb.add("escape", eager=True)
        def _esc(event):
            if self.snapshot_input_mode:
                self.snapshot_input_mode = False
                self.snapshot_input_text = ""
            elif self.show_input:
                self.show_input = False
                self.input_val = ""
            elif self.current_screen != "main":
                self.current_screen = "main"
            else:
                self._quit()

        @kb.add("q", eager=True)
        @kb.add("Q", eager=True)
        def _quit_key(event):
            if self.snapshot_input_mode:
                self.snapshot_input_text += "q"
            elif not self.show_input:
                self._quit()

        @kb.add("r", eager=True)
        @kb.add("R", eager=True)
        def _refresh(event):
            if self.snapshot_input_mode:
                self.snapshot_input_text += "r"
            else:
                self._reload_plugins()

        # ── Snapshot text input ──
        @kb.add("backspace", eager=True)
        def _backspace(event):
            if self.snapshot_input_mode and self.snapshot_input_text:
                self.snapshot_input_text = self.snapshot_input_text[:-1]

        # alphanumeric + space for snapshot input
        _CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -_."
        for _ch in _CHARS:
            def _make_char_handler(c):
                @kb.add(c, eager=True)
                def _char(event, _c=c):
                    if self.snapshot_input_mode:
                        self.snapshot_input_text += _c
            _make_char_handler(_ch)

    # ─────────────────────────────────────────
    # SCREEN ACTIONS
    # ─────────────────────────────────────────
    def _screen_plugins(self):
        self._reload_plugins()
        self.current_screen = "plugins"

    def _run_selected_plugin(self):
        if not self.plugins or not CORE_OK:
            return
        p = self.plugins[self.plugin_selected]
        plugin_id = p["id"]
        self.current_screen = "output"
        self.output_text = f"Running: {plugin_id.upper()}...\n"

        async def _run():
            import io
            buf = io.StringIO()
            old_stdout = sys.stdout
            sys.stdout = buf
            try:
                await self.lab.run_plugin(plugin_id, {})
            finally:
                sys.stdout = old_stdout
            self.output_text = buf.getvalue() or "✅ Execution complete — no text output."

        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.ensure_future(_run())
            else:
                asyncio.run(_run())
        except Exception as e:
            self.output_text = f"ERROR: {e}"

    def _screen_run(self):
        self._reload_plugins()
        self.current_screen = "plugins"

    def _screen_ingest(self):
        self.current_screen = "output"
        self.output_text = (
            "[INGEST] Absorb a script into a Sovereign Plugin\n\n"
            "  Usage (run in a separate terminal):\n"
            "  python scripts/Sovereign_Lab.py ingest <script_path> --method mot\n\n"
            "  Example:\n"
            "  python scripts/Sovereign_Lab.py ingest tests/my_script.py --method mot\n\n"
            "  NOTE: Ingest calls Ollama — run it separately to avoid blocking."
        )

    def _screen_find(self):
        self.current_screen = "output"
        self.output_text = (
            "[FIND] Semantic Plugin Search\n\n"
            "  Usage (run in a separate terminal):\n"
            "  python scripts/Sovereign_Lab.py find <your query>\n\n"
            "  Example:\n"
            "  python scripts/Sovereign_Lab.py find analyze judge performance"
        )

    def _screen_archive(self):
        self.current_screen = "output"
        if not CORE_OK:
            self.output_text = f"ERROR: Core unavailable: {CORE_ERR}"
            return
        self.output_text = "Running archive..."
        try:
            asyncio.run(self.lab.archive_original())
            self.output_text = "[OK] Archive complete.\nAll original files moved to relicts/based_plugin."
        except Exception as e:
            self.output_text = f"ERROR archiving: {e}"

    def _screen_web(self):
        self.current_screen = "output"
        self.output_text = (
            "[WEB] Sovereign Web Portal\n\n"
            "  Run in a SEPARATE terminal:\n"
            "  python scripts/Sovereign_Lab.py web\n\n"
            "  Then open your browser at:\n"
            "  http://127.0.0.1:5000\n\n"
            "  NOTE: The web server runs continuously — do not run it here."
        )

    def _screen_snapshot(self):
        """فتح نمط الإدخال لـ Git Snapshot."""
        self.snapshot_input_text = self.last_snapshot_msg
        self.snapshot_input_mode = True

    def _execute_snapshot(self):
        """تنفيذ Git Snapshot وحفظ الاسم."""
        msg = self.snapshot_input_text.strip() or self.last_snapshot_msg
        self.last_snapshot_msg = msg
        self.snapshot_input_mode = False
        self.current_screen = "output"
        self.output_text = f"Running Git Snapshot: '{msg}'...\n"
        import subprocess
        snap_script = os.path.join(PROJECT_ROOT, "scripts", "sovereign_snapshot.py")
        try:
            if os.path.exists(snap_script):
                result = subprocess.run(
                    [sys.executable, snap_script, msg],
                    capture_output=True, text=True, timeout=30
                )
                out = result.stdout.strip() or result.stderr.strip()
                self.output_text = f"[OK] Snapshot saved: '{msg}'\n\n{out}"
            else:
                # fallback: direct git
                result = subprocess.run(
                    ["git", "-C", PROJECT_ROOT, "add", "-A"],
                    capture_output=True, text=True, timeout=15
                )
                result2 = subprocess.run(
                    ["git", "-C", PROJECT_ROOT, "commit", "-m", msg],
                    capture_output=True, text=True, timeout=15
                )
                out = (result2.stdout + result2.stderr).strip()
                self.output_text = f"[OK] Git commit: '{msg}'\n\n{out}"
        except Exception as e:
            self.output_text = f"ERROR: {e}"

    def _quit(self):
        self.app.exit()

    def _get_plugin_detail(self) -> list:
        """لوحة تفاصيل الـ Plugin المحدد حالياً."""
        if not self.plugins or self.current_screen not in ("plugins",):
            lines = [
                HTML("<panel-title>\n  [ SOVEREIGN LAB ]\n</panel-title>"),
                HTML("<panel>  Navigate the menu to view\n</panel>"),
                HTML("<panel>  plugin details here.\n</panel>"),
            ]
            return lines

        p = self.plugins[self.plugin_selected] if self.plugins else {}
        name    = p.get("name",   p.get("id", "?")).upper()
        ver     = p.get("version", "?")
        date    = p.get("registered_at", "")[:19].replace("T", " ")
        method  = p.get("extraction_method", "N/A")
        sources = p.get("sources", [])
        modes   = p.get("modes", [])
        orig    = p.get("original_file", "N/A")
        plugin_file = os.path.basename(p.get("plugin_file", "N/A"))

        lines = [
            HTML(f"<panel-title>\n  [ PLUGIN DETAILS ]\n</panel-title>"),
            HTML(f"<panel>  ------------------------------------\n</panel>"),
            HTML(f"<panel-title>  {name}\n</panel-title>"),
            HTML(f"<panel>  ------------------------------------\n</panel>"),
            HTML(f"<panel-key>  Version    : </panel-key><panel-val>{ver}\n</panel-val>"),
            HTML(f"<panel-key>  Registered : </panel-key><panel-val>{date}\n</panel-val>"),
            HTML(f"<panel-key>  Method     : </panel-key><panel-val>{method}\n</panel-val>"),
            HTML(f"<panel-key>  File       : </panel-key><panel-val>{plugin_file}\n</panel-val>"),
            HTML(f"<panel>  \n</panel>"),
        ]

        if modes:
            lines.append(HTML("<panel-key>  Modes:\n</panel-key>"))
            for m in modes:
                lines.append(HTML(f"<panel-val>    - {m}\n</panel-val>"))
            lines.append(HTML("<panel>  \n</panel>"))

        if sources:
            lines.append(HTML("<panel-key>  Sources:\n</panel-key>"))
            for s in sources:
                short = os.path.basename(s)
                lines.append(HTML(f"<panel-val>    - {short}\n</panel-val>"))
        elif orig and orig != "N/A":
            lines.append(HTML("<panel-key>  Original:\n</panel-key>"))
            short_orig = orig.split("/")[-1].split("\\")[-1]
            lines.append(HTML(f"<panel-val>    {short_orig}\n</panel-val>"))

        lines.append(HTML("<panel>  \n</panel>"))
        lines.append(HTML("<panel>  Press ENTER to run\n</panel>"))
        lines.append(HTML("<panel>  Press ESC to go back\n</panel>"))

        return lines

    # ─────────────────────────────────────────
    # BUILD APP
    # ─────────────────────────────────────────
    def _build_app(self) -> Application:

        def get_header():
            return merge_formatted_text([self._get_header(), HTML("\n")])

        def get_body_left():
            lines = []
            if self.current_screen == "main":
                lines = self._get_main_menu_text()
            elif self.current_screen == "plugins":
                header = [HTML("<panel-title>\n  [PLUGINS]  Registered Sovereign Plugins\n</panel-title>")]
                lines = header + self._get_plugins_text()
            else:
                header = [HTML("<panel-title>\n  [OUTPUT]  Execution Result -- ESC to Go Back\n</panel-title>")]
                lines = header + self._get_output_text()
            parts = []
            for line in lines:
                parts.append(line)
                parts.append(HTML("\n"))
            return merge_formatted_text(parts)

        def get_detail_panel():
            lines = self._get_plugin_detail()
            parts = []
            for line in lines:
                parts.append(line)
            return merge_formatted_text(parts)

        def get_footer():
            return self._get_footer()

        left_win = Window(
            content=FormattedTextControl(get_body_left, focusable=True),
            style="class:screen",
            width=D(weight=8),   # Fibonacci 8  ≈ 61.5% of flexible space
        )

        # فاصل عمودي
        separator = Window(width=1, char="|", style="class:sidebar-border")

        detail_win = Window(
            content=FormattedTextControl(get_detail_panel),
            style="class:panel",
            width=D(weight=5),   # Fibonacci 5  ≈ 38.5% of flexible space
        )

        body_split = VSplit([left_win, separator, detail_win])

        header_win = Window(
            content=FormattedTextControl(get_header),
            height=3,
            style="class:header",
        )

        footer_win = Window(
            content=FormattedTextControl(get_footer),
            height=1,
            style="class:footer",
        )

        root = HSplit([
            header_win,
            Window(height=1, char="─", style="class:sidebar-border"),  # Fibonacci 1
            body_split,
            Window(height=1, char="─", style="class:sidebar-border"),  # Fibonacci 1
            footer_win,
        ])  # Heights: 3 + 1 + body + 1 + 1 = Fibonacci (3,1,1,1) pattern

        layout = Layout(root, focused_element=left_win)

        return Application(
            layout=layout,
            key_bindings=self.kb,
            style=SOVEREIGN_STYLE,
            full_screen=True,
            mouse_support=True,
            refresh_interval=0.5,
        )


    def run(self):
        if not CORE_OK:
            print(f"ERROR: Could not load SovereignLab: {CORE_ERR}")
            print("Make sure to run from project root:")
            print("  python scripts/Sovereign_Lab_TUI.py")
            sys.exit(1)
        self.app.run()


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
if __name__ == "__main__":
    tui = SovereignTUI()
    tui.run()
