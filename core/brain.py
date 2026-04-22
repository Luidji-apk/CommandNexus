"""
Nexus Core Brain - O cérebro intelligent do Nexus
====================================================
Analisa tarefas, selecciona agentes, e determina estratégias
"""

import asyncio
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class AgentCapabilities:
    """Capabilidades de um agente"""
    name: str
    strengths: List[str]
    weaknesses: List[str]
    speed: int  # 1-10
    power: int  # 1-10
    cost: int  # 1-10 (1 = free, 10 = expensive)
    code_ability: int  # 1-10
    analysis_ability: int  # 1-10
    creative: int  # 1-10
    multimodal: bool
    local: bool
    
    
# Padrões de análise de tarefas
TASK_PATTERNS = {
    'code': {
        'keywords': ['code', 'program', 'function', 'class', 'debug', 'fix', 'bug', 
                     'refactor', 'create', 'build', 'implement', 'api', 'database'],
        'score': 8
    },
    'analysis': {
        'keywords': ['analyze', 'review', 'audit', 'compare', 'evaluate', 'assess'],
        'score': 7
    },
    'creative': {
        'keywords': ['create', 'design', 'generate', 'write', 'story', 'content'],
        'score': 6
    },
    'multimodal': {
        'keywords': ['image', 'video', 'audio', 'visual', 'picture', 'chart'],
        'score': 9
    },
    'cli': {
        'keywords': ['command', 'script', 'automation', 'terminal', 'bash'],
        'score': 7
    },
    'singularity': {
        'keywords': ['cria uma tool', 'nova tool', 'nova ferramenta', 'create a tool', 'singularity', 'auto-mutação'],
        'score': 10
    }
}


