# Changelog

Todas as mudanças relevantes deste repositório são registradas aqui.

## Unreleased

## v0.2.6 — 2026-01-01

- Skills `*-run-tasks` e `taskcard-run`: `disable-model-invocation: false` e descrição exigindo invocação automática no mesmo turno do `sim` que aprova o plano ou a TaskCard — o host pode disparar o orquestrador sem comando explícito do usuário.
- `sim-continuar.md`: regra de ouro pós-plano — após plano/TaskCard aprovado, `sim` e `continuar` entram direto no loop de execução até `T1`…`TN` ou bloqueio legítimo.
- `host-subagent-invoke.md`: protocolo de fallback quando executor ou Gate falha por cota, rate limit ou modelo indisponível (não conta `attempt_count`; log em `_run/workflow-report.md`; reinvocação no mesmo turno).
- Guardrails nos runs (SDD, miniSpec, TaskCard): proíbe encerrar o turno após correção parcial de `REJEITADO`, editar o working tree com Gate ativo e queimar tentativas em erro de infraestrutura.
- SDD e TaskCard: caminho relativo portável para `executor-discipline.md` (sem depender de symlink — relevante no Windows).
- Agents `qa-validator` e `staff-architecture-review`: removido `model: sonnet` fixo no frontmatter — herdam o tier do host.
- `doc/frameworks/sdd.md`: separa aprovação humana entre etapas de especificação e execução autônoma pós-`sim` do `task_plan`.
- Eval `execucao-autonoma-t1-t3-sem-continuar` em `agent-spec-sdd-run-tasks`.
- `tools/docs/`: scripts utilitários para alinhar `doc/` à política canônica das skills (débito Gate 2 e paths).

## v0.2.5 — 2026-12-30

- Documentação em `doc/` alinhada ao runtime v0.2.4: `agent-spec-completo`, partes, overviews e contratos `_shared` (`sim-continuar-contract`, `design-offer-contract`).
- Apêndice D lista as 40 skills, o ciclo spec e as skills de manutenção na árvore.
- Referências explícitas a `status-write`, `environments-inherit` e `qa-cycle-offer` em observabilidade/QA/environments.

## v0.2.4 — 2026-12-30

- Depois do `sim` que aprova o plano ou a TaskCard, miniSpec, SDD e TaskCard iniciam a execução no mesmo turno e percorrem T1…TN (ou as cards pendentes da versão) sem pedir `continuar` nem nova aprovação. O run só para nos bloqueios previstos (resume, executor ambíguo, 3 tentativas, git ausente).
- Depois do PRD ou da Intent aprovados, e antes da Tech Spec ou do Scope, o fluxo sugere como opcional `/agent-spec-generate-design` quando identifica feature web ou mobile com interface. Contrato em `skills/_shared/design-offer.md`. A oferta gera o `design.md` (`design.feature.path`) e não bloqueia a etapa técnica se o usuário recusar.

## v0.2.3 — 2026-12-28

- Nova skill `agent-spec-environments`: cofre local de dados sensíveis, ids estáveis, listagem mascarada e sincronização MCP.
- O wizard pergunta se o gerenciamento de dados sensíveis com `environments` fica ativo ou desativado. Padrão da instalação nova: desativado. `--environments ativo|desativado`.
- Com o recurso ativo, o ciclo de QA herda a conta do ambiente pelo id. Com desativado, o pré-flight atual permanece.
- Path do cofre: rule `shared.environments.path` (padrão `docs/environments/`). Os JSON do cofre ficam fora do git.
- Catálogo passa a 40 skills.
- Documentação do Gate 2 alinhada: médios bloqueiam; só baixos viram débito anotado. O path do PRD volta a `docs/prds/`. O reindex de ADR resolve a rule no clone e nos hosts.

## v0.2.2 — 2026-12-26

- O ciclo avança com `sim` e `continuar`: `sim` aprova a etapa sem implementar; `continuar` inicia a próxima etapa e, depois do plano aprovado, executa T1…TN. Com um único executor da stack, o run não pergunta o agente.
- No Cursor, o wizard grava os agents em `.cursor/agents/` para o `Task` conseguir invocar executor e gates. Sem isso, o run marcava T1…TN sem implementar pelo subagente.
- As skills de run invocam a ferramenta de subagente do host. No Cursor isso é `Task`; se o tipo ainda não estiver na sessão, o fallback é `generalPurpose` com o markdown do agente no prompt.
- `assert-execution-close.mjs` só aceita `[T{N}] executor invocado: <agent_name>` com o identificador do agente. Frase descritiva não fecha a task.
- Run de tasks reabre `Concluído` sem evidência (`--list-invalid`) e só então oferece o teste real. A oferta usa as frases canônicas e não aparece depois de um fechamento falso.

