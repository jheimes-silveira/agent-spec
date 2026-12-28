---
id: "environments"
title: "Cofre de dados sensíveis (environments)"
sidebar_position: 5
---
# Cofre de dados sensíveis (environments)

Recurso opcional do projeto hospedeiro. Quando ativo, as credenciais ficam num cofre local e o restante do framework cita só o id.

Path padrão:

```text
docs/environments/
```

A preferência vive na rule `shared.environments.path`. Alterar a rule altera onde as credenciais são salvas.

## Arquivos

| Arquivo | Função |
|---|---|
| `README.md` | índice humano em pt-BR, sem segredo; pode ser versionado |
| `index.json` | ids, grupos, ambientes e apontamentos MCP; sem senha |
| `{group}.json` | um grupo por arquivo; N arquivos no cofre |

Os JSON não entram no git.

## Liga e desliga

- wizard de instalação, depois da documentação de arquitetura;
- `/agent-spec-environments on|off`.

Desligar não apaga o cofre. Always-on mostra `Dados sensíveis (environments): ativo` ou `desativado`, sem path de senha e sem lista de contas.

## MCP

A fonte do segredo é o cofre. O host continua lendo o arquivo MCP da ferramenta (`.cursor/mcp.json`, `opencode.jsonc` e equivalentes). A allowlist `.mcp.json` do framework permanece Serena + Context7.
