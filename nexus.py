#!/usr/bin/env python3
"""
Delta Code Agent V9 - Unified AI Hub
==================================
O cérebro supremo que orquestra múltiplos agentes CLI
"""

import asyncio
import sys
import os
import yaml
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

# Configurar encoding para UTF-8 no Windows
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Adicionar diretório ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importar módulos locais
from core.brain import NexusBrain
from core.agent_manager import AgentManager
from tui.interface import NexusTUI
from tui.chat import NexusChat
from tools.tool_manager import ToolManager
from skills.skill_manager import SkillManager
from project.layer import ProjectLayer
from ide.cli_ide import CLINeIDE
from optimizer.token_optimizer import TokenOptimizer
from core.reflection import NexusReflection
from core.phantom_engine import HardwareResonator

C_DIM = "#555577"  # cor dim para mensagens de sistema



class NexusMode(Enum):
    INTERACTIVE = "interactive"
    COMMAND = "command"
    PARALLEL = "parallel"


@dataclass
class NexusState:
    """Estado global do Nexus"""
    version: str = "9.0"
    codename: str = "APEX"
    mode: NexusMode = NexusMode.INTERACTIVE
    weapon_mode: bool = False
    active: bool = True
    all_systems_ready: bool = False
    current_task: Optional[str] = None
    tasks_queue: List[str] = field(default_factory=list)
    completed_tasks: List[str] = field(default_factory=list)
    active_agents: Dict[str, Any] = field(default_factory=dict)
    thoughts: List[str] = field(default_factory=list)
    dashboard_data: Dict[str, Any] = field(default_factory=dict)