## v0.2.1 — 2026-12-26

- O run não marca task `Concluído` nem grava desenvolvimento em 100% só porque o código já existe ou a suíte passou. O executor precisa ter sido invocado e os gates aplicáveis precisam estar em `_run/workflow-report.md`.
- `write-status.mjs` recusa desenvolvimento em 100% sem essa evidência (`assert-execution-close.mjs`).
- O "sim" que aprova o plano de tasks não implementa código.
- `write-status.mjs` grava status parcial de feature legada; só o 100% continua bloqueado sem evidência.
- `migrate-specs` recria `status.md` a partir do YAML, do PRD em `docs/prds/` e do Status real de cada task.
- O wizard empacota a tag com `git archive -o`, sem cair na árvore suja quando o tar passa de 1 MiB.
- `assert-execution-close.mjs` reconhece evidência canônica e o formato legado (`QA: APROVADO`, `Tech Review: APROVADO`, `re-QA` / `re-Tech Review`).
- `/agent-spec-qa-cycle` exige `assert-execution-close.mjs --require-complete` antes de uma nova execução.
- `write-status.mjs --init` preserva um `status.md` já existente; andamento 100% exige o Índice de Desenvolvimento fechado.
- `assert-execution-close.mjs --task` fecha uma TaskCard sem reabrir a card por falha de outra da mesma versão.
- `migrate-specs` não grava `status.md` em 100% só porque as tasks estão `Concluído` no disco.
- O fast-path `gates: none` só fecha a task depois de `[T{N}] executor invocado` e `[T{N}] executada sem gates`. SDD e miniSpec conferem `assert-execution-close.mjs --task` ao concluir cada task.
- Skills que atualizam `status.md` (pré-refinamento, design, challenge-spec, tech alignment, debt-resolution) gravam pelo helper `write-status.mjs`.
- O resume lê `[T{N}] base_sha=` em `_run/workflow-report.md`. O `_run/run-report.md` permanece o snapshot humano.

## v0.2.0 — 2026-12-26

- `status.md` da spec nasce na inicialização do ciclo, com o Índice de acompanhamento listando todas as etapas.
- Novo Índice de Desenvolvimento no mesmo arquivo, com o percentual de cada parte (`T1`…`TN` ou a divisão daquele caminho).
- O `status.md` do ciclo de testes em `docs/plan-tests/` segue o mesmo desenho: etapas da rodada e percentual de cada item.
- O ciclo especializado de QA só é sugerido dentro de TaskCard, miniSpec ou SDD, depois que a implementação chega a 100%. Nesse momento o run informa a conclusão e pergunta se deseja um teste real na plataforma escolhida.

## v0.1.0 — 2026-12-26

Primeiro marco público do AgentSpec.

- Licença MIT, `.gitignore` e remoção de `__MACOSX/` e `.DS_Store`.
- Documentação alinhada ao runtime: débito (críticos/altos/médios bloqueiam; só baixos anotam), paralelismo com guards e catálogo de 39 skills.
- `status.md` humano em `docs/specs/features/{feature}/{version}/status.md`.
- `status.md` do ciclo de testes em `docs/plan-tests/features/{feature}/{version}/status.md`, separado do índice da spec.
- Wizard de instalação multi-host com especialização de QA, documentação de arquitetura e atualização por tags.
- Ciclo de QA, correção e reteste até 100% (`/agent-spec-qa-cycle`).
- Documentação técnica de arquitetura opcional em `docs/doc-architecture-technical/`, gerada com a Archify.
- Documentação em `doc/` e site em https://agent-spec-doc.web.app

### Checklist documental antes de tag posterior à v0.1.0

1. Rodar o equivalente a `/agent-spec-docs-sync` contra `doc/` e as skills reais.
2. Buscar frases da política antiga (`médios/baixos`, `30 skills`, `execução ainda é sequencial`, `docs/site/docs`).
3. Conferir se o catálogo lista todas as pastas de `skills/`.
4. Falhar a tag se o drift P0 reaparecer.
