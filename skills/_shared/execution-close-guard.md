# Fechamento de execução

Este contrato vale para `/agent-spec-minispec-run-tasks`, `/agent-spec-sdd-run-tasks` e `/agent-spec-taskcard-run`. Também vale para as skills de geração: o "sim" que aprova o plano **não** implementa código na skill de geração.

## O que fecha uma task

Uma task só pode ir para `Concluído` quando **todos** estes fatos existirem:

1. O executor da stack foi **invocado** nesta task (subagente do host: `Agent`, `Task`, `invoke_subagent` ou `subagent`). O orquestrador não implementa. Contrato de invocação: `skills/_shared/host-subagent-invoke.md`.
2. `_run/workflow-report.md` contém a linha canônica `[T{N}] executor invocado: <agent_name>` (TaskCard: `[TC-<id>] executor invocado: <agent_name>`). `<agent_name>` é o identificador do agente, não uma frase. Runs legados também valem se houver `[T{N}] executor: <agent_name>` ou `[run] executor resolvido:` junto de evidência daquela task.
3. Os gates declarados na task rodaram e aprovaram:
   - `gates: [qa]` → `[T{N}] Gate 1: APROVADO` (legado: último `[T{N}] QA:` / `[T{N}] re-QA:` aprovado)
   - `gates: [qa, tech_review]` (ou gates omitido) → Gate 1 e `[T{N}] Gate 2: APROVADO` (legado: último Tech Review / re-Tech Review aprovado)
   - `gates: none` → `[T{N}] executada sem gates` **depois** do executor (TaskCard: `[TC-<id>] executada sem gates`)
4. Os JSONs dos gates aplicáveis, quando a skill os persiste, batem com o veredito.

Suíte verde, arquivo já presente no working tree, checklist marcado à mão e `status.md` em 100% **não** substituem esses fatos.

## Task marcada Concluído sem evidência

`Status: Concluído` no disco **não** encerra a task se `assert-execution-close.mjs --task` falhar.

No início de `*-run-tasks` / `taskcard-run`:

```text
node tools/status/assert-execution-close.mjs --root . --feature <feature> --version <version> --list-invalid
```

No host: `.agent-spec/tools/status/assert-execution-close.mjs`.

Para cada ID listado:

1. Reverta o Status para `A Fazer` na task e no `task_plan.md`.
2. Execute o executor e os gates dessa task.
3. Não ofereça o teste real enquanto `--list-invalid` ou `--require-complete` falhar.

Pular T1…TN porque já estão `Concluído` só vale quando a evidência daquela task passou no assert.

## Código já existente

Arquivo da task já existir no repositório **não** autoriza pular o executor nem os gates.

- O executor ainda é invocado. Ele confere o código contra a task e altera o que faltar.
- Resume pós-interrupção só vale com os sinais da skill (`Em Progresso`, memória lazy recente, diff de task **não** concluída). Código pré-existente sem a linha `executor invocado` exige nova invocação.

Notas do plano do tipo "já existe no repo, só validar" descrevem o ponto de partida do executor. Não são atalho do orquestrador.

## status.md em 100%

Grave `shared.status.path` só pelo helper:

```text
node tools/status/write-status.mjs ...
```

No host instalado: `.agent-spec/tools/status/write-status.mjs`.

Não reescreva `status.md` à mão. Quando o Índice de Desenvolvimento chega a 100%, o helper chama `assert-execution-close.mjs`. Se a evidência faltar, a escrita falha e o ciclo **não** está em 100%.

A oferta do teste real (`qa-cycle-offer.md`) só ocorre depois desse fechamento comprovado.

## Skills de geração

Depois do "sim" que aprova `task_plan.md` / TaskCard:

- Atualize o estado do pipeline.
- **Não** implemente código na skill de geração.
- **Não** marque tasks como `Concluído`.
- **Não** grave desenvolvimento em 100%.
- **Não** peça `continuar` nem nova aprovação. No mesmo turno, inicie `*-run-tasks` / `taskcard-run` e execute o fluxo completo (`skills/_shared/sim-continuar.md`). No TaskCard, se ainda houver card a gerar na sequência, espere o `sim` da última card.
- A execução começa somente em `*-run-tasks` / `taskcard-run`.
