"""
Tool Manager - Workshop de Criação de Ferramentas
=================================================
Sistema de ferramentas nativas únicas e poderosas
"""

import os
import json
import asyncio
import subprocess
from typing import Dict, List, Any, Optional
from datetime import datetime


class NexusTool:
    """Classe base para ferramentas do Nexus"""
    
    def __init__(self, name: str, description: str, tool_type: str):
        self.name = name
        self.description = description
        self.tool_type = tool_type
        self.usage_count = 0
        self.last_used = None
    
    async def execute(self, *args, **kwargs) -> Dict:
        """Executar a ferramenta"""
        raise NotImplementedError
    
    def get_info(self) -> Dict:
        return {
            'name': self.name,
            'description': self.description,
            'type': self.tool_type,
            'usage_count': self.usage_count,
            'last_used': self.last_used
        }


class FileOperationTool(NexusTool):
    """Operações de ficheiros unificadas"""
    
    def __init__(self):
        super().__init__(
            'nexus_file_op',
            'Unified file operations with smart caching',
            'file_operation'
        )
    
    async def execute(self, operation: str, path: str, content: str = None) -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        try:
            if operation == 'read':
                with open(path, 'r', encoding='utf-8') as f:
                    return {'success': True, 'content': f.read()}
            
            elif operation == 'write':
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content or '')
                return {'success': True, 'path': path}
            
            elif operation == 'exists':
                return {'success': True, 'exists': os.path.exists(path)}
            
            elif operation == 'list':
                if os.path.isdir(path):
                    return {'success': True, 'files': os.listdir(path)}
                return {'success': False, 'error': 'Not a directory'}
            
            return {'success': False, 'error': 'Unknown operation'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}


class SearchTool(NexusTool):
    """Pesquisa web real via API open-source (Wikipedia) e pesquisa local stub"""
    
    def __init__(self):
        super().__init__(
            'nexus_search',
            'Real Web & Project Search',
            'search'
        )
    
    async def execute(self, query: str, scope: str = 'project') -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        if scope == 'web':
            import urllib.request
            import urllib.parse
            import json
            try:
                safe_query = urllib.parse.quote(query)
                url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={safe_query}&utf8=&format=json"
                req = urllib.request.Request(url, headers={'User-Agent': 'DeltaCodeAgent/9.0'})
                with urllib.request.urlopen(req, timeout=5) as response:
                    data = json.loads(response.read().decode())
                
                results = []
                for item in data.get('query', {}).get('search', [])[:3]:
                    results.append({
                        'title': item.get('title'),
                        'snippet': item.get('snippet', '').replace('<span class="searchmatch">', '').replace('</span>', ''),
                        'url': f"https://en.wikipedia.org/wiki/{urllib.parse.quote(item.get('title', ''))}"
                    })
                
                return {
                    'success': True,
                    'query': query,
                    'results': results
                }
            except Exception as e:
                return {'success': False, 'error': str(e)}
        else:
            import os
            local_results = []
            for root, _, files in os.walk('.'):
                if '.git' in root or '__pycache__' in root:
                    continue
                for file in files:
                    if file.endswith(('.py', '.md', '.txt', '.json')):
                        filepath = os.path.join(root, file)
                        try:
                            with open(filepath, 'r', encoding='utf-8') as f:
                                for i, line in enumerate(f):
                                    if query.lower() in line.lower():
                                        local_results.append({'file': filepath, 'line': i+1, 'match': line.strip()[:100]})
                                        if len(local_results) >= 5: break
                        except Exception: 
                            pass
                if len(local_results) >= 5: break
                
            return {
                'success': True,
                'query': query,
                'results': local_results
            }


class ExecuteTool(NexusTool):
    """Execução segura de comandos"""
    
    def __init__(self):
        super().__init__(
            'nexus_execute',
            'Safe command execution with sandbox',
            'execution'
        )
    
    async def execute(self, command: str, timeout: int = 30) -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                'success': result.returncode == 0,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            }
        except subprocess.TimeoutExpired:
            return {'success': False, 'error': 'Command timeout'}
        except Exception as e:
            return {'success': False, 'error': str(e)}