class NexusBrain:
    """
    O cérebro do Nexus - analisa e toma decisões
    
    Funcionalidades:
    - Análise de tarefas
    - Auto-seleção de agentes
    - Determinação de estratégia
    - Weapon Mode intelligence
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.auto_selection = config.get('auto_selection', {})
        self.agents_config = config.get('agents', {})
        
        # Memory persistence
        import os
        self.memory_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "memory.json")
        self.agent_scores_modifier = self._load_memory()
        
        # Inicializar perfis de agentes
        self.agent_profiles = self._init_agent_profiles()
        
        # Histórico de análises
        self.analysis_history: List[Dict] = []
        
    def _load_memory(self) -> Dict:
        import os, json
        if os.path.exists(self.memory_path):
            try:
                with open(self.memory_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'scores' in data:
                        self.episodic_memory = data.get('episodes', [])
                        return data.get('scores', {})
                    else:
                        self.episodic_memory = []
                        return data
            except:
                pass
        self.episodic_memory = []
        return {}
        
    def _save_memory(self):
        import os, json
        os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)
        try:
            with open(self.memory_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'scores': self.agent_scores_modifier,
                    'episodes': self.episodic_memory[-100:]
                }, f, indent=2)
        except Exception as e:
            print(f"Erro a gravar memoria: {e}")
        
    def _init_agent_profiles(self) -> Dict[str, AgentCapabilities]:
        """Inicializar perfis de agentes com as suas capacidades"""
        return {
            'cline': AgentCapabilities(
                name='cline',
                strengths=['code', 'vibe_coding', 'debugging', 'refactoring'],
                weaknesses=['multimodal', 'creative_writing'],
                speed=8,
                power=9,
                cost=7,
                code_ability=10,
                analysis_ability=8,
                creative=6,
                multimodal=False,
                local=False
            ),
            'gemini': AgentCapabilities(
                name='gemini',
                strengths=['multimodal', 'analysis', 'creative', 'research'],
                weaknesses=['deep_code', 'debugging'],
                speed=7,
                power=8,
                cost=7,
                code_ability=7,
                analysis_ability=10,
                creative=9,
                multimodal=True,
                local=False
            ),
            'hermes': AgentCapabilities(
                name='hermes',
                strengths=['cli', 'automation', 'scripting', 'fast_execution'],
                weaknesses=['complex_projects', 'multimodal'],
                speed=10,
                power=6,
                cost=5,
                code_ability=6,
                analysis_ability=5,
                creative=5,
                multimodal=False,
                local=False
            ),
            'ollama': AgentCapabilities(
                name='ollama',
                strengths=['local', 'privacy', 'offline', 'free'],
                weaknesses=['internet', 'slow', 'capabilities'],
                speed=5,
                power=5,
                cost=1,
                code_ability=5,
                analysis_ability=5,
                creative=5,
                multimodal=False,
                local=True
            )
        }
    
    async def analyze(self, task: str) -> Dict[str, Any]:
        """
        Analisar uma tarefa e retornar recomendação
        
        Returns:
            Dict com:
            - recommended_agents: lista de agentes ordenados por aptidão
            - strategy: 'parallel', 'sequential', ou 'hybrid'
            - complexity: 1-10
            - task_type: tipo de tarefa detectado
            - reasoning: explicacao da escolha
        """
        # 1. Analisar tipo de tarefa
        task_type = self._analyze_task_type(task)
        
        # 2. Calcular complexidade
        complexity = self._estimate_complexity(task)
        
        # 3. Selecionar agentes
        recommended = self._select_agents(task_type, complexity)
        
        # 4. Determinar estratégia
        strategy = self._determine_strategy(task_type, complexity)
        
        # 5. Estimar tokens
        token_estimate = self._estimate_tokens(complexity)
        
        result = {
            'task': task,
            'task_type': task_type,
            'complexity': complexity,
            'recommended_agents': recommended,
            'strategy': strategy,
            'token_estimate': token_estimate,
            'reasoning': self._generate_reasoning(task_type, complexity, recommended)
        }
        
        # Guardar no histórico
        self.analysis_history.append(result)
        
        return result
    
    def _analyze_task_type(self, task: str) -> str:
        """Determinar o tipo de tarefa"""
        task_lower = task.lower()
        
        scores = {}
        for task_type, pattern in TASK_PATTERNS.items():
            score = 0
            for keyword in pattern['keywords']:
                if keyword in task_lower:
                    score += 1
            scores[task_type] = score
        
        # Retornar o tipo com maior pontuação
        if max(scores.values()) == 0:
            return 'general'
        
        return max(scores, key=scores.get)
    
    def _estimate_complexity(self, task: str) -> int:
        """Estimar complexidade da tarefa (1-10)"""
        complexity = 5  # Base
        
        # Indicadores de alta complexidade
        complex_indicators = [
            (r'\b(multipl[eos]|múltipl[eos])\b', 2),
            (r'\b(arquitetura|sistema|platform)\b', 2),
            (r'\b(complexo|avançado|advanced)\b', 2),
            (r'\b(API|REST|GraphQL|database)\b', 1),
            (r'\b(segurança|security|cryption)\b', 2),
            (r'\b(machine learning|AI|IA)\b', 3),
            (r'\b(integra[cç][aã]o|integration)\b', 2),
        ]
        
        for pattern, score in complex_indicators:
            if re.search(pattern, task.lower()):
                complexity += score
        
        return min(10, complexity)
    
    def _select_agents(self, task_type: str, complexity: int) -> List[Dict]:
        """Selecionar os melhores agentes para a tarefa"""
        if not self.auto_selection.get('enabled', True):
            # Retornar todos os agentes activos por prioridade
            return [
                {'name': name, 'config': config}
                for name, config in self.agents_config.items()
                if config.get('enabled', True)
            ]
        
        # Calcular score para cada agente
        agent_scores = []
        
        for name, profile in self.agent_profiles.items():
            if name not in self.agents_config:
                continue
            
            config = self.agents_config[name]
            if not config.get('enabled', True):
                continue
            
            score = self._calculate_agent_score(profile, task_type, complexity)
            
            agent_scores.append({
                'name': name,
                'score': score,
                'profile': profile,
                'config': config
            })
        
        # Ordenar por score
        agent_scores.sort(key=lambda x: x['score'], reverse=True)
        
        # Retornar top agentes
        return agent_scores[:3]
    
    def _calculate_agent_score(self, profile: AgentCapabilities, 
                                task_type: str, complexity: int) -> float:
        """Calcular score de aptidão de um agente"""
        score = 0
        
        # Bonus por força na tarefa
        task_strength_map = {
            'code': profile.code_ability,
            'analysis': profile.analysis_ability,
            'creative': profile.creative,
            'cli': profile.speed,
            'multimodal': 10 if profile.multimodal else 0
        }
        
        score += task_strength_map.get(task_type, 5) * 2
        
        # Bonus por poder para tarefas complexas
        if complexity > 7:
            score += profile.power * 1.5
        
        # Considerar custo se configurado
        if self.auto_selection.get('prefer_free_local', True):
            if profile.local:
                score += 3
            score += (10 - profile.cost) * 0.5
            
        # Aplicar memória evolutiva
        score += self.agent_scores_modifier.get(profile.name, 0)
        
        return score
    
    def _determine_strategy(self, task_type: str, complexity: int) -> str:
        """Determinar estratégia de execução"""
        # Tarefas simples = sequencial
        if complexity < 4:
            return 'sequential'
        
        # Tarefas muito complexas = parallel
        if complexity > 8:
            return 'parallel'
        
        # Médio = hybrid
        return 'hybrid'
    
    def _estimate_tokens(self, complexity: int) -> int:
        """Estimar tokens necessários"""
        base_tokens = 1000
        return base_tokens * complexity * 100
    
    def _generate_reasoning(self, task_type: str, complexity: int, 
                           agents: List[Dict]) -> str:
        """Gerar explicação da análise"""
        reasoning = f"Task type: {task_type.upper()}, Complexity: {complexity}/10\n"
        reasoning += f"Selected agents: {', '.join([a['name'] for a in agents])}\n"
        reasoning += f"Strategy: {self._determine_strategy(task_type, complexity)}"
        return reasoning
    
    def get_weapon_mode_recommendation(self) -> Dict:
        """Recomendação para Weapon Mode"""
        return {
            'activate': True,
            'agents': list(self.agent_profiles.keys()),
            'strategy': 'parallel',
            'reason': 'Maximum power for critical mission'
        }
    
    def analyze_agent_performance(self, agent_name: str, result: Any, task: str = None) -> Dict:
        """Analisar desempenho de um agente e atualizar perfil e memória episódica"""
        success = getattr(result, 'success', True) if hasattr(result, 'success') else result.get('success', True) if isinstance(result, dict) else True
        
        if agent_name not in self.agent_scores_modifier:
            self.agent_scores_modifier[agent_name] = 0.0
            
        if success:
            self.agent_scores_modifier[agent_name] += 0.5
            if task:
                import datetime
                self.episodic_memory.append({
                    'timestamp': datetime.datetime.now().isoformat(),
                    'agent': agent_name,
                    'task': task
                })
        else:
            self.agent_scores_modifier[agent_name] -= 1.0
            
        # Limitar modificador entre -5 e +5
        self.agent_scores_modifier[agent_name] = max(-5.0, min(5.0, self.agent_scores_modifier[agent_name]))
        self._save_memory()
        
        return {
            'agent': agent_name,
            'success': success,
            'new_modifier': self.agent_scores_modifier[agent_name],
            'recommendations': ["Keep up the good work"] if success else ["Avoid tasks of this complexity for this agent"]
        }

    def process_reflection_feedback(self, agent_name: str, reflection: Dict):
        """Ajustar scores com base na análise de qualidade da reflexão"""
        if agent_name not in self.agent_scores_modifier:
            self.agent_scores_modifier[agent_name] = 0.0
            
        quality = reflection.get('quality_score', 5)
        
        # Ajuste proporcional à qualidade (escala 0-10)
        # 5 é neutro, >5 é bónus, <5 é penalização
        adjustment = (quality - 5) / 10.0
        
        self.agent_scores_modifier[agent_name] += adjustment
        self.agent_scores_modifier[agent_name] = max(-5.0, min(5.0, self.agent_scores_modifier[agent_name]))
        
        self._save_memory()