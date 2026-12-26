# Invocação de subagente por host

Este contrato vale para executor, Gate 1, Gate 2, `agent-spec-qa-test-generator` e o especialista de `debt-resolution`. Toda menção a `Agent(...)` nas skills significa a ferramenta de subagente do host atual.

O orquestrador **não** implementa a task na sessão principal. Suíte verde, código já presente e auditoria manual **não** substituem a invocação.

## Ferramenta por host

| Host | Como invocar | Tipo do especialista |
|---|---|---|
| Claude Code | `Agent` com `subagent_type` | nome do arquivo em `.claude/agents/` |
| Cursor | `Task` com `subagent_type` | nome do arquivo em `.cursor/agents/` (também vale `.claude/agents/`) |
| Antigravity | `invoke_subagent` | nome do arquivo em `.agents/agents/` |
| OpenCode | `subagent` | nome do arquivo em `.opencode/agents/` |

No Cursor, **não** passe `model: sonnet`, `opus`, `flash` ou `pro`. Esses rótulos não são slugs do `Task`. Omita `model` ou use um slug listado na sessão.

## Cursor — tipo ausente na sessão

O Cursor só registra subagente customizado se o arquivo estiver em `.cursor/agents/` ou `.claude/agents/`. Arquivo só em `.agents/agents/` **não** entra no enum do `Task`.

Se o `agent_name` (ou o gate) **não** estiver em `available_subagent_types`:

1. Leia o markdown do agente no diretório do host (`.cursor/agents/`, senão `.agents/agents/`).
2. Invoque `Task` com `subagent_type: "generalPurpose"`.
3. No `prompt`, cole o corpo completo desse markdown **antes** do prompt da task/gate.
4. Logue em `_run/workflow-report.md`: `[T{N}] executor invocado: <agent_name>` (o nome resolvido, não `generalPurpose`).

Se o arquivo do agente não existir, pare e peça o registro do executor. Não implemente na sessão principal.

## Evidência

A linha canônica é `[T{N}] executor invocado: <agent_name>`. `<agent_name>` é o identificador do agente (`kanbanflow-flutter-developer`, `__default__`). Frase descritiva (`auditoria kit…`) **não** conta como invocação.

Gates também são subagentes. `flutter test` na sessão principal **não** é Gate 1.