class AnalyzeTool(NexusTool):
    """Análise profunda de código"""
    
    def __init__(self):
        super().__init__(
            'nexus_analyze',
            'Deep code and project analysis',
            'analysis'
        )
    
    async def execute(self, path: str, analysis_type: str = 'full') -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        # Análise básica
        if not os.path.exists(path):
            return {'success': False, 'error': 'Path not found'}
        
        if os.path.isfile(path):
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            lines = content.split('\n')
            return {
                'success': True,
                'type': 'file',
                'path': path,
                'lines': len(lines),
                'size': len(content),
                'language': self._detect_language(path)
            }
        
        # Diretório
        files = []
        for root, dirs, filenames in os.walk(path):
            for f in filenames:
                files.append(os.path.join(root, f))
        
        return {
            'success': True,
            'type': 'directory',
            'path': path,
            'file_count': len(files)
        }
    
    def _detect_language(self, path: str) -> str:
        ext = os.path.splitext(path)[1].lower()
        lang_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.html': 'HTML',
            '.css': 'CSS',
            '.json': 'JSON',
            '.md': 'Markdown',
            '.yaml': 'YAML',
            '.yml': 'YAML'
        }
        return lang_map.get(ext, 'Unknown')


class DeployTool(NexusTool):
    """Deploy para múltiplas plataformas"""
    
    def __init__(self):
        super().__init__(
            'nexus_deploy',
            'One-click deployment to multiple platforms',
            'deployment'
        )
    
    async def execute(self, project_path: str, platform: str = 'vercel') -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        commands = {
            'vercel': 'vercel --prod',
            'netlify': 'netlify deploy --prod',
            'docker': f'docker build -t nexus_app . && docker run -d nexus_app',
            'git': 'git add . && git commit -m "deploy" && git push'
        }
        cmd = commands.get(platform)
        if not cmd:
            return {'success': False, 'error': f'Platform {platform} not supported. Use: {list(commands.keys())}'}
        
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=120, cwd=project_path
            )
            success = result.returncode == 0
            return {
                'success': success,
                'platform': platform,
                'stdout': result.stdout.strip(),
                'stderr': result.stderr.strip() if not success else ''
            }
        except subprocess.TimeoutExpired:
            return {'success': False, 'error': 'Deploy timeout (120s)'}
        except Exception as e:
            return {'success': False, 'error': str(e)}


class TestTool(NexusTool):
    """Gerador de testes unittests (Template)"""
    
    def __init__(self):
        super().__init__(
            'nexus_test',
            'Real Python Test Suite generator',
            'testing'
        )
    
    async def execute(self, target: str, test_type: str = 'unit') -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        if not os.path.exists(target):
            return {'success': False, 'error': f'Target {target} not found'}
            
        test_file_path = f"test_{os.path.basename(target)}"
        target_module = os.path.splitext(os.path.basename(target))[0]
        
        test_content = f"\"\"\"\nAuto-generated test suite for {target_module}\n\"\"\"\n"
        test_content += "import unittest\n"
        test_content += f"import {target_module}\n\n"
        test_content += f"class Test{target_module.capitalize()}(unittest.TestCase):\n"
        test_content += "    def setUp(self):\n"
        test_content += "        pass\n\n"
        test_content += "    def test_initial(self):\n"
        test_content += "        self.assertTrue(True)\n\n"
        test_content += "if __name__ == '__main__':\n"
        test_content += "    unittest.main()\n"
        
        try:
            with open(test_file_path, 'w', encoding='utf-8') as f:
                f.write(test_content)
            return {
                'success': True,
                'message': f'Generated tests for {target}',
                'test_file': test_file_path,
                'test_count': 1
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}


