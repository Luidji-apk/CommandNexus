"""
NEXUS CHAT v2 — Interface de Conversação Premium
=================================================
Rich-powered chat com bubbles, syntax highlight, streaming visual, e histórico.
"""
import re, time
from datetime import datetime
from typing import Dict, Any, List, Optional
from collections import deque

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.syntax import Syntax
from rich.table import Table
from rich.rule import Rule
from rich.markdown import Markdown
from rich.padding import Padding
from rich.columns import Columns

# ── Paleta (mesma da TUI) ────────────────────────────
C = {
    "neon":    "#00ffaa",
    "cyan":    "#00d4ff",
    "magenta": "#ff00cc",
    "amber":   "#ffaa00",
    "red":     "#ff3355",
    "dim":     "#555577",
    "white":   "#eeeeff",
    "purple":  "#aa44ff",
    "user":    "#00d4ff",    # cor do user bubble
    "agent":   "#00ffaa",    # cor do agent bubble
}

# ── Regex para detectar blocos de código ─────────────
CODE_BLOCK_RE = re.compile(r"```(\w*)\n(.*?)```", re.DOTALL)


class NexusChat:
    """
    Interface de chat premium integrada com a TUI.
    
    Features:
    - Bubbles estilizadas (user vs agent)
    - Syntax highlighting automático em código
    - Typing indicator animado
    - Metadados de resposta (agente, tempo, tokens, source)
    - Histórico de conversa com scroll
    - Comandos inline com preview visual
    """

    def __init__(self, console: Console):
        self.console = console
        self.history: List[Dict] = []
        self.turn = 0

    # ── Prompt de Input ───────────────────────────────
    def prompt(self) -> str:
        """Exibe prompt estilizado e retorna input do utilizador."""
        self.console.print()
        self.console.print(
            Text.from_markup(f"  [{C['dim']}]{'─'*60}[/]")
        )
        try:
            user_input = self.console.input(
                Text.from_markup(f"  [{C['user']}]◆ YOU ▸[/] ")
            )
        except (EOFError, KeyboardInterrupt):
            return ":quit"
        return user_input.strip()

    # ── Bubble do User ────────────────────────────────
    def show_user(self, message: str):
        """Renderiza mensagem do utilizador."""
        self.turn += 1
        ts = datetime.now().strftime("%H:%M:%S")

        header = Text()
        header.append(f"  ◆ YOU", style=f"bold {C['user']}")
        header.append(f"  {ts}", style=C["dim"])
        self.console.print(header)

        # Texto com padding
        self.console.print(
            Padding(Text(message, style=C["white"]), (0, 4))
        )

        self.history.append({"role": "user", "content": message, "ts": ts})

    # ── Typing Indicator ──────────────────────────────
    def show_thinking(self, agent_name: str = "NEXUS"):
        """Mostra indicador de processamento."""
        self.console.print(
            Text.from_markup(
                f"  [{C['dim']}]◎ {agent_name} is thinking…[/]"
            )
        )

    # ── Bubble do Agente ──────────────────────────────
    def show_response(self, result: Dict):
        """
        Renderiza resposta do agente com:
        - Syntax highlighting em blocos de código
        - Metadados (agente, tempo, tokens, source do Phantom)
        """
        output = self._extract_output(result)
        ts     = datetime.now().strftime("%H:%M:%S")

        # Header do agente
        agent_name = self._extract_agent(result)
        header = Text()
        header.append(f"  ◆ {agent_name}", style=f"bold {C['agent']}")
        header.append(f"  {ts}", style=C["dim"])
        self.console.print(header)

        # Renderizar output com syntax highlighting
        self._render_content(output)

        # Metadados
        self._render_meta(result)

        self.history.append({
            "role": "agent",
            "agent": agent_name,
            "content": output[:200],
            "ts": ts,
        })

    def _extract_output(self, result: Any) -> str:
        if isinstance(result, str):
            return result
        if isinstance(result, dict):
            # Tentar extrair de várias chaves possíveis
            for key in ("output", "final_result", "result", "results"):
                val = result.get(key)
                if val:
                    if isinstance(val, dict):
                        return val.get("output", str(val))
                    if isinstance(val, list):
                        parts = []
                        for item in val:
                            if hasattr(item, "output"):
                                parts.append(item.output)
                            elif isinstance(item, dict):
                                parts.append(item.get("output", str(item)))
                            else:
                                parts.append(str(item))
                        return "\n\n".join(parts)
                    return str(val)
            return str(result)
        if hasattr(result, "output"):
            return result.output
        return str(result)

    def _extract_agent(self, result: Any) -> str:
        if isinstance(result, dict):
            mode = result.get("mode", "")
            if "final_result" in result and hasattr(result["final_result"], "agent_name"):
                return result["final_result"].agent_name.upper()
            return f"NEXUS/{mode.upper()}" if mode else "NEXUS"
        return "NEXUS"

    def _render_content(self, text: str):
        """Renderiza texto com syntax highlighting automático para blocos de código."""
        # Dividir em segmentos: texto normal vs blocos de código
        last_end = 0
        found_code = False

        for match in CODE_BLOCK_RE.finditer(text):
            found_code = True
            # Texto antes do bloco
            before = text[last_end:match.start()].strip()
            if before:
                self.console.print(Padding(Text(before, style=C["white"]), (0, 4)))

            # Bloco de código com syntax highlighting
            lang = match.group(1) or "python"
            code = match.group(2).strip()
            syntax = Syntax(
                code, lang,
                theme="monokai",
                line_numbers=True,
                padding=1,
                word_wrap=True,
            )
            self.console.print(Padding(
                Panel(syntax, border_style=C["purple"], title=f"[{C['dim']}]{lang}[/]",
                      title_align="right", padding=(0, 0)),
                (0, 4)
            ))
            last_end = match.end()

        # Texto restante após último bloco (ou todo se não houver código)
        remaining = text[last_end:].strip()
        if remaining:
            self.console.print(Padding(Text(remaining, style=C["white"]), (0, 4)))

    def _render_meta(self, result: Dict):
        """Barra de metadados compacta sob a resposta."""
        parts = []

        if isinstance(result, dict):
            mode = result.get("mode", "")
            if mode:
                parts.append(f"mode:{mode}")

            escalated = result.get("escalated")
            if escalated:
                parts.append("escalated:yes")

            agents_used = result.get("agents_used")
            if agents_used:
                parts.append(f"agents:{agents_used}")

            # Métricas do Phantom (se disponíveis no resultado final)
            fr = result.get("final_result") or result.get("initial_result")
            if isinstance(fr, dict):
                for k in ("tps", "source", "compression"):
                    if k in fr:
                        parts.append(f"{k}:{fr[k]}")

        if parts:
            meta_str = "  │  ".join(parts)
            self.console.print(
                Padding(
                    Text(f"  ░ {meta_str}", style=C["dim"]),
                    (0, 4)
                )
            )
        self.console.print()

    # ── Comandos visuais ──────────────────────────────
    def show_agents(self, agents: Dict):
        """Tabela visual de agentes."""
        table = Table(title="Agents", border_style=C["cyan"], padding=(0, 1))
        table.add_column("Agent", style=f"bold {C['cyan']}")
        table.add_column("Status", justify="center")
        table.add_column("Strength", style=C["dim"])
        table.add_column("Priority", justify="center")

        for name, info in agents.items():
            enabled = info.get("enabled", False)
            status  = Text("● ACTIVE", style=C["neon"]) if enabled else Text("○ OFF", style=C["dim"])
            table.add_row(
                name,
                status,
                info.get("strength", "—")[:30],
                str(info.get("priority", "—")),
            )
        self.console.print(Padding(table, (1, 2)))

    def show_list(self, title: str, items: list, color: str = C["neon"]):
        """Lista visual genérica (skills, tools)."""
        self.console.print()
        self.console.print(Padding(
            Text(f"◆ {title}", style=f"bold {color}"),
            (0, 2)
        ))
        for item in items:
            self.console.print(Padding(
                Text.from_markup(f"  [{C['dim']}]▸[/] [{C['white']}]{item}[/]"),
                (0, 2)
            ))
        self.console.print()

    def show_error(self, error: str):
        """Erro estilizado."""
        self.console.print(Padding(
            Panel(
                Text(error, style=C["red"]),
                border_style=C["red"],
                title=f"[bold {C['red']}]ERROR[/]",
                padding=(0, 1),
            ),
            (0, 2)
        ))

    def show_welcome(self):
        """Banner de boas-vindas ao chat."""
        self.console.print()
        welcome = Text()
        welcome.append("  ◆ ", style=f"bold {C['magenta']}")
        welcome.append("NEXUS CHAT", style=f"bold {C['cyan']}")
        welcome.append(" — ", style=C["dim"])
        welcome.append("Sovereign AI Terminal\n", style=C["dim"])
        self.console.print(welcome)

        cmds = [
            (":weapon",       "Maximum power mode"),
            (":agents",       "List all agents"),
            (":skills",       "List all skills"),
            (":tools",        "List all tools"),
            (":parallel <t>", "Execute in parallel"),
            (":stats",        "Phantom Engine stats"),
            (":history",      "Show conversation history"),
            (":clear",        "Clear screen"),
            (":ide",          "Open CLI IDE"),
            (":quit",         "Exit"),
        ]
        table = Table.grid(padding=(0, 2))
        table.add_column(style=f"bold {C['neon']}", width=18)
        table.add_column(style=C["dim"])
        for cmd, desc in cmds:
            table.add_row(f"  {cmd}", desc)
        self.console.print(table)
        self.console.print()

    def show_history(self):
        """Mostra histórico resumido."""
        if not self.history:
            self.console.print(Padding(
                Text("No history yet.", style=C["dim"]), (0, 4)
            ))
            return

        self.console.print()
        for entry in self.history[-20:]:
            role  = entry["role"]
            ts    = entry["ts"]
            short = entry["content"][:80].replace("\n", " ")
            if role == "user":
                self.console.print(Padding(
                    Text.from_markup(f"[{C['dim']}]{ts}[/] [{C['user']}]YOU[/] {short}"),
                    (0, 4)
                ))
            else:
                agent = entry.get("agent", "NEXUS")
                self.console.print(Padding(
                    Text.from_markup(f"[{C['dim']}]{ts}[/] [{C['agent']}]{agent}[/] {short}"),
                    (0, 4)
                ))
        self.console.print()

    def show_stats(self):
        """Mostra stats do Phantom Engine."""
        from core.phantom_engine import PhantomEngine
        s = PhantomEngine.get_instance().stats()

        table = Table(title="Phantom Engine v2.0", border_style=C["magenta"], padding=(0,1))
        table.add_column("Metric", style=f"bold {C['cyan']}")
        table.add_column("Value", style=C["white"])
        for k, v in s.items():
            table.add_row(k, str(v))
        self.console.print(Padding(table, (1, 2)))
