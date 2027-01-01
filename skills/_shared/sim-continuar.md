# Comandos `sim` e `continuar`

No ciclo de desenvolvimento, o usuário avança a especificação com `sim` e `continuar`. A execução das tasks não pede nova aprovação.

> **Regra de ouro pós-plano:** se `task_plan.md` / TaskCard já foi aprovado e ainda existe task não concluída (ou evidência pendente em `_run/workflow-report.md`), **tanto o `sim` do plano quanto qualquer `continuar`** entram diretamente no loop `*-run-tasks` / `taskcard-run` e só devolvem a palavra ao fim de `T1`…`TN` (ou em um dos bloqueios legítimos).

## `sim`

- Aprova a etapa corrente: pré-refinamento, intent, scope, plano de tasks ou TaskCard.
- A skill de geração atualiza o estado do pipeline.
- `sim` **não** implementa código, **não** marca tasks `Concluído` e **não** grava desenvolvimento em 100%.
- Nas etapas de **especificação** (pré-refinamento, intent, scope, PRD, tech spec, geração do plano), depois do `sim` peça `continuar` para a próxima etapa. Não inicie a próxima etapa de spec no mesmo turno do `sim`.
- No **plano de tasks** (miniSpec/SDD) e na **TaskCard**, o `sim` já autoriza a execução. Não peça `continuar` e não peça nova aprovação. No mesmo turno, inicie `*-run-tasks` / `taskcard-run` e execute o fluxo completo (`skills/_shared/execution-close-guard.md`).

## `continuar`

Quando o usuário envia `continuar` (também `preseguir` ou `prossiga`) e existe uma feature com etapa aprovada e a próxima pendente:

1. Leia `status.md` e o estado do pipeline (`_run/minispec_state.yaml`, `_run/sdd_state.yaml` ou a TaskCard).
2. Inicie a próxima etapa pendente **sem pedir o comando slash**:
   - pré-refinamento aprovado → generate-intent, generate-prd ou taskcard-generate, conforme a recomendação da seção 15
   - intent aprovada → se a oferta de design ainda estiver pendente (`skills/_shared/design-offer.md`), ofereça o design; senão generate-scope (miniSpec)
   - PRD aprovado → se o usuário pediu tech alignment, oriente essa skill; senão, se a oferta de design ainda estiver pendente, ofereça o design; senão generate-tech-spec (SDD)
   - tech-alignment aprovado → se a oferta de design ainda estiver pendente, ofereça o design; senão generate-tech-spec (SDD) ou generate-scope (miniSpec)
   - design aprovado → generate-tech-spec (SDD) ou generate-scope (miniSpec)
   - scope ou tech spec aprovado → generate-tasks ou generate-task-plan
   - plano ou TaskCard aprovado e execução pendente → `*-run-tasks` ou `taskcard-run`
3. Em `*-run-tasks` / `taskcard-run`, invoque o executor e os gates de T1…TN (ou de todas as TaskCards pendentes da versão). Não marque `Concluído` sem a evidência de `execution-close-guard.md`. Não peça aprovação entre tasks.
4. Não ofereça o teste real até 100% comprovado.

`continuar` depois do plano aprovado ainda retoma um run pendente. Encerrar após o `sim` do plano sem executar T1…TN deixa a feature sem o código pedido.

## Execução sem aprovação

Depois do `sim` do plano ou da TaskCard, e em qualquer invocação de `*-run-tasks` / `taskcard-run`:

- Execute **todo** o fluxo até o fim: executor, Gate 1, Gate 2, retries e a próxima task.
- **Não** pergunte "posso continuar?", "aprova a próxima task?" nem equivalente.
- **Não** encerre o turno depois de uma task isolada enquanto houver task pronta.
- Pare só nos bloqueios previstos: resume pós-interrupção, escolha de executor quando há mais de um, conflito de ADR ou requisito ambíguo do executor, 3 tentativas falhas, repositório git ausente.

## Resolução do executor no run

Liste os executores nos diretórios do host (`.cursor/agents/`, `.claude/agents/`, `.agents/agents/`, `.opencode/agents/`), sem os gates `agent-spec-*`.

- Um único executor da stack → use esse `agent_name` e siga, sem perguntar.
- Nenhum executor → use `__default__` e siga.
- Mais de um → pergunte qual usar.

O `sim` do plano continua sem implementar na skill de geração. A implementação começa no mesmo turno, dentro de `*-run-tasks` / `taskcard-run`.
