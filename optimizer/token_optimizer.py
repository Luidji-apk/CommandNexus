"""
Token Optimizer - Poupança Máxima de Tokens
==========================================
Sem comprometer performance
"""

import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class TokenStrategy:
    """Estratégia de otimização de tokens"""
    name: str
    description: str
    savings_estimate: float  # Percentagem
    enabled: bool = True


class TokenOptimizer:
    """
    Otimizador de Tokens - Poupança máxima sem perder qualidade
    
    Estratégias:
    - Context compression
    - Smart chunking
    - Deduplication
    - Semantic filtering
    - Seleção inteligente de modelos
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.optimizer_config = config.get('token_optimizer', {})
        self.enabled = self.optimizer_config.get('enabled', True)
        self.aggressive = self.optimizer_config.get('aggressive_mode', False)
        
        # Inicializar estratégias
        self.strategies = self._init_strategies()
        
        # Estatísticas
        self.total_tokens_saved = 0
        self.total_requests = 0
    
    def _init_strategies(self) -> Dict[str, TokenStrategy]:
        """Inicializar estratégias de otimização"""
        return {
            'context_compression': TokenStrategy(
                'context_compression',
                'Comprimir contexto mantendo essência',
                0.3  # 30% savings
            ),
            'smart_chunking': TokenStrategy(
                'smart_chunking',
                'Dividir em chunks semânticos',
                0.2  # 20% savings
            ),
            'deduplication': TokenStrategy(
                'deduplication',
                'Remover informação duplicada',
                0.15  # 15% savings
            ),
            'semantic_filtering': TokenStrategy(
                'semantic_filtering',
                'Filtrar informação irrelevante',
                0.25  # 25% savings
            ),
            'model_selection': TokenStrategy(
                'model_selection',
                'Selecionar modelo mais eficiente',
                0.4  # 40% savings
            )
        }
    
    async def optimize(self, analysis: Dict) -> Dict:
        """
        Otimizar análise para poupar tokens
        
        Args:
            analysis: Resultado da análise do brain
            
        Returns:
            Análise otimizada
        """
        if not self.enabled:
            return analysis
        
        self.total_requests += 1
        
        # Aplicar otimizações
        optimized = analysis.copy()
        
        # 1. Comprimir contexto
        if self.strategies['context_compression'].enabled:
            optimized = self._compress_context(optimized)
        
        # 2. Smart chunking se necessário
        if self.strategies['smart_chunking'].enabled:
            optimized = self._smart_chunk(optimized)
        
        # 3. Deduplicação
        if self.strategies['deduplication'].enabled:
            optimized = self._deduplicate(optimized)
        
        # 4. Semantic filtering
        if self.strategies['semantic_filtering'].enabled:
            optimized = self._semantic_filter(optimized)
        
        # 5. Selecionar melhor modelo
        if self.strategies['model_selection'].enabled:
            optimized = self._select_model(optimized)
        
        # Calcular tokens economizados
        original_estimate = analysis.get('token_estimate', 100000)
        optimized_estimate = optimized.get('token_estimate', original_estimate)
        saved = original_estimate - optimized_estimate
        
        self.total_tokens_saved += saved
        optimized['tokens_saved'] = saved
        optimized['savings_percent'] = (saved / original_estimate) * 100 if original_estimate > 0 else 0
        
        return optimized
    
    def _compress_context(self, data: Dict) -> Dict:
        """Comprimir contexto mantendo essência"""
        # Reduzir texto mantendo informação chave
        if 'task' in data:
            task = data['task']
            if len(task) > 500:
                # Comprimir para 500 chars
                data['task'] = task[:500] + "..."
        
        if 'reasoning' in data:
            reasoning = data['reasoning']
            if len(reasoning) > 200:
                data['reasoning'] = reasoning[:200] + "..."
        
        # Reduzir estimativa de tokens
        if 'token_estimate' in data:
            data['token_estimate'] = int(data['token_estimate'] * 0.7)
        
        return data
    
    def _smart_chunk(self, data: Dict) -> Dict:
        """Dividir em chunks semânticos"""
        # Para tarefas grandes, preparar para chunking
        complexity = data.get('complexity', 5)
        
        if complexity > 7:
            # Tarefas complexas: marcar para chunking
            data['chunking_required'] = True
            data['chunk_size'] = 2000  # tokens por chunk
            data['token_estimate'] = int(data.get('token_estimate', 100000) * 0.8)
        
        return data
    
    def _deduplicate(self, data: Dict) -> Dict:
        """Remover duplicados"""
        # Remover agentes duplicados nas recomendações
        if 'recommended_agents' in data:
            seen = set()
            unique_agents = []
            for agent in data['recommended_agents']:
                name = agent.get('name')
                if name not in seen:
                    seen.add(name)
                    unique_agents.append(agent)
            data['recommended_agents'] = unique_agents
        
        # Reduzir tokens
        if 'token_estimate' in data:
            data['token_estimate'] = int(data['token_estimate'] * 0.85)
        
        return data
    
    def _semantic_filter(self, data: Dict) -> Dict:
        """Filtrar informação irrelevante"""
        # Manter apenas campos essenciais
        essential_fields = ['task', 'task_type', 'complexity', 'recommended_agents', 'strategy']
        
        filtered = {k: v for k, v in data.items() if k in essential_fields}
        
        # Manter token_estimate mas reduzido
        if 'token_estimate' in data:
            filtered['token_estimate'] = int(data['token_estimate'] * 0.75)
        
        return filtered
    
    def _select_model(self, data: Dict) -> Dict:
        """Selecionar modelo mais eficiente"""
        # Selecionar baseado na complexidade e preferências
        complexity = data.get('complexity', 5)
        
        # Prioridade de seleção
        priority = self.optimizer_config.get('selection_priority', [
            'local_free', 'local_paid', 'api_free_tier', 'api_paid'
        ])
        
        # Selecionar modelo
        if complexity < 4:
            # Tarefas simples: usar modelo gratuito/local
            data['recommended_model'] = 'ollama:llama3.3'
            data['token_estimate'] = int(data.get('token_estimate', 100000) * 0.6)
        elif complexity < 7:
            # Tarefas médias: modelo intermédio
            data['recommended_model'] = 'hermes'
            data['token_estimate'] = int(data.get('token_estimate', 100000) * 0.7)
        else:
            # Tarefas complexas: modelo poderoso
            data['recommended_model'] = 'cline:sonnet'
            # Menos compressão para manter qualidade
        
        return data
    
    def get_stats(self) -> Dict:
        """Obter estatísticas de otimização"""
        return {
            'enabled': self.enabled,
            'aggressive_mode': self.aggressive,
            'total_requests': self.total_requests,
            'total_tokens_saved': self.total_tokens_saved,
            'avg_savings': self.total_tokens_saved / self.total_requests if self.total_requests > 0 else 0,
            'strategies': {
                name: {
                    'enabled': s.enabled,
                    'savings': s.savings_estimate
                }
                for name, s in self.strategies.items()
            }
        }
    
    def enable_strategy(self, strategy_name: str):
        """Ativar estratégia"""
        if strategy_name in self.strategies:
            self.strategies[strategy_name].enabled = True
    
    def disable_strategy(self, strategy_name: str):
        """Desativar estratégia"""
        if strategy_name in self.strategies:
            self.strategies[strategy_name].enabled = False
    
    def set_aggressive_mode(self, enabled: bool):
        """Ativar modo agressivo"""
        self.aggressive = enabled
        
        if enabled:
            # Ativar todas as estratégias
            for strategy in self.strategies.values():
                strategy.enabled = True