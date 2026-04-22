# Delta Code Agent - Unified AI Hub

## Visão Geral

**Delta Code Agent** é um hub de IA unificado e soberano que combina múltiplos agentes CLI (Cline, Gemini, Hermes, etc.) numa única interface poderosa, eliminando a necessidade de alternar entre terminais.

## Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                     COMMAND NEXUS V9                           │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   Cline     │  │  Gemini    │  │   Hermes    │  + mais...    │
│  │   Agent     │  │   Agent    │  │   Agent     │              │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘              │
│         │                │                │                     │
│         └────────────────┼────────────────┘                     │
│                          ▼                                       │
│              ┌───────────────────────┐                          │
│              │   NEXUS CORE BRAIN    │                          │
│              │  - Auto-seleção       │                          │
│              │  - Análise dinâmica  │                          │
│              │  - Orquestração      │                          │
│              │  - Weapon Mode       │                          │
│              └───────────┬───────────┘                          │
│                          │                                       │
│         ┌────────────────┼────────────────┐                     │
│         ▼                ▼                ▼                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │  TUI Layer  │  │   Project   │  │    Tool     │              │
│  │  + Dashboard│  │   Layer    │  │  Workshop   │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
│                                                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   Skills    │  │   Token     │  │    IDE     │              │
│  │   System    │  │  Optimizer  │  │   (CLI)    │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
└─────────────────────────────────────────────────────────────────┘
```

## Características Principais

### 🔮 Nexus Core Brain
- Análise automática de capacidades de cada agente
- Seleção dinâmica do melhor agente para cada tarefa
- Orquestração de múltiplos agentes em paralelo
- Weapon Mode para missões críticas

### 🎯 TUI Avançada
- Interface terminal rica e interactiva
- Dashboard em tempo real (canto superior esquerdo)
- Visualização de pensamento e ações dos agentes
- Parallel mode com stream simultâneo

### 🛠️ Tool Workshop
- Criação de ferramentas nativas do zero
- Sistema de ferramentas de elite
- Sem duplicações - cada ferramenta é única
- Desenvolvimento contínuo

### ⚔️ Skills System
- Skills únicas e poderosas desenvolvidas especificamente
- Integração nativa com todos os agentes
- Aprendizado e adaptação

### 💎 Token Optimizer
- Poupança máxima de tokens sem comprometer performance
- Seleção inteligente de modelos (free vs local vs paid)
- Compressão inteligente de contexto

### 📁 Project Layer
- Gestão avançada de projetos complexos
- Integração com sistemas de versão
- Análise de código profunda

### 💻 CLI IDE
- IDE em linha de comando para os agentes
- Syntax highlighting
- Autocomplete
- Debugging avançado

## Instalação

```bash
# Clonar ou criar o diretório
git clone https://github.com/seu-user/DeltaCodeAgent.git
cd DeltaCodeAgent

# Instalar dependências
pip install -r requirements.txt

# Executar
python nexus.py
```

## Uso

```bash
# Iniciar o Nexus
python nexus.py

# Modos disponíveis:
# - Interactive mode (padrão)
# - Command mode: nexus.py "sua tarefa"
# - Parallel mode: nexus.py --parallel "tarefa1" "tarefa2"
```

## Configuração

Edite `config/nexus.yaml` para personalizar:
- Agentes ativos
- Preferências de modelos
- Configurações de UI
- Tool paths

## Requisitos

- Python 3.10+
- Acesso a CLI dos agentes (Cline, Gemini, etc.)
- Terminal que suporte cores ANSI

## Licença

MIT License - Uso local privado

---

**Nota**: Este projeto é para uso local e privado. Não distribua informações sensíveis.