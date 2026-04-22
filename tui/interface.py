"""
NEXUS TUI v2 — Cyberpunk Neural Dashboard
==========================================
"""
import sys, os, time, asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from collections import deque

from rich.console import Console, Group
from rich.layout import Layout
from rich.panel import Panel
from rich.live import Live
from rich.table import Table
from rich.text import Text
from rich.align import Align
from rich.columns import Columns
from rich.rule import Rule
from rich.style import Style
from rich.padding import Padding

# ── Paleta Cyberpunk ─────────────────────────────────
C = {
    "neon":     "#00ffaa",   # verde néon principal
    "cyan":     "#00d4ff",   # azul ciano
    "magenta":  "#ff00cc",   # rosa quente
    "amber":    "#ffaa00",   # alarme
    "red":      "#ff3355",   # erro/crítico
    "dim":      "#555577",   # texto secundário
    "bg_panel": "#0d0d1a",   # fundo dos painéis
    "white":    "#eeeeff",   # texto principal
    "purple":   "#aa44ff",   # acento
}

# ── Animação de onda de pulso ────────────────────────
PULSE_FRAMES = ["◉","◎","○","◎"]
SIGNAL_WAVE  = ["▁","▂","▃","▄","▅","▆","▇","█","▇","▆","▅","▄","▃","▂"]

# ── Barras visuais ───────────────────────────────────
def bar(pct: float, width: int = 16, full: str = "━", empty: str = "╌",
        color_lo: str = C["neon"], color_hi: str = C["red"]) -> Text:
    filled = int(pct / 100 * width)
    color  = color_lo if pct < 60 else C["amber"] if pct < 85 else color_hi
    t = Text()
    t.append(full * filled, style=color)
    t.append(empty * (width - filled), style=C["dim"])
    t.append(f" {pct:.0f}%", style=f"bold {color}")
    return t

def sparkline(values: List[float], width: int = 20) -> str:
    if not values:
        return "╌" * width
    mn, mx = min(values), max(values)
    rng = mx - mn or 1
    chars = " ▁▂▃▄▅▆▇█"
    tail  = values[-width:]
    return "".join(chars[min(8, int((v - mn) / rng * 8))] for v in tail)


