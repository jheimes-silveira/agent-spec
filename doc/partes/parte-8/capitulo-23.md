---
title: "Capítulo 23 — A trilha de auditoria: _run/run-report.md"
description: "O arquivo versionado que registra escalações, bloqueios, débito e decisões de retry — a caixa-preta de cada run."
---
# Capítulo 23 — A trilha de auditoria: _run/run-report.md

`docs/specs/features/{feature}/{version}/_run/run-report.md` é o **arquivo versionado** (entra no Git) que os três orquestradores appendam incrementalmente durante a execução. É a caixa-preta do run.

```mermaid
flowchart LR
  ORQ["Orquestrador (*-run-tasks)  
anota durante o run"] --> QO["_run/run-report.md  
(versionado no Git)"]
  G1{"Gate 1 — QA Validator"} -.->|veredito + débito| ORQ
  G2{"Gate 2 — Tech Review"} -.->|veredito + escalações| ORQ
  QO --> PM["/post-mortem  
diagnóstico do run"]
  QO --> DR["/agent-spec-debt-resolution  
recolhe o débito anotado"]
  classDef phase fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px,color:#111
  classDef gate fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#111
  classDef done fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#111
  classDef debt fill:#fce7f3,stroke:#be185d,stroke-width:2px,color:#111
  class ORQ phase
  class G1,G2 gate
  class QO debt
  class PM,DR done
```

## Os eventos gravados

| Evento | Quando | Severidade |
| --- | --- | --- |
| Auto-escalação do executor | Task `sonnet` que escala para `opus` em retry | Info |
| Auto-escalação do Gate 2 | Tech Review escalado por security_flags ou retry | Info |
| Critical path detectado | Task tocou path em `critical_paths` | Info |
| `gates: none` | Task pulou todos os gates por declaração explícita | Aviso |
| Task BLOQUEADA | 3 tentativas sem aprovação dos dois gates | Erro |
| Débito anotado | Task aprovada como `APROVADO_COM_OBSERVACOES` | Info |
| Retry classification | Decisão `requires_qa_revalidation` em loop | Info |

## Por que a auditoria é obrigatória

O log de **retry classification** é o melhor exemplo: sem ele, é impossível distinguir um bug do algoritmo de uma decisão correta de pular/re-rodar o QA. O post-mortem `cadastro-pratos-franquia` levantou suspeita de que uma task `naming/style` foi re-QA indevidamente — só foi possível investigar porque a decisão e a justificativa estavam logadas.

::: info 📝 Nota
`_run/run-report.md` é também a **fonte primária** de [`/agent-spec-debt-resolution`](../../skills/shared/debt-resolution.md) (visto na [Parte V](../parte-5/capitulo-17.md)): o débito anotado aqui é o que a skill de cleanup recolhe depois. Observabilidade e a política débito-controlado são dois usos do mesmo arquivo.
:::

## 📚 Aprofundamento na Referência

* **[_run/run-report.md](../../observability/qa-observations.md)** — snapshot humano do run; a telemetria fica em `_run/workflow-report.md`.
* **[State files](../../observability/state-files.md)** — o estado estruturado que complementa a trilha.
* **[/agent-spec-debt-resolution](../../skills/shared/debt-resolution.md)** — consome o débito anotado.
