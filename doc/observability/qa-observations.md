---
id: "qa-observations"
title: "_run/run-report.md"
sidebar_position: 2
---
# Relatório do run (`_run/run-report.md`)

O arquivo canônico de débito e de revisão humana do run é `_run/run-report.md`. O nome antigo `qa-observations.md` permanece só como legado de features ainda não migradas.

`_run/run-report.md` **não** é append-only. É um snapshot reescrito por inteiro a cada task concluída ou bloqueada e ao fim do run. Telemetria de pipeline (`base_sha`, retries, paralelismo, `requires_qa_revalidation`, executor invocado, gates) vive em `_run/workflow-report.md`.

O snapshot tem quatro seções, sempre nesta ordem:

1. **Resumo do Run** — tabela das tasks concluídas.
2. **Débitos Técnicos Não Resolvidos** — baixos anotados pela política débito-controlado.
3. **Tasks Bloqueadas** — tasks que esgotaram as 3 tentativas.
4. **Notas para Revisão Humana** — só o que ajuda um humano a julgar o run.

> **Importante**: na **política débito-controlado** atual, `APROVADO_COM_OBSERVACOES` (Gate 1) e `approved_with_observations` (Gate 2) são vereditos válidos para tasks com apenas `baixo` em categorias `code_review_only` (code_quality, naming, style, documentation, dead_code, imports). Esses problemas viram **débito anotado** na seção 2 de `_run/run-report.md` com `correcao_sugerida` por item. A skill [`/agent-spec-debt-resolution`](../skills/shared/debt-resolution.md) recolhe o débito acumulado entre as tasks de uma feature e gera uma `v{N+1}-debits/` com tasks de cleanup, fechando o ciclo. Tasks com débito anotado **não disparam loop** — só `REJEITADO` / `rejected` / `partial` disparam.

---

## Path

Resolvido via `shared.run_report.path`:

```
/docs/specs/features/{feature}/{version}/_run/run-report.md
```

Um arquivo por feature. O orquestrador reescreve o snapshot por inteiro; não appende histórico.

---

## Estrutura

```markdown
# Relatório do Run — backend-figurinhas-copa/v1

> Relatório para revisão humana. Telemetria de pipeline (base_sha, retries, paralelismo, rule mining) vive em `_run/workflow-report.md`.

## 1. Resumo do Run

| Task | Nome | Modelo | Arquivos | QA | Tech Review |
|------|------|--------|----------|-----|-------------|
| T5 | Login JWT | sonnet | 2 criados, 5 mod | APROVADO | APROVADO |

## 2. Débitos Técnicos Não Resolvidos

### D1 · baixo · naming · T5 · Tech Review
- **Onde:** `src/auth/login.ts:42`
- **Problema:** nome pouco descritivo
- **Impacto:** leitura mais lenta
- **O que fazer:** renomear o símbolo

## 3. Tasks Bloqueadas

✅ Nenhuma task bloqueada.

## 4. Notas para Revisão Humana

Nada a destacar.
```

---

## Telemetria em `_run/workflow-report.md`

O resume pós-interrupção lê `[T{N}] base_sha=<sha>` (TaskCard: `[TC-<id>] base_sha=`) em `_run/workflow-report.md`, não no relatório humano. O mesmo arquivo recebe:

- `[T{N}] executor invocado: <agent>`
- `[T{N}] Gate 1: APROVADO` / `[T{N}] Gate 2: APROVADO`
- `[T{N}] executada sem gates`
- `### T{N} — retry classification`
- auto-escalações e fallback de lote paralelo

Sem essas linhas, a task não fecha e o `status.md` não vai a 100%.

---

## Quem grava

Os 3 orquestradores (`agent-spec-sdd-run-tasks`, `agent-spec-minispec-run-tasks`, `agent-spec-taskcard-run`) reescrevem `_run/run-report.md` quando uma task atinge estado terminal. A telemetria é append-only em `_run/workflow-report.md`.

---

## Quando consultar

* **Pós-execução**: revisar o resumo, os débitos e as tasks bloqueadas.
* **Tasks bloqueadas**: ver o que falhou na seção 3; o detalhe técnico fica em `_run/workflow-report.md`.
* **Antes de iniciar v{N+1}**: revisar débitos `BAIXO` anotados (e `MEDIO` legado de features rodadas sob a política antiga).

---

## Resolvendo débitos acumulados

A seção 2 de `_run/run-report.md` é a **fonte primária** consumida pela skill [`/agent-spec-debt-resolution`](../skills/shared/debt-resolution.md). Workflow recomendado:

```bash
# 1. Feature foi executada via /agent-spec-minispec-run-tasks ou /agent-spec-sdd-run-tasks.
#    _run/run-report.md tem débitos BAIXO (e MEDIO legado) na seção 2.

# 2. Antes de partir para v2 funcional, limpe os débitos:
/agent-spec-debt-resolution docs/specs/features/<feature>/v1/

#    A skill:
#    a) Lê _run/run-report.md e extrai débitos elegíveis.
#    b) Pergunta o especialista da stack (Go/Flutter/JS/etc.) via descoberta interativa.
#    c) Especialista classifica cada débito como recomendado_corrigir ou perfumaria.
#    d) Usuário escolhe interativamente quais incluir.
#    e) Gera v2-debits/ com tasks de cleanup (gates: [qa]).

# 3. Execute o cleanup:
/agent-spec-minispec-run-tasks docs/specs/features/<feature>/v2-debits/task_plan.md <especialista>
```

Após a execução, a skill marca na seção 2 do `_run/run-report.md` da v1 quais débitos foram resolvidos — fechando o ciclo do débito anotado pela política débito-controlado.

---

## Não confundir com

| Arquivo | Propósito |
| --- | --- |
| **`_run/run-report.md`** (esta) | Snapshot humano: resumo, débitos, bloqueios e notas |
| **`_run/workflow-report.md`** | Telemetria append-only: `base_sha`, resume, gates, retries |
| **`_run/tmp/T{N}.md`** ([memória lazy](../configuration/temp-memory.md)) | Memória de retry, descartável (só nasce em rejeição) |
| `base_sha` + sumário do executor | Persistidos em memória do orquestrador e passados inline no prompt dos gates (sem arquivo). Ver [Memória Proativa](../advanced/proactive-memory.md). |
| **`status.md`** ([índices humanos](status.md)) | Andamento da spec e do desenvolvimento; não substitui `_run/` |

A `_run/run-report.md` **é versionada** (entra no Git). Memórias temporárias **não**.

---

## Próximos passos

* [status.md](status.md) — índices humanos da spec e do ciclo de testes.
* [Auto-escalação](../advanced/auto-escalation.md) — heurística registrada na telemetria.
* [Fast-path Gates](../advanced/fast-path-gates.md) — `gates: none`.
* [State Files](state-files.md) — outro tipo de arquivo de observabilidade.
* [agent-spec-debt-resolution (skill)](../skills/shared/debt-resolution.md) — consome débitos `BAIXO` (e `MEDIO` legado) deste arquivo e gera `v{N+1}-debits/` para cleanup.
* [Memória Temporária Debug](temp-memory-debug.md) — `docs/specs/features/{feature}/{version}/_run/tmp/`.
