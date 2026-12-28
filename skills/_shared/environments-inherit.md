# Herança de credenciais (environments)

Bloco compartilhado. Consumidores: `agent-spec-qa-cycle`, agentes de QA materializados no host e qualquer login em browser usado pelo framework.

## Com o recurso ativo

1. Leia `environments.enabled` em `.agent-spec/install.json`.
2. Se ativo, resolva `shared.environments.path` na rule e busque a credencial pelo id local no cofre.
3. Helper: `node tools/environments/environments.mjs --root . resolve --id <id>` no clone, ou `node .agent-spec/tools/environments/environments.mjs --root . resolve --id <id>` no hospedeiro.
4. Se o id faltar, chame o fluxo de credencial nova de `/agent-spec-environments` (perguntar e salvar) e siga.
5. Use o valor só na sessão (browser, header, MCP). Não copie para spec, status, bug, evidência ou chat.
6. Nos artefatos, cite o id. Exemplo aceitável: `pré-flight: autenticado com user.local.qa-admin`.

Conta típica do ciclo de QA: `user.<ambiente>.<papel>`.

## Com o recurso desativado

Mantenha o pré-flight atual: credencial de teste em arquivo gitignored, ou pergunta na hora. A skill de environments não lista, não grava e não sincroniza MCP. Não herde do cofre.
