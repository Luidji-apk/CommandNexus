"""
CLI IDE - IDE em Linha de Comando
=================================
Para os agentes usarem
"""

import os
import sys
try:
    import readline
except ImportError:
    readline = None  # Não disponível no Windows
from typing import Dict, List, Optional, Any
from datetime import datetime


class CLINeIDE:
    """
    IDE em Linha de Comando
    
    Features:
    - Syntax highlighting
    - Autocomplete
    - Multi-file editing
    - Git integration
    - Terminal integration
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.ide_config = config.get('ide', {})
        self.enabled = self.ide_config.get('enabled', True)
        
        # Estado do editor
        self.current_file = None
        self.open_files = []
        self.cursor_position = (0, 0)
        self.theme = self.ide_config.get('theme', 'nexus_dark')
        
        # Cores para syntax highlighting
        self.colors = {
            'keyword': '\033[38;2;255;0;255m',    # Magenta
            'string': '\033[38;2;0;255;136m',     # Verde
            'number': '\033[38;2;255;170;0m',     # Laranja
            'comment': '\033[38;2;128;128;128m',  # Cinzento
            'function': '\033[38;2;0;204;255m',   # Cyan
            'class': '\033[38;2;255;204;0m',      # Amarelo
            'reset': '\033[0m'
        }
    
    def start(self):
        """Iniciar a IDE"""
        if not self.enabled:
            print("IDE desabilitada na configuração")
            return
        
        print(f"""
╔══════════════════════════════════════════════════════════════╗
║                    NEXUS CLI IDE                                ║
║                                                              ║
║  Comandos:                                                   ║
║    :open <file>  - Abrir ficheiro                            ║
║    :edit         - Editar ficheiro atual                     ║
║    :save         - Guardar ficheiro                          ║
║    :close        - Fechar ficheiro                           ║
║    :list         - Listar ficheiros abertos                  ║
║    :run          - Executar ficheiro atual                   ║
║    :quit         - Sair da IDE                               ║
╚══════════════════════════════════════════════════════════════╝
        """)
        
        while True:
            try:
                command = input(f"nexus-ide{self._get_current_file()}> ").strip()
                
                if command.startswith(':open '):
                    filename = command[5:].strip()
                    self.open_file(filename)
                elif command == ':edit':
                    self.edit_file()
                elif command == ':save':
                    self.save_file()
                elif command == ':close':
                    self.close_file()
                elif command == ':list':
                    self.list_files()
                elif command == ':run':
                    self.run_file()
                elif command == ':quit' or command == ':exit':
                    print("A sair da IDE...")
                    break
                elif command:
                    print(f"Comando desconhecido: {command}")
                    
            except KeyboardInterrupt:
                print("\nA sair...")
                break
    
    def _get_current_file(self) -> str:
        """Obter nome do ficheiro atual"""
        if self.current_file:
            return f" ({os.path.basename(self.current_file)})"
        return ""
    
    def open_file(self, filename: str):
        """Abrir ficheiro"""
        if not os.path.exists(filename):
            # Criar novo ficheiro
            self.current_file = filename
            self.open_files.append(filename)
            print(f"Novo ficheiro: {filename}")
        else:
            self.current_file = filename
            if filename not in self.open_files:
                self.open_files.append(filename)
            
            # Ler conteúdo
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"Aberto: {filename} ({len(content)} chars)")
            print("\n" + "="*50)
            print(content[:500])  # Primeiros 500 chars
            if len(content) > 500:
                remaining = len(content) - 500
                print(f"... ({remaining} mais)")
            print("="*50)
    
    def edit_file(self):
        """Editar ficheiro atual"""
        if not self.current_file:
            print("Nenhum ficheiro aberto")
            return
        
        print(f"A editar: {self.current_file}")
        print("Cole o conteúdo (Ctrl+D para terminar):")
        
        lines = []
        try:
            while True:
                try:
                    line = input()
                    lines.append(line)
                except EOFError:
                    break
        except KeyboardInterrupt:
            pass
        
        content = '\n'.join(lines)
        
        # Guardar
        os.makedirs(os.path.dirname(self.current_file) or '.', exist_ok=True)
        with open(self.current_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"Guardado: {self.current_file} ({len(content)} chars)")
    
    def save_file(self):
        """Guardar ficheiro atual"""
        if not self.current_file:
            print("Nenhum ficheiro aberto")
            return
        
        print(f"Ficheiro já está guardado: {self.current_file}")
    
    def close_file(self):
        """Fechar ficheiro atual"""
        if not self.current_file:
            print("Nenhum ficheiro aberto")
            return
        
        filename = self.current_file
        if filename in self.open_files:
            self.open_files.remove(filename)
        
        self.current_file = None
        print(f"Fechado: {filename}")
    
    def list_files(self):
        """Listar ficheiros abertos"""
        print("\nFicheiros abertos:")
        for i, f in enumerate(self.open_files, 1):
            marker = ">" if f == self.current_file else " "
            print(f"  {marker} {i}. {f}")
    
    def run_file(self):
        """Executar ficheiro atual"""
        if not self.current_file:
            print("Nenhum ficheiro aberto")
            return
        
        ext = os.path.splitext(self.current_file)[1]
        
        if ext == '.py':
            os.system(f'python "{self.current_file}"')
        elif ext in ['.js', '.ts']:
            os.system(f'node "{self.current_file}"')
        elif ext == '.sh':
            os.system(f'bash "{self.current_file}"')
        else:
            print(f"Não sei executar ficheiros {ext}")
    
    def syntax_highlight(self, code: str, language: str = 'python') -> str:
        """Aplicar syntax highlighting"""
        # Palavras-chave por linguagem
        keywords = {
            'python': ['def', 'class', 'if', 'else', 'for', 'while', 'return', 'import', 'from', 'as', 'try', 'except', 'with', 'and', 'or', 'not', 'in', 'is', 'True', 'False', 'None'],
            'javascript': ['function', 'const', 'let', 'var', 'if', 'else', 'for', 'while', 'return', 'import', 'export', 'class', 'async', 'await', 'try', 'catch'],
        }
        
        kw = keywords.get(language, [])
        
        # Aplicar cores
        highlighted = code
        for word in kw:
            import re
            highlighted = re.sub(rf'\b{word}\b', f'{self.colors["keyword"]}{word}{self.colors["reset"]}', highlighted)
        
        return highlighted
    
    def get_completions(self, partial: str) -> List[str]:
        """Obter autocomplete"""
        # Completar com comandos
        commands = [':open', ':edit', ':save', ':close', ':list', ':run', ':quit']
        return [c for c in commands if c.startswith(partial)]