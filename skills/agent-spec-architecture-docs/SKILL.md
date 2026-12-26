---
name: agent-spec-architecture-docs
description: Gera ou atualiza a documentação técnica de arquitetura do projeto hospedeiro em docs/doc-architecture-technical/ com a Archify, e liga ou desliga o recurso. Use /agent-spec-architecture-docs, /agent-spec-architecture-docs on, /agent-spec-architecture-docs off, ou no fim de um ciclo quando architectureDocs.enabled for true.
user-invocable: true
argument-hint: "[on|off]  — sem argumento mostra o estado; on/off altera o manifesto; no fim do ciclo gera a pasta"
---

# /agent-spec-architecture-docs

A documentação descreve o **projeto hospedeiro**, não o repositório AgentSpec.

Path canônico: `shared.architecture_docs.path` → `/docs/doc-architecture-technical/`.

Licença da Archify: Apache-2.0. Origem: https://github.com/tt-a1i/archify. Não vendorize o repositório inteiro da Archify dentro do AgentSpec.

## Toggle

| Invocação | Efeito |
|---|---|
| `on` | `architectureDocs.enabled: true` no manifesto e no always-on; próximo ciclo atualiza; se o usuário pedir, gera agora |
| `off` | `enabled: false`; ciclos seguintes não atualizam; a pasta permanece |
| sem argumento | mostra estado, path e última atualização |

Helper: `node tools/architecture-docs/toggle.mjs --root <hospedeiro> [on|off]` no clone, ou `node .agent-spec/tools/architecture-docs/toggle.mjs --root <hospedeiro> [on|off]` no projeto instalado.

Não apague a pasta ao desligar.

## Geração (fim de ciclo ou pedido explícito)

1. Leia `.agent-spec/install.json`. Se `architectureDocs.enabled` for false, encerre sem escrever a pasta.
2. Confira Node.js (>= 18) e a skill `archify` no diretório de skills do host. Se o Node estiver ausente, grave `last-update.md` com resultado `falha`, atualize o índice humano certo com `documentação de arquitetura não atualizada` e encerre sem desfazer o ciclo. No ciclo de testes, o índice é `shared.test_status.path`. No fim do run de implementação, o índice é `shared.status.path`.
3. Rode o helper, se existir: `node tools/architecture-docs/generate.mjs --root <hospedeiro> --cycle "<ciclo>" --feature <feature> --version <versão> [--status-scope specs|tests]` no clone do framework, ou `node .agent-spec/tools/architecture-docs/generate.mjs --root <hospedeiro> --cycle "<ciclo>" --feature <feature> --version <versão> [--status-scope specs|tests]` no projeto instalado, ou o CLI da Archify. Use `--status-scope tests` quando a geração vier do ciclo de testes.
4. Mínimo obrigatório na pasta:
   - `README.md` (índice humano em pt-BR)
   - `architecture.html` + `architecture.json`
   - `diagnosis.html` quando a stack for suportada
   - `last-update.md`
5. Diagrama: `meta.locale` = `pt-BR`. Diagnóstico: a CLI 3.4 da Archify aceita só `en|zh-CN` em `code-analysis prepare`; use `en` até a lib aceitar `pt-BR`.
6. Tipos extras (workflow, sequence, dataflow) só com evidência do ciclo.
7. Falha (Node ausente, validação, browser-check): não desfaça o ciclo; grave a falha em `last-update.md`; no índice humano do ciclo correspondente use `documentação de arquitetura não atualizada`.

## Fluxo Archify

- Diagrama: `draft architecture --repo-root <hospedeiro>` quando útil; escreva `architecture.json` com evidência; `finalize architecture architecture.json architecture.html --quality showcase --json`.
- Diagnóstico: `code-analysis prepare <hospedeiro> --out <tmp> --locale en` e copie o HTML para `diagnosis.html`.
- Não gere no meio do ciclo. Só no fim, depois do índice humano daquele ciclo.

## Entrada

$ARGUMENTS
