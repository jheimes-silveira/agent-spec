---
id: "qa-runner"
title: "QA runner especializado"
---
# QA runner especializado

Template na lib: `agents/templates/agent-spec-qa-runner.md`. O wizard materializa o agente concreto depois da especialização.

## Papel

* Entra só depois que TaskCard, miniSpec ou SDD completa 100% da implementação e o usuário aceita o teste real.
* Executa o plano de testes da frente e da tecnologia escolhidas.
* Não edita código de produção.
* Documenta evidência e defeito em `docs/plan-tests/`.
* No modo corrigir, aciona o fix runner da área e retesta.
* Atualiza `docs/plan-tests/features/{feature}/{version}/status.md`.
* Não faz commit nem push.
* Não encerra o ciclo com item pendente, salvo trava de 3 falhas no mesmo obstáculo.

O Gate 1 das tasks continua sendo o `agent-spec-qa-validator`.
