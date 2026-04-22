"""
Project Layer - Gestão de projetos complexos
============================================
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ProjectState:
    """Estado de um projeto"""
    name: str
    path: str
    created_at: datetime = field(default_factory=datetime.now)
    last_modified: datetime = field(default_factory=datetime.now)
    agents_assigned: List[str] = field(default_factory=list)
    status: str = "active"
    complexity: int = 5


class ProjectLayer:
    """
    Project Layer - Camada de gestão de projetos
    
    Responsabilidades:
    - Análise de projetos complexos
    - Coordenação de múltiplos agentes em projetos
    - Gestão de dependências e estrutura de projetos
    - Planeamento de execução
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.projects: Dict[str, ProjectState] = {}
        self.active_project: Optional[ProjectState] = None
        
    def create_project(self, name: str, path: str) -> ProjectState:
        """Criar novo projeto"""
        project = ProjectState(name=name, path=path)
        self.projects[name] = project
        self.active_project = project
        return project
    
    def get_project(self, name: str) -> Optional[ProjectState]:
        """Obter projeto pelo nome"""
        return self.projects.get(name)
    
    def list_projects(self) -> List[str]:
        """Listar todos os projetos"""
        return list(self.projects.keys())
    
    def analyze_complexity(self, project_path: str) -> Dict[str, Any]:
        """Analisar complexidade real de um projeto"""
        import os
        
        if not os.path.exists(project_path):
            return {
                "complexity_score": 1,
                "estimated_agents": 1,
                "recommended_strategy": "sequential",
                "estimated_time": "low",
                "error": "Path not found"
            }
            
        file_count = 0
        total_lines = 0
        dependencies_found = []
        
        for root, dirs, files in os.walk(project_path):
            # Ignore hidden dirs and specific folders
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('__pycache__', 'node_modules', 'venv')]
            for file in files:
                file_count += 1
                if file in ['requirements.txt', 'package.json', 'Cargo.toml', 'go.mod']:
                    dependencies_found.append(file)
                
                # Estimate lines for source files
                if file.endswith(('.py', '.js', '.ts', '.cpp', '.h', '.html', '.css')):
                    try:
                        with open(os.path.join(root, file), 'r', encoding='utf-8') as f:
                            total_lines += sum(1 for line in f)
                    except:
                        pass
                        
        # Calculo da complexidade (escala 1 a 10)
        complexity_score = 1
        if file_count > 10: complexity_score += 1
        if file_count > 50: complexity_score += 2
        if total_lines > 1000: complexity_score += 2
        if total_lines > 5000: complexity_score += 2
        if dependencies_found: complexity_score += 2
        
        complexity_score = min(10, complexity_score)
        
        # Estratégia recomendada
        strategy = self.get_best_strategy(complexity_score)
        
        return {
            "complexity_score": complexity_score,
            "estimated_agents": min(4, max(1, complexity_score // 2)),
            "recommended_strategy": strategy,
            "estimated_time": "high" if complexity_score > 7 else ("medium" if complexity_score > 4 else "low"),
            "files_analyzed": file_count,
            "lines_of_code": total_lines,
            "dependencies_files": dependencies_found
        }
    
    def assign_agent(self, project_name: str, agent_name: str) -> bool:
        """Atribuir agente a um projeto"""
        project = self.projects.get(project_name)
        if project:
            if agent_name not in project.agents_assigned:
                project.agents_assigned.append(agent_name)
            return True
        return False
    
    def get_best_strategy(self, complexity: int) -> str:
        """Determinar melhor estratégia baseado na complexidade"""
        if complexity <= 3:
            return "sequential"
        elif complexity <= 7:
            return "hybrid"
        else:
            return "parallel"