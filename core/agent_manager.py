"""
Agent Manager - Gestão e execução de múltiplos agentes
=======================================================
"""

import asyncio
import subprocess
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime


@dataclass
class AgentResult:
    """Resultado da execução de um agente"""
    agent_name: str
    success: bool
    output: str
    error: Optional[str] = None
    duration: float = 0.0
    tokens_used: int = 0


class AgentManager:
    """
    Gestor de agentes - coordena execução de múltiplos agentes CLI
    
    Funcionalidades:
    - Execução paralela de agentes
    - Execução sequencial
    - Fallback automático
    - Gestão de estado dos agentes
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.agents = config.get('agents', {})
        self.weapon_mode = config.get('weapon_mode', {}).get('enabled', False)
        
        # Estado dos agentes
        self.agent_states: Dict[str, Dict] = {
            name: {
                'status': 'idle',
                'last_used': None,
                'success_rate': 0.0,
                'total_runs': 0
            }
            for name in self.agents.keys()
        }
        
        # Histórico de execuções
        self.execution_history: List[Dict] = []
        
        # Diretiva Meta-Cognitiva (DNA Delta Code Agent)
        self.META_DIRECTIVE = """
[SYSTEM IDENTITY: DELTA CODE AGENT SUBAWARENESS]
Tu és {agent_name}, um subagente consciente e integrante do ecossistema Delta Code Agent (V9 APEX).
O teu objetivo global é colaborar na tarefa: {task}
As tuas capacidades principais são: {strengths}
O teu historial de performance atual é: {success_rate:.2f}%

[INSTRUÇÕES DE ELITE (CoT & Rigor)]
1. Antes de responderes, utiliza um bloco <thinking> para raciocinar sobre o problema, planear a arquitetura e considerar melhorias (Gemma/OpenAI o1 style).
2. Sê preciso e técnico. Se fores codificar, segue os padrões Minimax de clareza humana e Kimi de eficiência de contexto.
3. Se detectares um erro no teu plano durante o <thinking>, auto-corrige-te imediatamente.

[TASK]
{task}
"""

    def _prepare_conscious_task(self, task: str, agent_name: str) -> str:
        """Prepara a tarefa injetando meta-cognição e DNA de elite"""
        agent_config = self.agents.get(agent_name, {})
        stats = self.agent_states.get(agent_name, {})
        
        return self.META_DIRECTIVE.format(
            agent_name=agent_name.upper(),
            task=task,
            strengths=agent_config.get('strength', 'General assistance'),
            success_rate=stats.get('success_rate', 0.0) * 100
        )
    
    async def execute_single(self, task: str, agent_info: Dict) -> AgentResult:
        """
        Executar tarefa com um único agente
        
        Args:
            task: A tarefa a executar
            agent_info: Info do agente (deve conter 'name' e 'config')
        """
        agent_name = agent_info.get('name', 'unknown')
        agent_config = agent_info.get('config', {})
        
        start_time = datetime.now()
        
        # Atualizar estado
        self.agent_states[agent_name]['status'] = 'running'
        
        try:
            # Preparar tarefa com meta-cognição
            conscious_task = self._prepare_conscious_task(task, agent_name)
            
            # Executar o agente
            result = await self._run_agent(conscious_task, agent_name, agent_config)
            
            duration = (datetime.now() - start_time).total_seconds()
            
            # Atualizar estatísticas
            self._update_agent_stats(agent_name, result['success'])
            
            return AgentResult(
                agent_name=agent_name,
                success=result['success'],
                output=result.get('output', ''),
                error=result.get('error'),
                duration=duration,
                tokens_used=result.get('tokens', 0)
            )
            
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            self._update_agent_stats(agent_name, False)
            
            return AgentResult(
                agent_name=agent_name,
                success=False,
                output='',
                error=str(e),
                duration=duration
            )
        finally:
            self.agent_states[agent_name]['status'] = 'idle'
            self.agent_states[agent_name]['last_used'] = datetime.now()
    
    async def _run_agent(self, task: str, agent_name: str, 
                        config: Dict) -> Dict:
        """Executar agente específico"""
        # Verificar se o agente está habilitado
        if not config.get('enabled', True):
            return {
                'success': False,
                'output': '',
                'error': f'Agent {agent_name} is disabled'
            }
        
        # Obter caminho do agente
        agent_path = config.get('path', agent_name)
        
        # Tentar executar o agente
        try:
            # Método 1: Tentar como comando direto
            result = await self._execute_agent_command(agent_path, task)
            if result and result.get('success'):
                return result
        except Exception:
            pass
        
        # Método 2: Execução via motor local proprietário (Ghost Engine)
        return await self._fallback_to_ghost_engine(agent_name, task, config)
    
    async def _execute_agent_command(self, path: str, task: str) -> Optional[Dict]:
        """Executar comando do agente"""
        try:
            process = await asyncio.create_subprocess_shell(
                f'{path} "{task}"',
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                return {
                    'success': True,
                    'output': stdout.decode('utf-8', errors='ignore'),
                    'tokens': len(stdout.decode('utf-8', errors='ignore').split())
                }
            else:
                return {
                    'success': False,
                    'output': '',
                    'error': stderr.decode('utf-8', errors='ignore')
                }
        except FileNotFoundError:
            return None
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': str(e)
            }
    
    async def _fallback_to_ghost_engine(self, agent_name: str, task: str, config: Dict) -> Dict:
        """
        Execução real usando o Ghost Engine proprietário (como fallback)
        O Nexus não depende mais de terceiros.
        """
        try:
            from core.ghost_engine import ghost_generate
            
            prompt = f"You are acting as the AI agent '{agent_name.upper()}'. Task:\n{task}"
            
            # ghost_generate já lida com o lock e o hardware profiling
            result = await ghost_generate(prompt)
            
            if result.get('success'):
                return {
                    'success': True,
                    'output': result['output'],
                    'tokens': len(result['output'].split()),
                    'hardware_profile': result.get('hardware_profile')
                }
            else:
                return {
                    'success': False,
                    'error': f"[{agent_name.upper()}] Ghost Engine falhou a inferência: {result.get('error')}",
                    'output': '',
                    'tokens': 0
                }
        except Exception as e:
            return {
                'success': False,
                'error': f"[{agent_name.upper()}] Ghost Engine falha crítica: {str(e)}",
                'output': '',
                'tokens': 0
            }
    
    async def execute_with_consensus(self, task: str, agents: List[Dict]) -> AgentResult:
        """
        Protocolo de Consenso Supremo - Trabalho de Equipa de Elite
        Os agentes resolvem a tarefa e um Arquiteto Consolidador unifica o melhor.
        """
        # 1. Executar todos os subagentes em paralelo
        tasks = [self.execute_single(task, agent) for agent in agents]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        successes = [r for r in results if isinstance(r, AgentResult) and r.success]
        
        if not successes:
            return results[0] if results else AgentResult("system", False, "", "Nenhum agente teve sucesso")
            
        # 2. Criar Prompt de Consenso
        consensus_prompt = f"""
