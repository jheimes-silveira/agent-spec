---
id: "qa-cycle"
title: "Ciclo de QA, correção e reteste"
sidebar_position: 5
---
# Ciclo de QA, correção e reteste

O ciclo especializado só pode ser sugerido dentro de TaskCard, miniSpec ou SDD. A oferta aparece quando todo o ciclo de desenvolvimento chegou a 100%: o run informa `Você completou 100% do ciclo de desenvolvimento.` e pergunta `Gostaria de um teste real na plataforma escolhida?`. Frases canônicas e guarda: `skills/_shared/qa-cycle-offer.md`.

Se a implementação ainda não estiver em 100%, o framework não sugere o teste real. `/agent-spec-qa-cycle` recusa uma nova execução nesse estado e também recusa se `assert-execution-close.mjs --require-complete` falhar. Retomada de ciclo `em-execucao` continua sozinha.

Aceito o teste, `/agent-spec-qa-cycle` conduz o plano de testes da feature/versão até 100%.

## Antes do QA começar

1. Quais ambientes testar agora? (só se houver mais de uma frente especializada)
2. Quando um teste falhar: só registrar o bug na doc, ou já acionar o agente dev?

Retomada automática não pergunta de novo: relê `docs/plan-tests/features/{feature}/{version}/status.md` e o plano. Nova execução, depois de um ciclo concluído, pergunta de novo. Item de frente não escolhida fica fora do denominador daquela rodada.

Com `environments` ativo, o ciclo herda a conta do ambiente pelo id local e cita só o id no `status.md`. Com desativado, o pré-flight continua no arquivo gitignored ou na pergunta da hora.

No modo só registrar, falha grava `BUG-*.md` e o QA segue, sem chamar o fixer. No modo corrigir, o QA aciona o fixer da área, espera `corrigido-aguardando-reteste` e retesta. A única pergunta no meio do ciclo é a trava de 3 falhas no mesmo obstáculo.

## Papéis

| Papel | Faz | Não faz |
|---|---|---|
| QA runner | executa testes, grava bug e evidência, retesta | editar produção, commit |
| Fix runner | corrige a sua área e devolve `corrigido-aguardando-reteste` | marcar `ok`, editar o plano |

Artefatos:

```text
docs/plan-tests/features/{feature}/{version}/test-plan.md
docs/plan-tests/features/{feature}/{version}/status.md
docs/plan-tests/features/{feature}/{version}/bugs/BUG-*.md
docs/plan-tests/features/{feature}/{version}/evidence/
```

O andamento da spec continua em `docs/specs/features/{feature}/{version}/status.md`. O ciclo de testes usa o `status.md` de `docs/plan-tests/`, com todas as etapas da rodada e o percentual de cada parte.

O Gate 1 das tasks continua sendo o `agent-spec-qa-validator`. Este ciclo fecha o plano de testes.
