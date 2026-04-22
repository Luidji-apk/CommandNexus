"""
Nexus Reflection - Camada de Meta-Cognição
=========================================
Analisa, valida e reflete sobre o output dos agentes para garantir 
a integridade e qualidade do resultado final.
"""

import re
import ast
from typing import Dict, List, Any, Optional

class NexusReflection:
    """
    O 'Superego' do Nexus. 
    Analisa o que os outros agentes produziram antes de autorizar a entrega.
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.reflection_history = []
        
    async def reflect(self, task: str, result: Any, agent_name: str) -> Dict[str, Any]:
        """
        Refletir sobre o resultado de um agente
        """
        # Extrair texto do resultado
        output_text = self._extract_text(result)
        
        # 1. Análise de Código (se houver)
        code_analysis = self._analyze_code_blocks(output_text)
        
        # 2. Verificação de Alucinação
        hallucination_score = self._check_hallucinations(task, output_text)
        
        # 3. Score de Qualidade Geral (0-10)
        quality_score = self._calculate_quality(code_analysis, hallucination_score, output_text)
        
        reflection = {
            'agent': agent_name,
            'quality_score': quality_score,
            'code_valid': code_analysis['all_valid'],
            'hallucination_detected': hallucination_score > 7,
            'suggestions': self._generate_suggestions(code_analysis, hallucination_score),
            'action': 'approve' if quality_score >= 6 else 'needs_revision'
        }
        
        self.reflection_history.append(reflection)
        return reflection

    def _extract_text(self, result: Any) -> str:
        if isinstance(result, str):
            return result
        if isinstance(result, dict):
            return result.get('output', str(result))
        return str(result)

    def _analyze_code_blocks(self, text: str) -> Dict:
        """Extrai e valida blocos de código via AST"""
        code_blocks = re.findall(r'```python\n(.*?)\n```', text, re.DOTALL)
        if not code_blocks:
            # Tentar sem o identificador de linguagem
            code_blocks = re.findall(r'```\n(.*?)\n```', text, re.DOTALL)
            
        results = []
        all_valid = True
        
        for code in code_blocks:
            try:
                ast.parse(code)
                results.append({'code': code[:50] + "...", 'valid': True})
            except SyntaxError as e:
                all_valid = False
                results.append({
                    'code': code[:50] + "...", 
                    'valid': False, 
                    'error': str(e)
                })
                
        return {
            'found': len(code_blocks) > 0,
            'count': len(code_blocks),
            'all_valid': all_valid,
            'details': results
        }

    def _check_hallucinations(self, task: str, output: str) -> int:
        """Verifica se o agente fugiu muito do tema ou inventou factos"""
        score = 0
        # Exemplo simples: se a tarefa pede algo local e o agente fala de cloud externa
        if 'local' in task.lower() and ('azure' in output.lower() or 'aws' in output.lower()):
            score += 5
            
        # Se o output for demasiado curto para uma tarefa complexa
        if len(task) > 100 and len(output) < 50:
            score += 4
            
        return score

    def _calculate_quality(self, code: Dict, hallucination: int, text: str) -> int:
        score = 8 # Base
        
        if code['found'] and not code['all_valid']:
            score -= 4
        if hallucination > 5:
            score -= 3
        if len(text) < 10:
            score -= 5
            
        return max(0, min(10, score))

    def _generate_suggestions(self, code: Dict, hallucination: int) -> List[str]:
        suggestions = []
        if code['found'] and not code['all_valid']:
            suggestions.append("Fix syntax errors in Python code blocks.")
        if hallucination > 5:
            suggestions.append("Ensure the response stays within the requested context (local/sovereign).")
        return suggestions
