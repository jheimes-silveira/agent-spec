---
id: "design-offer-contract"
title: "Contrato — oferta opcional de design"
sidebar_position: 50
---
# Contrato — oferta opcional de design

Fragmento compartilhado: `skills/_shared/design-offer.md` (não é uma skill invocável).

## Quando

Depois de `prd.md` (SDD) ou `intent.md` (miniSpec) aprovados e **antes** de `tech_spec.md` ou `scope.md`, quando a feature tem **interface web ou mobile**.

## Comportamento

- O fluxo **sugere** `/agent-spec-generate-design`; o usuário pode recusar (`steps.design.status: skipped`).
- Ausência de `design.md` **não bloqueia** a etapa técnica.
- TaskCard **não** entra nesta oferta.
- Tech alignment pedido no turno do PRD **adianta** a oferta para depois do alignment aprovado.

## Relacionados

- [generate-design](generate-design.md)
- [sim-continuar-contract](sim-continuar-contract.md) — `continuar` com oferta pendente
- [agent-spec-completo — design opcional](../../agent-spec-completo.md)