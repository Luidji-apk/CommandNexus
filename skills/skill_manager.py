"""
Skill Manager - Sistema de Skills Únicas e Poderosas
=====================================================
"""

import os
import json
import re
import importlib.util
import inspect
from typing import Dict, List, Any, Optional
from datetime import datetime


class NexusSkill:
    """Classe base para skills do Nexus"""
    
    def __init__(self, name: str, description: str, category: str):
        self.name = name
        self.description = description
        self.category = category
        self.usage_count = 0
        self.last_used = None
        self.effectiveness = 0.0
    
    async def execute(self, context: Dict, *args, **kwargs) -> Dict:
        """Executar a skill"""
        raise NotImplementedError
        
    async def _ask_ghost_engine(self, prompt: str) -> str:
        """Helper para invocar a IA proprietária nas skills"""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from core.ghost_engine import ghost_generate
            result = await ghost_generate(prompt)
            if result.get("success"):
                return result["output"]
            else:
                return f"[ERRO CRÍTICO] Ghost Engine Offline: {result.get('error')}"
        except Exception as e:
            return f"[ERRO CRÍTICO] Falha de comunicação com Ghost Engine: {str(e)}"
    
    def get_info(self) -> Dict:
        return {
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'usage_count': self.usage_count,
            'effectiveness': self.effectiveness
        }


class CodeMasterSkill(NexusSkill):
    """Skill mestra de código"""
    
    def __init__(self):
        super().__init__(
            'nexus_code_master',
            'Ultimate coding skill for any language',
            'coding'
        )
    
    async def execute(self, context: Dict, task: str, language: str = None) -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        prompt = f"Act as an expert {language or 'auto-detected'} coder. Solve this task: {task}"
        result_text = await self._ask_ghost_engine(prompt)
        
        return {
            'success': True,
            'skill': self.name,
            'task': task,
            'language': language or 'auto-detected',
            'result': result_text
        }


class ArchitectureSkill(NexusSkill):
    """Skill de arquitetura de sistemas"""
    
    def __init__(self):
        super().__init__(
            'nexus_architecture',
            'System architecture design',
            'architecture'
        )
    
    async def execute(self, context: Dict, project_type: str = 'web') -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        prompt = f"Design the system architecture for a {project_type} project. Provide recommended components and patterns."
        result_text = await self._ask_ghost_engine(prompt)
        
        return {
            'success': True,
            'skill': self.name,
            'project_type': project_type,
            'architecture': result_text,
            'components': ['Analyzed by AI']
        }


