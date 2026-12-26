# Comandos `sim` e `continuar`

No ciclo de desenvolvimento, o usuário pode avançar só com `sim` e `continuar`.

## `sim`

- Aprova a etapa corrente: pré-refinamento, intent, scope, plano de tasks ou TaskCard.
- A skill de geração atualiza o estado do pipeline e encerra o turno.
- `sim` **não** implementa código, **não** marca tasks `Concluído` e **não** grava desenvolvimento em 100%.
- Depois do `sim`, peça `continuar` para a próxima etapa. Não inicie a próxima etapa no mesmo turno do `sim`.

## `continuar`

Quando o usuário envia `continuar` (também `preseguir` ou `prossiga`) e existe uma feature com etapa aprovada e a próxima pendente:

1. Leia `status.md` e o estado do pipeline (`_run/minispec_state.yaml`, `_run/sdd_state.yaml` ou a TaskCard).
2. Inicie a próxima etapa pendente **sem pedir o comando slash**:
   - pré-refinamento aprovado → generate-intent, generate-prd ou taskcard-generate, conforme a recomendação da seção 15
   - intent aprovada → generate-scope (miniSpec)
   - PRD aprovado → generate-tech-spec (SDD)
   - scope ou tech spec aprovado → generate-tasks ou generate-task-plan
   - plano ou TaskCard aprovado e execução pendente → `*-run-tasks` ou `taskcard-run`
3. Em `*-run-tasks` / `taskcard-run`, invoque o executor e os gates de T1…TN. Não marque `Concluído` sem a evidência de `execution-close-guard.md`.
4. Não ofereça o teste real até 100% comprovado.

`continuar` depois do plano aprovado **é** o gatilho da implementação. Encerrar após o `sim` do plano sem executar T1…TN deixa a feature sem o código pedido.

## Resolução do executor no `continuar`

Liste os executores nos diretórios do host (`.cursor/agents/`, `.claude/agents/`, `.agents/agents/`, `.opencode/agents/`), sem os gates `agent-spec-*`.

- Um único executor da stack → use esse `agent_name` e siga, sem perguntar.
- Nenhum executor → use `__default__` e siga.
- Mais de um → pergunte qual usar.

O `sim` do plano continua sem implementar. A implementação começa no `continuar` seguinte, dentro de `*-run-tasks` / `taskcard-run`.
