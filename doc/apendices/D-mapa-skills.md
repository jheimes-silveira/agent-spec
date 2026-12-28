---
title: "Apêndice D — Quem chama quem (mapa de skills)"
description: "Referência rápida de todas as skills, agrupadas por etapa do pipeline."
---
# Apêndice D — Quem chama quem (mapa de skills)

```
Discovery
└─ /agent-spec-pre-refinement → Strategy Selector recomenda o framework

Geração (SDD)                         Geração (miniSpec)
├─ /agent-spec-sdd-generate-prd                  ├─ /agent-spec-minispec-generate-intent
├─ /agent-spec-generate-tech-alignment (opc.)    ├─ /agent-spec-generate-tech-alignment (opc.)
├─ /agent-spec-sdd-generate-tech-spec            ├─ /agent-spec-minispec-generate-scope
│ └─ invoca agent-spec-qa-test-generator         ├─ /agent-spec-challenge-spec (opcional)
├─ /agent-spec-challenge-spec (opcional)         └─ /agent-spec-minispec-generate-tasks
└─ /agent-spec-sdd-generate-task-plan                └─ invoca agent-spec-qa-test-generator
    └─ invoca agent-spec-qa-test-generator

                                       Geração (TaskCard)
                                       └─ /agent-spec-taskcard-generate

Execução (todos seguem: Executor → Gate 1 → Gate 2 → git add)
├─ /agent-spec-sdd-run-tasks
├─ /agent-spec-minispec-run-tasks
└─ /agent-spec-taskcard-run
    └─ cada avanço reescreve status.md

Ciclo de testes (só depois de TaskCard, miniSpec ou SDD em 100%)
└─ oferta do teste real → /agent-spec-qa-cycle
    ├─ QA runner especializado
    ├─ fix runner(s) → reteste até 100%
    └─ cada rodada reescreve docs/plan-tests/.../status.md

ADRs                                   Manutenção
├─ /agent-spec-adr-bootstrap (retroativo)         ├─ /agent-spec-debt-resolution
├─ /agent-spec-adr-create                         │    (recolhe débitos baixos
├─ /agent-spec-adr-supersede                      │     e médios legados)
├─ /agent-spec-adr-deprecate                      ├─ /agent-spec-guide
├─ /agent-spec-adr-list · /agent-spec-adr-show    ├─ /agent-spec-migrate-specs
│  /agent-spec-adr-review                         ├─ /agent-spec-generate-claude-md
└─ /agent-spec-adr-reindex (regenera INDEX.md)    ├─ /agent-spec-readme-generator
                                                  ├─ /agent-spec-docs-sync
                                                  ├─ /agent-spec-install
                                                  ├─ /agent-spec-architecture-docs
                                                  └─ /agent-spec-environments
```

## 📚 Aprofundamento na Referência

* **[Skills — visão geral](../skills/overview.md)** — descrição completa de cada skill.
* **[Pipeline — visão geral](../pipeline/overview.md)** — como os orquestradores `*-run-tasks` operam.
* **[Agents — visão geral](../agents/overview.md)** — `agent-spec-qa-validator`, `agent-spec-staff-architecture-review`, `agent-spec-qa-test-generator`.
* **[status.md](../observability/status.md)** — índices humanos da spec e do ciclo de testes.