class NexusTUI:
    """
    NEXUS TUI v2 — Dashboard Cyberpunk
    Layout 5 painéis:
    ┌─────────────────────────────────────────┐
    │              HEADER (banner)            │
    ├──────────┬──────────────────────────────┤
    │ SYSTEM   │     COGNITIVE CORTEX         │
    │ CORE     │     (thoughts + task)        │
    │          ├──────────────────────────────┤
    │          │     PHANTOM ENGINE           │
    │          │     (stats + sparkline)      │
    ├──────────┴──────────────────────────────┤
    │              STATUS BAR                 │
    └─────────────────────────────────────────┘
    """

    def __init__(self, config: Dict, state: Any):
        self.config     = config
        self.state      = state
        self.console    = Console(highlight=False)
        self.start_time = datetime.now()
        self.frame      = 0
        self.tps_hist   = deque(maxlen=40)
        self.event_log  = deque(maxlen=20)

    # ── Layout ────────────────────────────────────────
    def _layout(self) -> Layout:
        L = Layout()
        L.split_column(
            Layout(name="header", size=5),
            Layout(name="main"),
            Layout(name="status", size=3),
        )
        L["main"].split_row(
            Layout(name="sidebar", size=38, minimum_size=30),
            Layout(name="center"),
        )
        L["center"].split_column(
            Layout(name="cortex", ratio=3),
            Layout(name="engine", ratio=2),
        )
        return L

    # ── Header ────────────────────────────────────────
    def _header(self) -> Panel:
        pulse   = PULSE_FRAMES[self.frame % len(PULSE_FRAMES)]
        uptime  = str(datetime.now() - self.start_time).split(".")[0]
        online  = getattr(self.state, "all_systems_ready", False)
        weapon  = getattr(self.state, "weapon_mode", False)

        status_txt = f"[bold {C['neon']}]{pulse} ONLINE[/]" if online else f"[bold {C['red']}]{pulse} OFFLINE[/]"
        mode_txt   = f"[bold {C['red']}]⚔ WEAPON[/]" if weapon else f"[{C['dim']}]NORMAL[/]"

        grid = Table.grid(expand=True, padding=(0, 1))
        grid.add_column(justify="left",  ratio=2)
        grid.add_column(justify="center", ratio=1)
        grid.add_column(justify="right",  ratio=1)

        title = Text()
        title.append(" ◆ ", style=f"bold {C['magenta']}")
        title.append("DELTA CODE AGENT", style=f"bold {C['cyan']}")
        title.append(" V9 ", style=f"bold {C['white']}")
        title.append("APEX", style=f"bold {C['neon']}")

        grid.add_row(
            title,
            Text.from_markup(f"{status_txt}  {mode_txt}"),
            Text.from_markup(f"[{C['dim']}]⏱ {uptime}  {datetime.now().strftime('%H:%M:%S')}[/]"),
        )

        wave_idx = self.frame % len(SIGNAL_WAVE)
        wave = "".join(SIGNAL_WAVE[(wave_idx + i) % len(SIGNAL_WAVE)] for i in range(50))

        sub = Table.grid(expand=True)
        sub.add_row(Text.from_markup(f"  [{C['cyan']}]{wave}[/]"))
        grid_group = Group(grid, sub)

        return Panel(
            grid_group,
            border_style=Style(color=C["magenta"] if weapon else C["cyan"]),
            padding=(0, 1),
        )

    # ── Sidebar: System Core ──────────────────────────
    def _sidebar(self) -> Panel:
        from core.phantom_engine import PhantomEngine, HardwareResonator
        hw  = HardwareResonator.profile()
        eng = PhantomEngine.get_instance()

        t = Table.grid(padding=(0, 1))
        t.add_column(width=14, style=C["dim"])
        t.add_column(style=f"bold {C['white']}", min_width=16)

        # Hardware
        t.add_row(Text("▎ HARDWARE", style=f"bold {C['purple']}"), Text(""))
        t.add_row("  CPU", f"{hw.cpu_threads} threads")
        ram_pct = (1 - hw.ram_free_gb / hw.ram_total_gb) * 100
        t.add_row("  RAM", bar(ram_pct, width=12))
        if hw.gpu_vram_gb > 0:
            t.add_row("  GPU VRAM", f"{hw.gpu_vram_gb:.1f} GB")
        t.add_row("  Profile", Text(hw.profile, style=f"bold {C['magenta']}"))
        t.add_row("", "")

        # Agents
        t.add_row(Text("▎ AGENTS", style=f"bold {C['purple']}"), Text(""))

        agents_cfg = self.config.get("agents", {})
        agent_states = getattr(self.state, "active_agents", {})

        for name, cfg in agents_cfg.items():
            enabled = cfg.get("enabled", False)
            a_state = agent_states.get(name, {})
            status  = a_state.get("status", "idle") if enabled else "disabled"

            if status == "running":
                icon, col = "●", C["amber"]
            elif status == "idle" and enabled:
                icon, col = "●", C["neon"]
            else:
                icon, col = "○", C["dim"]

            strength = cfg.get("strength", "")[:18]
            row_val  = Text()
            row_val.append(f"{icon} ", style=col)
            row_val.append(f"{name}", style=f"bold {col}")
            row_val.append(f" {strength}", style=C["dim"])
            t.add_row("", row_val)

        t.add_row("", "")

        # Skills & Tools count
        t.add_row(Text("▎ ARSENAL", style=f"bold {C['purple']}"), Text(""))
        skills_n = len(getattr(self.state, "_skill_names", []))
        tools_n  = len(getattr(self.state, "_tool_names", []))
        tasks_n  = len(getattr(self.state, "completed_tasks", []))
        t.add_row("  Skills", f"{skills_n}")
        t.add_row("  Tools", f"{tools_n}")
        t.add_row("  Done", f"{tasks_n} tasks")

        return Panel(t, title=f"[bold {C['cyan']}]System Core[/]",
                     border_style=C["cyan"], padding=(0, 0))

    # ── Cortex: Thoughts + Task ──────────────────────
    def _cortex(self) -> Panel:
        thoughts = list(getattr(self.state, "thoughts", []))[-12:]
        task     = getattr(self.state, "current_task", None) or "Awaiting orders…"

        lines = Text()
        # Task banner
        lines.append("  ◆ ACTIVE TASK\n", style=f"bold {C['amber']}")
        lines.append(f"  {task}\n\n", style=f"bold {C['white']}")

        if thoughts:
            lines.append("  ◆ NEURAL TRACE\n", style=f"bold {C['neon']}")
            for i, t_str in enumerate(thoughts):
                is_last = i == len(thoughts) - 1
                prefix  = "  ▸ " if is_last else "  │ "
                col     = C["white"] if is_last else C["dim"]
                lines.append(prefix, style=C["neon"] if is_last else C["dim"])
                lines.append(f"{t_str}\n", style=col)
        else:
            pulse = PULSE_FRAMES[self.frame % len(PULSE_FRAMES)]
            lines.append(f"\n  {pulse} ", style=C["cyan"])
            lines.append("Cortex idle — neural pathways on standby\n", style=C["dim"])

        # Event log (últimos eventos)
        if self.event_log:
            lines.append(f"\n  ◆ EVENT LOG\n", style=f"bold {C['purple']}")
            for ev in list(self.event_log)[-5:]:
                lines.append(f"  ░ {ev}\n", style=C["dim"])

        return Panel(lines, title=f"[bold {C['neon']}]Cognitive Cortex[/]",
                     border_style=C["neon"], padding=(0, 0))

    # ── Phantom Engine Stats ─────────────────────────
    def _engine_panel(self) -> Panel:
        from core.phantom_engine import PhantomEngine
        eng = PhantomEngine.get_instance()
        s   = eng.stats()

        # Guardar TPS para sparkline
        tps_val = s.get("avg_tps", 0)
        self.tps_hist.append(tps_val)

        grid = Table.grid(expand=True, padding=(0, 1))
        grid.add_column(ratio=1)
        grid.add_column(ratio=1)
        grid.add_column(ratio=1)

        # Linha 1: métricas principais
        def metric(label: str, value: str, color: str = C["cyan"]) -> Text:
            t = Text()
            t.append(f" {label} ", style=C["dim"])
            t.append(value, style=f"bold {color}")
            return t

        grid.add_row(
            metric("REQUESTS", str(s["total_requests"])),
            metric("TOKENS", f"{s['tokens_generated']:,}"),
            metric("TPS", f"{s['avg_tps']}", C["neon"] if tps_val > 5 else C["amber"]),
        )
        grid.add_row(
            metric("CACHE HIT", s["cache_hit_rate"], C["neon"]),
            metric("COMPRESS", s["avg_compression"], C["amber"]),
            metric("SKV", str(s["skv_entries"])),
        )
        grid.add_row(
            metric("MODEL", s.get("model_main", "?")[:20]),
            metric("DRAFT", s.get("model_draft", "none")[:20]),
            metric("SPD", "ON" if s["speculative_draft"] else "OFF",
                   C["neon"] if s["speculative_draft"] else C["dim"]),
        )

        # Sparkline TPS
        spark = sparkline(list(self.tps_hist), width=50)
        spark_txt = Text()
        spark_txt.append("  TPS ", style=f"bold {C['dim']}")
        spark_txt.append(spark, style=C["cyan"])

        content = Group(grid, Text(""), spark_txt)
        return Panel(content, title=f"[bold {C['magenta']}]◆ Phantom Engine v2.0[/]",
                     border_style=C["magenta"], padding=(0, 0))

    # ── Status Bar ────────────────────────────────────
    def _status_bar(self) -> Panel:
        weapon  = getattr(self.state, "weapon_mode", False)
        tokens  = self.state.dashboard_data.get("tokens_saved", 0)

        parts = Text(justify="center")

        if weapon:
            parts.append(" ⚔ WEAPON MODE ", style=f"bold {C['red']} on #330011")
            parts.append("  ", style="")

        parts.append(f" TOKENS SAVED: {tokens:,} ", style=f"bold {C['neon']}")
        parts.append("  │  ", style=C["dim"])
        parts.append(":weapon :agents :skills :tools :ide :quit", style=C["dim"])

        border = C["red"] if weapon else C["dim"]
        return Panel(parts, border_style=border, padding=(0, 0))

    # ── Renderização ──────────────────────────────────
    def _render(self) -> Layout:
        L = self._layout()
        L["header"].update(self._header())
        L["sidebar"].update(self._sidebar())
        L["cortex"].update(self._cortex())
        L["engine"].update(self._engine_panel())
        L["status"].update(self._status_bar())
        self.frame += 1
        return L

    def update_dashboard(self, state: Any):
        """Renderiza o dashboard uma vez (modo interativo)."""
        self.state = state
        self.console.print(self._render())

    def log_event(self, msg: str):
        """Adicionar evento ao log visual."""
        ts = datetime.now().strftime("%H:%M:%S")
        self.event_log.append(f"[{ts}] {msg}")

    async def run(self):
        """Loop Live contínuo (modo visual standalone)."""
        layout = self._render()
        with Live(layout, refresh_per_second=4, screen=True, console=self.console) as live:
            while True:
                live.update(self._render())
                await asyncio.sleep(0.25)