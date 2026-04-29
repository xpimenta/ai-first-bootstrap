<<<<<<< HEAD
# ai-first-bootstrap
=======
# ai-first-bootstrap (Python CLI)

CLI para bootstrap de governança AI-First em projetos .NET, com foco em qualidade arquitetural, execução com agentes especialistas e trilhos de segurança/autonomia.

## O que o bootstrap cria

- Estrutura canônica de documentação em `docs/`
- `AI_GUIDELINES.md` com políticas de:
  - brainstorm inicial para escolha de arquitetura
  - snapshot da arquitetura atual em projetos existentes
  - roteamento especialista-first
  - uso, pesquisa e catálogo de skills reutilizáveis
  - context engineering
  - intake de tarefa (chat-first)
  - rastreio de progresso
  - autonomia (`Step` vs `Auto`)
  - segurança (Security Reviewer)
- Catálogo/index de documentação
- Agentes base em `docs/ai-agents/`
- Template de entrada de tarefa em `docs/templates/agent-task-entry-template.md`
- Tracker em `docs/30-delivery-ops/agent-task-progress.md`
- Script de gate `scripts/ai-quality-gate.sh`

## Comandos

- `ai-first-bootstrap help`
- `ai-first-bootstrap init`
- `ai-first-bootstrap inventory`
- `ai-first-bootstrap architecture`
- `ai-first-bootstrap index`
- `ai-first-bootstrap agents`
- `ai-first-bootstrap gate`
- `ai-first-bootstrap all`

## Uso local

```bash
cd ai-first-bootstrap
python -m ai_first_bootstrap.cli help
python -m ai_first_bootstrap.cli all --root /caminho/do/projeto
python -m ai_first_bootstrap.cli architecture --root /caminho/do/projeto
```

## Fluxo recomendado

Para projeto existente:

```bash
python -m ai_first_bootstrap.cli all --root /caminho/do/projeto
```

Depois peça para a IA analisar `docs/10-architecture/current-architecture-snapshot.md` e pergunte ao usuário se existe recomendação arquitetural. Se não existir, siga o default: preservar a arquitetura detectada e melhorar com Clean Code + Clean Architecture de forma incremental.

Para projeto novo:

Peça ao usuário a arquitetura desejada antes de implementar. Se nada especializado for informado, use Clean Code + Clean Architecture pragmática como default. DDD, CQRS, Event-driven e Microservices só entram quando forem solicitados ou tecnicamente justificados.

## Instalação em modo dev

```bash
cd ai-first-bootstrap
pip install -e .
ai-first-bootstrap help
```

## Consistência esperada após bootstrap

```bash
test -f AI_GUIDELINES.md
test -f docs/10-architecture/current-architecture-snapshot.md
test -f docs/10-architecture/architecture-brainstorm.md
test -f docs/ai-agents/07-routing-policy.md
test -f docs/ai-agents/08-context-engineering-policy.md
test -f docs/ai-agents/09-autonomy-mode-policy.md
test -f docs/ai-agents/10-security-reviewer.md
test -f docs/ai-agents/11-skills-usage-policy.md
test -f docs/ai-agents/12-skills-catalog.md
test -f docs/30-delivery-ops/agent-task-progress.md
test -f docs/templates/agent-task-entry-template.md
```

Opcional: executar o gate:

```bash
bash scripts/ai-quality-gate.sh
```
>>>>>>> 3602649 (chore: initial commit)