class DeltaCodeAgent:
    """
    Command Nexus - O Hub Unificado de IA
    
    Capabilities:
    - Auto-seleção inteligente de agentes
    - Orquestração paralela e sequencial
    - TUI avançada com dashboard em tempo real
    - Tool Workshop para criação de ferramentas
    - Skills únicas e poderosas
    - Token Optimizer
    - CLI IDE
    - Project Layer
    - Weapon Mode
    """
    
    def __init__(self, config_path: str = None):
        # Configurar encoding para Windows ANTES de qualquer print
        if sys.platform == 'win32':
            try:
                import io
                sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
                sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
            except:
                pass
        
        self.start_time = datetime.now()
        
        # Carregar configuração
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "config",
                "nexus.yaml"
            )
        
        self.config = self._load_config(config_path)
        self.state = NexusState()
        
        # Inicializar componentes
        self._init_components()

        print(f"""
 ╔══════════════════════════════════════════════════════════════╗
 ║                                                              ║
 ║   DELTA CODE AGENT V9 - APEX                                 ║
 ║                                                              ║
 ║          Unified AI Hub - All Agents United                  ║
 ║                                                              ║
 ╚══════════════════════════════════════════════════════════════╝
        """)
        print(f"[{self._timestamp()}] Nexus initialized - Version {self.state.version}")
        print(f"[{self._timestamp()}] Codename: {self.state.codename}")
        print(f"[{self._timestamp()}] Mode: {self.config['core'].get('mode', 'hybrid')}")
        print()
    
    def _load_config(self, path: str) -> Dict:
        """Carregar configuração YAML"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            print(f"⚠ Config file not found: {path}")
            print("Using default configuration...")
            return self._default_config()
        except Exception as e:
            print(f"⚠ Error loading config: {e}")
            return self._default_config()
    
    def _default_config(self) -> Dict:
        """Configuração padrão"""
        return {
            "version": "9.0",
            "codename": "APEX",
            "core": {
                "mode": "hybrid",
                "weapon_mode": False,
                "stream_enabled": True
            },
            "agents": {
                "cline": {"enabled": True, "priority": 1},
                "gemini": {"enabled": True, "priority": 2},
                "hermes": {"enabled": True, "priority": 3},
                "ollama": {"enabled": True, "priority": 4}
            },
            "auto_selection": {"enabled": True},
            "tui": {"enabled": True},
            "token_optimizer": {"enabled": True}
        }
    
    def _init_components(self):
        """Inicializar todos os subsistemas da colmeia"""
        print(f"[{self._timestamp()}] Initializing Nexus components...")
        
        # 1. Analisar hardware antes de tudo para adaptação
        hw = HardwareResonator.profile()
        self.state.hw_profile = hw.profile
        print(f"  ✓ Hardware analyzed: {hw.cpu_threads} CPU, {hw.ram_free_gb}GB RAM free, {hw.gpu_vram_gb}GB GPU")
        print(f"  ✓ Phantom Engine tuned for: {hw.profile} profile")
        
        # Nexus Brain (Orquestrador cognitivo)
        self.brain = NexusBrain(self.config)
        print(f"  ✓ Nexus Brain initialized")
        
        # Agent Manager - Gestão de agentes
        self.agent_manager = AgentManager(self.config)
        print(f"  ✓ Agent Manager initialized")
        
        # Token Optimizer
        self.token_optimizer = TokenOptimizer(self.config)
        print(f"  ✓ Token Optimizer initialized")
        
        # Tool Manager
        self.tool_manager = ToolManager(self.config, agent_manager=self.agent_manager)
        print(f"  ✓ Tool Workshop initialized")
        
        # Skill Manager
        self.skill_manager = SkillManager(self.config)
        print(f"  ✓ Skills System initialized")
        
        # Project Layer
        self.project_layer = ProjectLayer(self.config)
        print(f"  ✓ Project Layer initialized")
        
        # CLI IDE
        self.ide = CLINeIDE(self.config)
        print(f"  ✓ CLI IDE initialized")
        
        # TUI
        self.tui = NexusTUI(self.config, self.state)
        print(f"  ✓ TUI Interface initialized")
        
        # Chat
        self.chat = NexusChat(self.tui.console)
        print(f"  ✓ Chat Interface initialized")
        
        # Reflection Layer
        self.reflection = NexusReflection(self.config)
        print(f"  ✓ Reflection Layer initialized")
        
        self.state.all_systems_ready = True
        self.state._skill_names = self.skill_manager.list_skills()
        self.state._tool_names  = self.tool_manager.list_tools()
        print(f"[{self._timestamp()}] All systems operational\n")
    
    def _timestamp(self) -> str:
        """Gerar timestamp atual"""
        return datetime.now().strftime("%H:%M:%S")
    
    async def analyze_task(self, task: str) -> Dict:
        """
        Analisar tarefa e determinar a melhor abordagem
        
        Returns:
            Dict com:
            - recommended_agents: lista de agentes recomendados
            - strategy: estratégia a usar (parallel, sequential, hybrid)
            - estimated_complexity: complexidade estimada
            - token_estimate: estimativa de tokens necessários
        """
        # Usar o brain para analisar
        analysis = await self.brain.analyze(task)
        
        # Atualizar estado
        self.state.current_task = task
        self.state.thoughts.append(f"Analyzing: {task[:50]}...")
        
        # Aplicar token optimization
        if self.config.get('token_optimizer', {}).get('enabled', True):
            optimized = await self.token_optimizer.optimize(analysis)
            # Sincronizar stats para dashboard
            self.state.dashboard_data['tokens_saved'] = self.token_optimizer.total_tokens_saved
            self.state.dashboard_data['requests'] = self.token_optimizer.total_requests
            return optimized
        
        return analysis
    
    async def execute_task(self, task: str, mode: str = None) -> Dict:
        """
        Executar uma tarefa usando a melhor estratégia
        
        Args:
            task: Descrição da tarefa
            mode: Modo de execução (parallel, sequential, hybrid)
        """
        self.state.current_task = task
        
        # Analisar tarefa
        analysis = await self.analyze_task(task)
        
        # Determinar modo
        if mode is None:
            mode = self.config['core'].get('mode', 'hybrid')
        
        self.state.thoughts.append(f"Strategy: {analysis.get('strategy', mode)}")
        
        # Executar conforme estratégia
        if mode == "parallel" or analysis.get('strategy') == 'parallel':
            result = await self._execute_parallel(task, analysis)
        elif mode == "sequential":
            result = await self._execute_sequential(task, analysis)
        else:  # hybrid
            result = await self._execute_hybrid(task, analysis)
        
        # Marcar tarefa como completada
        self.state.completed_tasks.append(task)
        self.state.current_task = None
        self.tui.log_event(f"Task done: {task[:40]}")
        
        return result
    
    async def _execute_parallel(self, task: str, analysis: Dict) -> Dict:
        """Execução paralela - múltiplos agentes simultaneamente"""
        self.state.thoughts.append("Executing in PARALLEL mode")
        
        agents = analysis.get('recommended_agents', [])
        results = await self.agent_manager.execute_parallel(task, agents)
        
        # Agregar resultados
        return {
            'mode': 'parallel',
            'task': task,
            'results': results,
            'agents_used': len(agents)
        }
    
    async def _execute_sequential(self, task: str, analysis: Dict) -> Dict:
        """Execução sequencial - um agente de cada vez"""
        self.state.thoughts.append("Executing in SEQUENTIAL mode")
        
        agents = analysis.get('recommended_agents', [])
        results = []
        
        for agent in agents:
            result = await self.agent_manager.execute_single(task, agent)
            
            # Aplicar Reflexão
            reflection = await self.reflection.reflect(task, result, agent['name'])
            self.state.thoughts.append(f"Reflection ({agent['name']}): Quality {reflection['quality_score']}/10 - {reflection['action']}")
            
            # Alimentar o cérebro com o feedback de qualidade
            self.brain.process_reflection_feedback(agent['name'], reflection)
            
            self.brain.analyze_agent_performance(agent['name'], result, task)
            results.append({'agent': agent['name'], 'result': result, 'reflection': reflection})
            # Passar contexto para próximo agente
            
        return {
            'mode': 'sequential',
            'task': task,
            'results': results,
            'agents_used': len(agents)
        }
    
    async def _execute_hybrid(self, task: str, analysis: Dict) -> Dict:
        """Execução híbrida - combinação inteligente"""
        self.state.thoughts.append("Executing in HYBRID mode")
        
        # Primeiro: análise rápida com agente leve
        quick_agent_info = self.agent_manager.get_best_agent(criteria=['speed', 'cost'])
        initial_result = await self.agent_manager.execute_single(task, quick_agent_info)
        self.brain.analyze_agent_performance(quick_agent_info['name'], initial_result, task)
        
        # Se necessário, escalar para agentes mais poderosos
        if analysis.get('complexity', 0) > 7:
            power_agent_info = self.agent_manager.get_best_agent(criteria=['power', 'code'])
            final_result = await self.agent_manager.execute_single(task, power_agent_info)
            self.brain.analyze_agent_performance(power_agent_info['name'], final_result, task)
        else:
            final_result = initial_result
        
        return {
            'mode': 'hybrid',
            'task': task,
            'initial_result': initial_result,
            'final_result': final_result,
            'escalated': analysis.get('complexity', 0) > 7
        }
    
    def enable_weapon_mode(self):
        """Ativar Weapon Mode - modo máximo de poder"""
        self.state.weapon_mode = True
        self.config['weapon_mode']['enabled'] = True
        self.tui.log_event("WEAPON MODE ACTIVATED")
        print("\n  ⚔  WEAPON MODE ACTIVATED — All agents online\n")
    
    def disable_weapon_mode(self):
        """Desativar Weapon Mode"""
        self.state.weapon_mode = False
        self.config['weapon_mode']['enabled'] = False
        print("Weapon Mode deactivated")
    
    async def run_interactive(self):
        """Modo interativo — chat premium com dashboard"""
        self.chat.show_welcome()
        
        while self.state.active:
            try:
                user_input = self.chat.prompt()
                if not user_input:
                    continue
                
                if user_input.startswith(':'):
                    await self._process_command(user_input)
                else:
                    self.chat.show_user(user_input)
                    self.chat.show_thinking()
                    result = await self.execute_task(user_input)
                    self.chat.show_response(result)
                    
            except KeyboardInterrupt:
                self.tui.console.print(f"\n  [{C_DIM}]Shutting down Nexus…[/]")
                break
            except Exception as e:
                self.chat.show_error(str(e))
        
        self.tui.console.print(f"\n  [{C_DIM}]Uptime: {datetime.now() - self.start_time}[/]\n")
    
    async def _process_command(self, cmd: str):
        """Processar comandos especiais com output visual"""
        cmd_low = cmd.lower().strip()
        
        if cmd_low == ':weapon':
            self.enable_weapon_mode()
        elif cmd_low in (':quit', ':exit'):
            self.state.active = False
        elif cmd_low == ':agents':
            self.chat.show_agents(self.agent_manager.agents)
        elif cmd_low == ':skills':
            self.chat.show_list("Skills", self.skill_manager.list_skills())
        elif cmd_low == ':tools':
            self.chat.show_list("Tools", self.tool_manager.list_tools(), "#ff00cc")
        elif cmd_low == ':stats':
            self.chat.show_stats()
        elif cmd_low == ':history':
            self.chat.show_history()
        elif cmd_low == ':clear':
            self.tui.console.clear()
            self.chat.show_welcome()
        elif cmd_low == ':dashboard':
            self.tui.update_dashboard(self.state)
        elif cmd_low.startswith(':parallel '):
            task = cmd[10:].strip()
            self.chat.show_user(f"[parallel] {task}")
            self.chat.show_thinking()
            result = await self.execute_task(task, mode='parallel')
            self.chat.show_response(result)
        elif cmd_low == ':ide':
            self.ide.start()
        else:
            self.chat.show_error(f"Unknown command: {cmd}")
    
    def run_command(self, command: str):
        """Executar comando único e sair"""
        result = asyncio.run(self.execute_task(command))
        print(result)
    
    def run_parallel(self, tasks: List[str]):
        """Executar múltiplas tarefas em paralelo"""
        async def run_all():
            return await asyncio.gather(*[
                self.execute_task(task, mode='parallel')
                for task in tasks
            ])
        
        results = asyncio.run(run_all())
        
        print("\n=== PARALLEL RESULTS ===")
        for i, result in enumerate(results):
            print(f"\nTask {i+1}: {result['task']}")
            print(f"Result: {result}")


def main():
    """Entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Delta Code Agent V9 - Unified AI Hub"
    )
    parser.add_argument(
        'command', 
        nargs='?', 
        help="Command or task to execute"
    )
    parser.add_argument(
        '--parallel', 
        nargs='+',
        help="Execute multiple tasks in parallel"
    )
    parser.add_argument(
        '--config', 
        default=None,
        help="Path to configuration file"
    )
    parser.add_argument(
        '--weapon',
        action='store_true',
        help="Start in Weapon Mode"
    )
    
    args = parser.parse_args()
    
    # Criar Nexus
    nexus = DeltaCodeAgent(args.config)
    
    # Weapon Mode se solicitado
    if args.weapon:
        nexus.enable_weapon_mode()
    
    # Executar conforme argumentos
    if args.parallel:
        nexus.run_parallel(args.parallel)
    elif args.command and args.command.startswith(':'):
        # Comandos especiais (começam com :)
        asyncio.run(nexus._process_command(args.command))
    elif args.command:
        nexus.run_command(args.command)
    else:
        asyncio.run(nexus.run_interactive())


if __name__ == "__main__":
    main()