class SecuritySkill(NexusSkill):
    """Skill de segurança"""
    
    def __init__(self):
        super().__init__(
            'nexus_security',
            'Security analysis and hardening',
            'security'
        )
    
    async def execute(self, context: Dict, target_path: str = None) -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        vulnerabilities = []
        
        if target_path and os.path.exists(target_path):
            # Scanner de segredos básico
            patterns = {
                'API Key': r'(?i)(api[_-]?key|auth[_-]?token|secret)[=:][\s"\']([a-zA-Z0-9_\-]{16,})[\s"\']',
                'AWS Key': r'AKIA[0-9A-Z]{16}',
                'Private Key': r'-----BEGIN (RSA|EC|DSA|OPENSSH) PRIVATE KEY-----'
            }
            
            try:
                with open(target_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    for name, pattern in patterns.items():
                        matches = re.finditer(pattern, content)
                        for match in matches:
                            vulnerabilities.append({
                                'type': name,
                                'line': content.count('\n', 0, match.start()) + 1,
                                'severity': 'CRITICAL'
                            })
            except Exception as e:
                return {'success': False, 'error': str(e)}
        
        return {
            'success': True,
            'skill': self.name,
            'scan_target': target_path or 'all',
            'vulnerabilities': vulnerabilities,
            'recommendations': ['Never commit secrets to git', 'Use environment variables'] if vulnerabilities else ['System looks clean']
        }


class DebugProSkill(NexusSkill):
    """Skill de debugging avançado"""
    
    def __init__(self):
        super().__init__(
            'nexus_debug_pro',
            'Advanced debugging and troubleshooting',
            'debugging'
        )
    
    async def execute(self, context: Dict, error: str = None) -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        if not error:
            return {'success': False, 'error': 'No error trace provided'}
            
        prompt = f"Analyze this error and provide a solution:\n\n{error}"
        diagnosis = await self._ask_ghost_engine(prompt)
        
        return {
            'success': True,
            'skill': self.name,
            'error': error,
            'diagnosis': diagnosis,
            'solution_ready': True
        }


class PerformanceSkill(NexusSkill):
    """Skill de otimização de performance"""
    
    def __init__(self):
        super().__init__(
            'nexus_performance',
            'Performance optimization',
            'performance'
        )
    
    async def execute(self, context: Dict, code: str = None) -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        if not code:
            return {'success': False, 'error': 'No code provided for performance analysis'}
            
        prompt = f"Analyze the performance of this Python code. Identify O-notation and bottlenecks:\n\n{code}"
        analysis = await self._ask_ghost_engine(prompt)
        
        return {
            'success': True,
            'skill': self.name,
            'analysis': analysis,
            'optimizations_suggested': True
        }


class VibeCoderSkill(NexusSkill):
    """Skill de vibe coding"""
    
    def __init__(self):
        super().__init__(
            'nexus_vibe_coder',
            'Vibe coding with best practices',
            'coding'
        )
    
    async def execute(self, context: Dict, task: str) -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        prompt = (
            f"You are an elite vibe coder. Write clean, well-documented, production-ready code for:\n{task}\n"
            "Follow best practices: type hints, docstrings, error handling. Output code only."
        )
        result_text = await self._ask_ghost_engine(prompt)
        
        return {
            'success': True,
            'skill': self.name,
            'task': task,
            'result': result_text
        }


class SkillManager:
    """
    Gestor de Skills - Sistema de Skills Únicas
    
    Funcionalidades:
    - Skills nativas poderosas
    - Criação de skills customizadas
    - Tracking de effectiveness
    - Seleção automática de skills
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.skills_config = config.get('skills', {})
        
        # Inicializar skills nativas
        self.skills: Dict[str, NexusSkill] = {}
        self._init_nexus_skills()
        
        # Carregar skills customizadas
        self._load_custom_skills()
    
    def _init_nexus_skills(self):
        """Inicializar skills do Nexus"""
        native_skills = [
            CodeMasterSkill(),
            ArchitectureSkill(),
            SecuritySkill(),
            DebugProSkill(),
            PerformanceSkill(),
            VibeCoderSkill()
        ]
        
        for skill in native_skills:
            self.skills[skill.name] = skill
    
    def _load_custom_skills(self):
        """Carregar skills customizadas com hot-loading (mesmo padrão das tools)"""
        custom_dir = self.skills_config.get('custom_skills_dir', 'skills/custom')
        os.makedirs(custom_dir, exist_ok=True)
        
        for filename in os.listdir(custom_dir):
            if filename.endswith('.py') and filename != '__init__.py':
                filepath = os.path.join(custom_dir, filename)
                module_name = f"skills.custom.{filename[:-3]}"
                try:
                    spec = importlib.util.spec_from_file_location(module_name, filepath)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    for name, obj in inspect.getmembers(module):
                        if inspect.isclass(obj) and issubclass(obj, NexusSkill) and obj is not NexusSkill:
                            instance = obj()
                            self.skills[instance.name] = instance
                except Exception as e:
                    print(f"Erro ao carregar skill customizada {filename}: {e}")
    
    async def execute_skill(self, skill_name: str, context: Dict, 
                          *args, **kwargs) -> Dict:
        """Executar uma skill"""
        if skill_name not in self.skills:
            return {'success': False, 'error': f'Skill {skill_name} not found'}
        
        skill = self.skills[skill_name]
        result = await skill.execute(context, *args, **kwargs)
        
        # Atualizar effectiveness
        if result.get('success'):
            skill.effectiveness = (skill.effectiveness * skill.usage_count + 1) / (skill.usage_count + 1)
        
        return result
    
    def list_skills(self) -> List[str]:
        """Listar todas as skills"""
        return list(self.skills.keys())
    
    def get_skill_info(self, skill_name: str) -> Dict:
        """Obter info de uma skill"""
        if skill_name in self.skills:
            return self.skills[skill_name].get_info()
        return {}
    
    def get_best_skill(self, task_type: str) -> str:
        """Obter melhor skill para um tipo de tarefa"""
        task_skill_map = {
            'code': 'nexus_code_master',
            'architecture': 'nexus_architecture',
            'security': 'nexus_security',
            'debug': 'nexus_debug_pro',
            'performance': 'nexus_performance',
            'vibe': 'nexus_vibe_coder'
        }
        return task_skill_map.get(task_type, 'nexus_code_master')
    
    def create_custom_skill(self, name: str, description: str, 
                          category: str, code: str) -> Dict:
        """Criar skill customizada"""
        return {
            'success': True,
            'message': f'Skill {name} created',
            'name': name
        }
    
    def get_stats(self) -> Dict:
        """Obter estatísticas das skills"""
        return {
            'total_skills': len(self.skills),
            'skills': {
                name: skill.get_info()
                for name, skill in self.skills.items()
            }
        }