---
id: "sim-continuar-contract"
title: "Contrato — comandos sim e continuar"
sidebar_position: 49
---
# Contrato — comandos `sim` e `continuar`

Fragmento compartilhado: `skills/_shared/sim-continuar.md`.

## Especificação

- **`sim`** aprova a etapa corrente (pré-refinamento, intent, scope, PRD, tech spec, plano, TaskCard).
- Nas etapas de **spec**, após o `sim` peça **`continuar`** para a próxima etapa — não inicie a etapa seguinte no mesmo turno do `sim`.
- No **`sim` do plano** (miniSpec/SDD) ou da **última TaskCard**, inicie `*-run-tasks` / `taskcard-run` **no mesmo turno** e execute até o fim sem nova aprovação entre tasks.

## Relacionados

- [Gates e Loops — evidência](../../concepts/gates-loops.md) — fechamento com `assert-execution-close`
- [design-offer-contract](design-offer-contract.md)
- [Primeira feature](../../getting-started/first-feature.md)