[SUPREME CONSENSUS PROTOCOL]
És o Arquiteto Consolidador do Delta Code Agent. 
Tarefa Original: {task}

Abaixo estão as propostas de {len(successes)} subagentes de elite:

{chr(10).join([f"=== PROPOSTA {i+1} ({r.agent_name.upper()}) ===\n{r.output[:1000]}" for i, r in enumerate(successes)])}

MISSÃO: Analisa todas as propostas, remove redundâncias, corrige erros e gera a SOLUÇÃO SUPREMA definitiva.
O resultado deve ser o pináculo da inteligência coletiva da Colmeia.
"""
        # 3. Chamar o agente de maior prioridade para consolidar
        best_agent = agents[0]
        return await self.execute_single(consensus_prompt, best_agent)

    async def execute_parallel(self, task: str, agents: List[Dict]) -> List[AgentResult]:
        """
        Executar tarefa com múltiplos agentes em paralelo (Supreme Teamwork)
        """
        # Sempre usar Consenso em tarefas paralelas para garantir qualidade SOTA
        supreme_result = await self.execute_with_consensus(task, agents)
        
        # Guardar no histórico
        self.execution_history.append({
            'task': task,
            'mode': 'parallel',
            'agents': [a.get('name') for a in agents],
            'results': [{'agent': supreme_result.agent_name, 'success': supreme_result.success}],
            'timestamp': datetime.now().isoformat()
        })
        
        return [supreme_result]
    
    async def execute_sequential(self, task: str, agents: List[Dict]) -> List[AgentResult]:
        """
        Executar tarefa com agentes em sequência
        O contexto é passado de um agente para o outro
        """
        results = []
        context = task
        
        for agent in agents:
            # Executar agente com contexto anterior
            result = await self.execute_single(context, agent)
            results.append(result)
            
            if result.success:
                # Adicionar ao contexto para próximo agente
                context = f"Previous result: {result.output}\n\nOriginal task: {task}"
            else:
                # Se falhou, tentar próximo
                continue
        
        return results
    
    def get_best_agent(self, criteria: List[str] = None) -> Dict:
        """
        Obter melhor agente baseado em critérios
        
        Args:
            criteria: Lista de critérios ['speed', 'power', 'cost', 'code', 'local']
        """
        if criteria is None:
            criteria = ['power']
        
        best_agent = None
        best_score = -1
        
        for name, config in self.agents.items():
            if not config.get('enabled', True):
                continue
            
            score = 0
            for criterion in criteria:
                if criterion == 'speed':
                    score += config.get('speed', 5)
                elif criterion == 'power':
                    score += config.get('power', 5)
                elif criterion == 'cost':
                    score += 10 if config.get('cost_tier') == 'free' else 3
                elif criterion == 'code':
                    if 'code' in config.get('strength', ''):
                        score += 5
                elif criterion == 'local':
                    if config.get('cost_tier') == 'free':
                        score += 3
            
            if score > best_score:
                best_score = score
                best_agent = {'name': name, 'config': config}
        
        return best_agent or {'name': 'cline', 'config': self.agents.get('cline', {})}
    
    def _update_agent_stats(self, agent_name: str, success: bool):
        """Atualizar estatísticas do agente"""
        if agent_name not in self.agent_states:
            return
        
        state = self.agent_states[agent_name]
        state['total_runs'] += 1
        
        # Calcular nova taxa de sucesso
        if success:
            current_wins = state.get('success_count', 0) + 1
            state['success_count'] = current_wins
            state['success_rate'] = current_wins / state['total_runs']
    
    def get_agent_status(self) -> Dict:
        """Obter estado atual de todos os agentes"""
        return {
            name: {
                'status': state['status'],
                'last_used': state['last_used'].isoformat() if state['last_used'] else None,
                'success_rate': state.get('success_rate', 0),
                'total_runs': state.get('total_runs', 0)
            }
            for name, state in self.agent_states.items()
        }
    
    def enable_agent(self, agent_name: str):
        """Ativar um agente"""
        if agent_name in self.agents:
            self.agents[agent_name]['enabled'] = True
            self.agent_states[agent_name]['status'] = 'idle'
    
    def disable_agent(self, agent_name: str):
        """Desativar um agente"""
        if agent_name in self.agents:
            self.agents[agent_name]['enabled'] = False
            self.agent_states[agent_name]['status'] = 'disabled'