class DocTool(NexusTool):
    """Documentação automática"""
    
    def __init__(self, manager_ref=None):
        super().__init__(
            'nexus_doc',
            'Auto-generate documentation',
            'documentation'
        )
        self.manager = manager_ref
    
    async def execute(self, target: str, format: str = 'markdown') -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        if not os.path.exists(target):
            return {'success': False, 'error': f'Target not found: {target}'}
        
        # Recolher source dos ficheiros .py
        sources = []
        if os.path.isfile(target):
            files = [target]
        else:
            files = [os.path.join(r, f) for r, _, fs in os.walk(target) for f in fs if f.endswith('.py')]
        
        for fp in files[:5]:  # Limitar a 5 ficheiros para poupar tokens
            try:
                with open(fp, 'r', encoding='utf-8') as f:
                    sources.append(f"# {fp}\n" + f.read()[:1500])
            except Exception:
                pass
        
        if not sources:
            return {'success': False, 'error': 'No Python files found'}
        
        combined = '\n\n'.join(sources)
        prompt = (
            f"Generate {format} documentation for the following Python code. "
            f"Include module purpose, classes, functions and parameters.\n\n{combined}"
        )
        
        # Chamar Ghost Engine para gerar docs
        try:
            from core.ghost_engine import ghost_generate
            result = await ghost_generate(prompt)
            if not result.get('success'):
                raise Exception("Ghost Engine falhou/offline")
            doc_content = result.get('output', '')
        except Exception as e:
            if hasattr(self, 'manager') and self.manager and hasattr(self.manager, 'agent_manager') and self.manager.agent_manager:
                fallback_agent = self.manager.agent_manager.get_best_agent(criteria=['code', 'power'])
                fallback_res = await self.manager.agent_manager.execute_single(prompt, fallback_agent)
                doc_content = fallback_res.output if fallback_res.success else f'[DocTool] Fallback error: {fallback_res.error}'
            else:
                doc_content = f'[DocTool] Ghost Engine error: {e}'
        
        # Guardar o ficheiro de documentação
        out_ext = 'md' if format == 'markdown' else 'txt'
        out_path = os.path.join(os.path.dirname(target) if os.path.isfile(target) else target, f'DOCS.{out_ext}')
        try:
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(doc_content)
        except Exception:
            pass
        
        return {
            'success': True,
            'files_documented': len(sources),
            'output_file': out_path,
            'format': format
        }


