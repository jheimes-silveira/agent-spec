---
id: "agent-spec-architecture-docs"
title: "agent-spec-architecture-docs"
---
# agent-spec-architecture-docs

`Maintenance`
> **Resumo**: Liga ou desliga a documentação técnica de arquitetura do projeto hospedeiro e, no fim do ciclo, atualiza `docs/doc-architecture-technical/` com a Archify.

---

## Invocação

| Comando | Efeito |
|---|---|
| `/agent-spec-architecture-docs` | Mostra estado, path e última atualização |
| `/agent-spec-architecture-docs on` | Habilita; o próximo ciclo atualiza; pode gerar na hora se pedido |
| `/agent-spec-architecture-docs off` | Desabilita as próximas atualizações; a pasta permanece |

## Geração

Path canônico: `shared.architecture_docs.path` → `/docs/doc-architecture-technical/`.

Mínimo: `README.md`, `architecture.html`, `architecture.json`, `diagnosis.html` quando a stack for suportada, `last-update.md`.

Helper de geração: `node tools/architecture-docs/generate.mjs` no clone, ou `.agent-spec/tools/architecture-docs/generate.mjs` no hospedeiro.

Helper de toggle: `node tools/architecture-docs/toggle.mjs --root <hospedeiro> [on|off]` no clone, ou `.agent-spec/tools/architecture-docs/toggle.mjs` no hospedeiro.

Falha da Archify não desfaz o ciclo. No ciclo de testes, `docs/plan-tests/features/{feature}/{version}/status.md` registra `documentação de arquitetura não atualizada`. No fim do run de implementação, o registro vai para `docs/specs/features/{feature}/{version}/status.md`.

Origem: [Archify](https://github.com/tt-a1i/archify) (Apache-2.0). O AgentSpec não vendorize o repositório da Archify.
