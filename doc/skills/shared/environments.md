---
id: "agent-spec-environments"
title: "agent-spec-environments"
---
# agent-spec-environments

`Maintenance`
> **Resumo**: Gerencia o cofre local de dados sensíveis do projeto hospedeiro. Liga ou desliga o recurso, cadastra credencial por id local, lista valores mascarados e alinha os arquivos MCP dos hosts.

---

## Invocação

| Comando | Efeito |
|---|---|
| `/agent-spec-environments` | Mostra estado, path do cofre e grupos, sem revelar segredo |
| `/agent-spec-environments on` | Ativa, prepara o cofre e o `.gitignore` |
| `/agent-spec-environments off` | Desativa a gestão; o cofre permanece |
| `/agent-spec-environments list` | Lista ids, grupos e ambientes com valores mascarados |
| `/agent-spec-environments add` | Pergunta arquivo, id e campos, e salva |
| `/agent-spec-environments sync-mcp` | Aponta e alinha os arquivos MCP dos hosts |
| `/agent-spec-environments resolve <id>` | Uso interno; autentica sem ecoar o segredo no artefato |

Path canônico: `shared.environments.path` (padrão `/docs/environments/`). A skill relê a rule a cada execução.

Helper: `node tools/environments/environments.mjs` no clone, ou `.agent-spec/tools/environments/environments.mjs` no hospedeiro.

## Cofre

O cofre aceita N arquivos `{group}.json`. Grupos iniciais sugeridos: `users.json`, `mcp.json`, `api-keys.json`. `index.json` não guarda segredo. Os JSON do cofre ficam no `.gitignore`.

Com o recurso ativo, o ciclo de QA e o login em browser herdam a credencial pelo id (`skills/_shared/environments-inherit.md`). Com desativado, o framework segue o pré-flight atual.

Se a skill for chamada com o recurso desativado, informa o bloqueio, pergunta se deseja ativar e, depois de ativar, executa o pedido.