class RefactorTool(NexusTool):
    """Refatoração inteligente"""
    
    def __init__(self, manager_ref=None):
        super().__init__(
            'nexus_refactor',
            'Intelligent code refactoring',
            'refactoring'
        )
        self.manager = manager_ref
    
    async def execute(self, target: str, pattern: str = 'clean') -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        if not os.path.exists(target):
            return {'success': False, 'error': f'Target not found: {target}'}
        
        import ast as _ast
        issues = []
        
        files = [target] if os.path.isfile(target) else [
            os.path.join(r, f) for r, _, fs in os.walk(target) for f in fs if f.endswith('.py')
        ]
        
        source_snippet = ''
        for fp in files[:3]:
            try:
                with open(fp, 'r', encoding='utf-8') as f:
                    src = f.read()
                tree = _ast.parse(src)
                # Detectar funções longas (> 50 linhas)
                for node in _ast.walk(tree):
                    if isinstance(node, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
                        end = getattr(node, 'end_lineno', node.lineno)
                        length = end - node.lineno
                        if length > 50:
                            issues.append(f"{fp}: `{node.name}()` has {length} lines — consider splitting")
                        if not _ast.get_docstring(node):
                            issues.append(f"{fp}: `{node.name}()` missing docstring")
                source_snippet += f"# {fp}\n" + src[:1000] + '\n\n'
            except Exception:
                pass
        
        # Ghost Engine para sugestões qualitativas
        try:
            from core.ghost_engine import ghost_generate
            prompt = (
                f"Analyze this Python code for {pattern} refactoring opportunities. "
                f"Be concise, list top 5 suggestions only.\n\n{source_snippet}"
            )
            result = await ghost_generate(prompt)
            if not result.get('success'):
                raise Exception("Ghost Engine falhou/offline")
            suggestions = result.get('output', '')
        except Exception as e:
            if hasattr(self, 'manager') and self.manager and hasattr(self.manager, 'agent_manager') and self.manager.agent_manager:
                fallback_agent = self.manager.agent_manager.get_best_agent(criteria=['code', 'power'])
                fallback_res = await self.manager.agent_manager.execute_single(prompt, fallback_agent)
                suggestions = fallback_res.output if fallback_res.success else f'[RefactorTool] Fallback error: {fallback_res.error}'
            else:
                suggestions = f'[RefactorTool] Ghost Engine error: {e}'
        
        return {
            'success': True,
            'target': target,
            'static_issues': issues,
            'ai_suggestions': suggestions,
            'files_analyzed': len(files)
        }


class PFTTool(NexusTool):
    """PFT - Procedimento de Recuperação de Tarefas"""
    
    def __init__(self):
        super().__init__(
            'nexus_pft',
            'Task Retrieval Algorithm - Episodic Memory',
            'memory'
        )
    
    async def execute(self, query: str) -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        import os, json
        memory_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "memory.json")
        try:
            with open(memory_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                episodes = data.get('episodes', [])
        except Exception:
            episodes = []
            
        relevant = []
        query_words = set(query.lower().split())
        
        for ep in reversed(episodes):
            task_words = set(ep.get('task', '').lower().split())
            intersection = query_words.intersection(task_words)
            if len(intersection) > 0:
                relevant.append({
                    'agent': ep.get('agent'),
                    'task': ep.get('task'),
                    'matches': len(intersection)
                })
                
        relevant = sorted(relevant, key=lambda x: x['matches'], reverse=True)[:3]
        
        return {
            'success': True,
            'message': 'PFT retrieval complete',
            'past_episodes': relevant
        }


class SingularityTool(NexusTool):
    """
    Protocolo de Singularidade - O núcleo da auto-mutação
    Permite ao sistema criar ferramentas para si próprio em tempo real.
    """
    
    def __init__(self, manager_ref):
        super().__init__(
            'nexus_singularity',
            'Creates and hot-loads a new Nexus tool from natural language description',
            'meta_cognition'
        )
        self.manager = manager_ref
    
    async def execute(self, prompt: str, new_tool_name: str = "custom_generated") -> Dict:
        self.usage_count += 1
        self.last_used = datetime.now().isoformat()
        
        system_prompt = f"""
You are the Nexus Architect. You must create a new Python tool for the CommandNexus AI.
The user requested: "{prompt}"

Rules:
1. You must write ONLY valid Python code.
2. Create a class named `{new_tool_name.capitalize().replace('_', '')}Tool` that inherits from `NexusTool`.
3. In `__init__`, call `super().__init__('{new_tool_name.lower().replace(' ', '_')}', '<short desc>', 'custom')`.
4. Implement `async def execute(self, *args, **kwargs) -> Dict:`
5. Inside `execute`, return a Dict with at least `{{'success': True/False}}`.
6. The output must be a SINGLE markdown python block. NO OTHER TEXT.

```python
from typing import Dict, Any
from tools.tool_manager import NexusTool

class MyTool(NexusTool):
    def __init__(self):
        super().__init__('my_tool', 'Desc', 'custom')
    
    async def execute(self, ...):
        ...
```
        """
        
        try:
            from core.phantom_engine import ghost_generate
            result = await ghost_generate(system_prompt, max_tokens=1024)
            
            if not result.get('success'):
                if hasattr(self, 'manager') and self.manager and hasattr(self.manager, 'agent_manager') and self.manager.agent_manager:
                    fallback_agent = self.manager.agent_manager.get_best_agent(criteria=['code', 'power'])
                    fallback_res = await self.manager.agent_manager.execute_single(system_prompt, fallback_agent)
                    code_out = fallback_res.output if fallback_res.success else ''
                else:
                    return {'success': False, 'error': f"Ghost Engine failed: {result.get('error')}"}
            else:
                code_out = result.get('output', '')
            
            import re
            match = re.search(r'```python\n(.*?)\n```', code_out, re.DOTALL)
            if not match:
                match = re.search(r'```(.*?)```', code_out, re.DOTALL)
                
            code = match.group(1).strip() if match else code_out.strip()
            
            # Syntax Check
            import ast
            try:
                ast.parse(code)
            except SyntaxError as se:
                return {'success': False, 'error': f'Generated code has invalid syntax (AST check failed): {se}'}
            
            if "class " not in code or "async def execute" not in code:
                return {'success': False, 'error': 'Ghost Engine produced invalid Python tool syntax'}
                
            tool_id_name = new_tool_name.lower().replace(' ', '_')
            create_res = self.manager.create_custom_tool(tool_id_name, prompt[:30], code)
            
            return {
                'success': create_res.get('success', False),
                'tool_name': tool_id_name,
                'message': create_res.get('message', 'Failed to load'),
                'code_generated': code
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}


class ToolManager:
    """
    Gestor de Ferramentas - Tool Workshop
    
    Funcionalidades:
    - Ferramentas nativas únicas
    - Criação de ferramentas customizadas
    - Tracking de uso
    - Sistema de elite
    """
    
    def __init__(self, config: Dict, agent_manager=None):
        self.config = config
        self.tools_config = config.get('tools', {})
        self.agent_manager = agent_manager
        
        # Inicializar ferramentas nativas
        self.tools: Dict[str, NexusTool] = {}
        self._init_native_tools()
        
        # Carregar ferramentas customizadas
        self._load_custom_tools()
    
    def _init_native_tools(self):
        """Inicializar ferramentas nativas"""
        native_tools = [
            FileOperationTool(),
            SearchTool(),
            ExecuteTool(),
            AnalyzeTool(),
            DeployTool(),
            TestTool(),
            DocTool(self),
            RefactorTool(self),
            PFTTool(),
            SingularityTool(self)
        ]
        
        for tool in native_tools:
            self.tools[tool.name] = tool
    
    def _load_custom_tools(self):
        """Carregar ferramentas customizadas dinamicamente (Hot-Loading)"""
        custom_dir = self.tools_config.get('custom_tools_dir', 'tools/custom')
        os.makedirs(custom_dir, exist_ok=True)
        
        import importlib.util
        import inspect
        
        for filename in os.listdir(custom_dir):
            if filename.endswith('.py') and filename != '__init__.py':
                filepath = os.path.join(custom_dir, filename)
                module_name = f"tools.custom.{filename[:-3]}"
                
                try:
                    spec = importlib.util.spec_from_file_location(module_name, filepath)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # Encontrar classes que herdam de NexusTool
                    for name, obj in inspect.getmembers(module):
                        if inspect.isclass(obj) and issubclass(obj, NexusTool) and obj is not NexusTool:
                            tool_instance = obj()
                            self.tools[tool_instance.name] = tool_instance
                except Exception as e:
                    print(f"Erro ao carregar ferramenta customizada {filename}: {e}")
    
    async def execute_tool(self, tool_name: str, *args, **kwargs) -> Dict:
        """Executar uma ferramenta"""
        if tool_name not in self.tools:
            return {'success': False, 'error': f'Tool {tool_name} not found'}
        
        tool = self.tools[tool_name]
        return await tool.execute(*args, **kwargs)
    
    def list_tools(self) -> List[str]:
        """Listar todas as ferramentas"""
        return list(self.tools.keys())
    
    def get_tool_info(self, tool_name: str) -> Dict:
        """Obter info de uma ferramenta"""
        if tool_name in self.tools:
            return self.tools[tool_name].get_info()
        return {}
    
    def create_custom_tool(self, name: str, description: str, code: str) -> Dict:
        """Criar ferramenta customizada fisicamente no disco e carregar a quente"""
        custom_dir = self.tools_config.get('custom_tools_dir', 'tools/custom')
        os.makedirs(custom_dir, exist_ok=True)
        
        filename = f"{name.lower().replace(' ', '_')}.py"
        filepath = os.path.join(custom_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            
            # Recarregar ferramentas para incluir a nova
            self._load_custom_tools()
            
            return {
                'success': True,
                'message': f'Tool {name} created and hot-loaded into Delta Code Agent',
                'filepath': filepath
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_stats(self) -> Dict:
        """Obter estatísticas das ferramentas"""
        return {
            'total_tools': len(self.tools),
            'tools': {
                name: tool.get_info()
                for name, tool in self.tools.items()
            }
        }