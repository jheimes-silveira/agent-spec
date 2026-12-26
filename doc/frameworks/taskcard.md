---
id: "taskcard"
title: "TaskCard"
sidebar_position: 3
---
# TaskCard

`TaskCard`

Caminho leve para tasks pontuais. **Uma TaskCard = uma entrega atômica** com escopo fechado, guardrails e critérios de aceite objetivos. Gera 1 arquivo `.md` e roda gates QA + Tech Review.

![Fluxograma animado do TaskCard: frente web, mobile ou backend sempre perguntada, análise do projeto com inventário de ADRs, perguntas uma a uma com gate anti-agregação, heurística de model, risk e gates, 11 seções salvas sem aprovação prévia e Seção 10 de testes delegada ao QA Test Generator; execução de 1 card por vez com aceite conferido antes dos gates, Gate 1 QA executando a suíte e Gate 2 Staff Review só se o Gate 1 aprovar, reprovação em loop até 3 tentativas, só baixo virando débito anotado e conclusão com git add sem commit; CRUD Fast-Path com 2 perguntas, template enxuto e gates só QA](../img/fluxograma-taskcard.gif)

> 🗺️ **[Fluxograma completo do TaskCard](fluxogramas/taskcard.md)** — ecossistema visual com o fluxo principal e todos os alternativos (reprovações nos gates, loops de correção, débito).

> 🧭 **Ficou alguma dúvida sobre este caminho ou sobre o AgentSpec?**
> Pergunte diretamente para a skill de guia do framework: é só chamar **`/agent-spec-guide`** no seu agente e perguntar, por exemplo: "quando devo usar TaskCard em vez de miniSpec?" ou "o que acontece se um quality gate reprovar minha task?". Ela orienta sem alterar nenhum arquivo.


---

## Por que TaskCard existe

Para casos onde TaskCard é overkill:

* Conversa direta basta para spike/aprendizado.

Para casos onde TaskCard fica curta:

* 1-3 User Stories distintas → use [miniSpec](minispec.md).
* 4+ US, multi-persona, ADR nova → use [SDD](sdd.md).

A TaskCard cobre o **meio**: implementação pontual em 1-3 arquivos, padrões já existentes, guardrails claros.

---

## Quando usar

### Standard mode (default)

* Escopo fechado em **1-2 arquivos**.
* **Nenhuma decisão arquitetural nova**.
* Está reusando padrão existente no codebase.
* Solo, sem validação de produto/design.

**Exemplos**:

* "Adicionar validação de CPF no endpoint X".
* "Refatorar função Y para usar padrão existente Z".
* "Atualizar lib W para versão mais recente".
* "Bug fix na função de paginação".

### CRUD Fast-Path mode ⚡

* CRUD completo de **uma entidade nova** repetindo pattern existente no projeto.
* Passa em todos 6 critérios do [gate S9](../discovery/strategy-selector.md) (CRUD-pattern-repeat).
* Tempo alvo: **30-45min wall-clock** para CRUD de 4-6 campos × 4-6 endpoints.

**Exemplos**:

* "CRUD de pratos de franquia (nome, nome no buffet, PDF da ficha técnica, status ativo)".
* "CRUD de categorias de produto seguindo o pattern de `internal/api/handlers/marcas/`".

## Quando **não** usar

* Múltiplas US distintas → use [miniSpec](minispec.md).
* Decisão arquitetural nova ou greenfield → use [SDD](sdd.md).
* Spike/aprendizado → use [Conversa direta](conversa-direta.md).

---

## Skills do framework

```
[discovery opcional] → agent-spec-taskcard-generate → agent-spec-taskcard-run
                       (gera task-NN-slug.md)        (executa com gates)
```

| Skill | Etapa | Documentação |
| --- | --- | --- |
| [agent-spec-taskcard-generate](../skills/taskcard/taskcard-generate.md) | Gera TaskCard com 11 seções, delega §10 (Testes) ao [agent-spec-qa-test-generator](../agents/qa-test-generator.md) | Generator |
| [agent-spec-taskcard-run](../skills/taskcard/taskcard-run.md) | Executa a TaskCard com gates QA + Tech Review | Orchestrator |

---

## Artefatos gerados

```
docs/specs/features/<feature>/<version>/
└── tasks/
    └── task-{nn}-{slug}.md          # ex.: task-01-validar-cpf.md
```

Path resolvido via `taskcard.tasks.dir` + `taskcard.tasks.pattern` na rule `agent-spec-taskcard-workflow-rules.md`. Veja [Path Templates](../configuration/path-templates.md).

| Artefato | Quem gera | O que contém | Quem consome |
| --- | --- | --- | --- |
| `tasks/task-{nn}-{slug}.md` | `/agent-spec-taskcard-generate` (seção 10 delegada ao `agent-spec-qa-test-generator`) | As 11 seções da task: objetivo, aceite técnico, escopo, guardrails, arquivos, dependências e testes | `/agent-spec-taskcard-run`, o executor e os dois gates |
| `task_plan.md` (quando decompõe em várias TaskCards) | `/agent-spec-taskcard-generate` | Índice das TaskCards geradas para a mesma entrega | Você e o orquestrador de execução |
| `_run/run-report.md` | `/agent-spec-taskcard-run` | Relatório humano da execução, com os débitos baixos anotados na seção 2 | Você e a `/agent-spec-debt-resolution` |

---

## Estrutura da TaskCard (11 seções)

1. **Identificação** (frontmatter: model, risk, gates)
2. **Objetivo**
3. **Descrição**
4. **Aceite Técnico** (critérios objetivos)
5. **Escopo** (DENTRO / FORA)
6. **Guardrails** (DEVE / NÃO DEVE)
7. **Restrições**
8. **Arquivos Envolvidos**
   * 8.1 Existentes (leitura)
   * 8.2 A criar
   * 8.3 A modificar
9. **Dependências**
10. **Testes** (subseções 10.1 a 10.6 — delegada ao agent-spec-qa-test-generator)
11. **Checklist final**

---

## Pipeline (fluxo completo)

```
1. /agent-spec-pre-refinement (opcional)              → pre-refinement.md (recomenda TaskCard)
2. /agent-spec-taskcard-generate             → tasks/task-{nn}-{slug}.md
3. /agent-spec-taskcard-run <task> [agent]   → executa com gates
                                              (executor → Gate 1 → Gate 2 → git add)
```

![Parte 1 de 2 do pipeline TaskCard, geração: entrada direta ou via discovery com source registrado, frente sempre perguntada, análise do projeto com inventário de ADRs, perguntas uma a uma, gate anti-agregação que pergunta se quebra, heurística de model, risk e gates, 11 seções com versionamento salvas sem aprovação, Seção 10 delegada ao QA Test Generator, decomposição em N cards com task_plan obrigatório a partir de 2 e coerência de símbolos; artefatos tasks/task-01-slug.md, task_plan.md e _run/test-cases.json, terminando no nó Pronto para executar](../img/fluxograma-taskcard-detalhe-1-geracao.gif)

A parte 2 continua do nó **Pronto para executar**, com a execução e os gates:

![Parte 2 de 2 do pipeline TaskCard, execução: continuação do nó Pronto para executar, executor resolvido por argumento ou descoberta, dependências checadas com decisão sua, aceite da seção 9 conferido antes dos gates contando como tentativa, gates sequenciais com vereditos do QA e do Staff Review, loop de correção com 3 tentativas no total e escalação de modelo, débito baixo anotado no run-report com cleanup manual v{N+1}-debits, bloqueio após 3 tentativas escalando para você e conclusão com git add sem commit](../img/fluxograma-taskcard-detalhe-2-execucao.gif)

Detalhes operacionais em [Pipeline — agent-spec-taskcard-run](../pipeline/taskcard-run.md).

---

## Modos de geração — Standard vs CRUD Fast-Path

### Standard mode

```bash
/agent-spec-taskcard-generate "<descrição>"
```

Comportamento normal:

* Template completo (seções 1-11).
* Perguntas interativas (4-5 via `AskUserQuestion`).
* Pode decompor em N TaskCards + `task_plan.md` se a entrega exigir.
* `gates: [qa, tech_review]` por default (ou inferido pelas [Gates inference rules](../advanced/fast-path-gates.md)).

### CRUD Fast-Path mode ⚡

```bash
/agent-spec-taskcard-generate --mode=crud-fastpath "<descrição>"
```

Ativado por flag explícita OU automaticamente quando o `pre-refinement.md` tem `S9 = sim` em §15.

Comportamento enxuto:

* **Template reduzido**: preenche §1, §3, §5, §8, §9, §10, §11; marcadores mínimos em §4/§6/§7.
* **2 perguntas apenas** (entidade + endpoints) em vez de 4-5.
* **1 única TaskCard** cobrindo a feature CRUD inteira — NÃO decompõe em N.
* **`gates: [qa]`** por default (pula Tech Review). Justificativa: pattern repetido sem decisão arquitetural.
* **1 chamada batched do `agent-spec-qa-test-generator`** para a feature inteira (não 1 por endpoint).
* **Frontmatter inclui `source: crud-fastpath`** para auditoria.

## Frontmatter da TaskCard

```markdown
---
id: TC-001
model: sonnet            # ou opus se crítico
risk: low                # low | medium | high
gates: [qa, tech_review] # default Standard; CRUD Fast-Path usa [qa]
source: <recommended | overridden | no_discovery | crud-fastpath>
---
```

`model` e `gates` controlam:

* Modelo do executor (auto-escala para `opus` em critical paths).
* Quais gates são executados ([fast-paths](../advanced/fast-path-gates.md) permitem pular).

Veja [Model Selection](../advanced/model-selection.md) e [Fast-path Gates](../advanced/fast-path-gates.md).

---

## Gates ativos

Toda TaskCard executada via [agent-spec-taskcard-run](../skills/taskcard/taskcard-run.md) passa por:

| Gate | Agent | Quando |
| --- | --- | --- |
| **Gate 1** | [agent-spec-qa-validator](../agents/qa-validator.md) | Após executor concluir |
| **Gate 2** | [agent-spec-staff-architecture-review](../agents/staff-architecture-review-agent.md) | Após Gate 1 aprovar |

Loop de correção até **3 tentativas TOTAIS** com auto-escalação sonnet→opus. Pela política débito-controlado vigente, achados **críticos, altos e médios bloqueiam** e voltam para correção; só os **baixos** viram débito anotado em `_run/run-report.md`, recolhido depois com `/agent-spec-debt-resolution`. Detalhes em [Gates e Loops](../concepts/gates-loops.md).

---

## Custo típico

### Standard mode

| Etapa | Tokens |
| --- | --- |
| Geração da TaskCard | ~20-40k |
| Execução com gates | ~50-100k |
| **Total** | **~80-150k** |

Com `gates: [qa]` (pula Tech Review) ou `gates: none` (sem gates), o custo cai significativamente.

### CRUD Fast-Path mode

| Etapa | Tokens (estimado) |
| --- | --- |
| Geração da TaskCard (template reduzido, 2 perguntas, 1 chamada batched do agent-spec-qa-test-generator) | ~15-25k |
| Execução com `gates: [qa]` (Tech Review pulado) | ~25-40k |
| **Total** | **~40-65k** |

Wall-clock: **30-45min** para CRUD de 4-6 campos × 4-6 endpoints. Vs ~2h no fluxo Standard.

---

## Customização dos paths

Editando `.claude/rules/agent-spec-taskcard-workflow-rules.md`, você pode:

* Mover `tasks/` para outra pasta (`taskcard.tasks.dir`).
* Mudar pattern do nome (`taskcard.tasks.pattern`).

Veja [Path Templates](../configuration/path-templates.md).

---

## Exemplo

```bash
# 1. (opcional) Discovery
/agent-spec-pre-refinement "validação de CPF no cadastro"

# 2. Gerar TaskCard
/agent-spec-taskcard-generate "adicionar validação de CPF no endpoint POST /users"

# 3. Executar com gates
/agent-spec-taskcard-run docs/specs/features/cadastro-cpf/v1/tasks/task-01-validar-cpf.md <seu-executor>
```

```
[Geração: TaskCard salva em tasks/task-01-validar-cpf.md]
[Execução: executor → Gate 1 APROVADO → Gate 2 approved → git add]

✅ TaskCard concluída.
```

Nesse exemplo, a demanda é fechada e reaproveita o padrão de validação que já existe no cadastro: a TaskCard registra o aceite técnico (CPF inválido retorna erro de validação, CPF válido segue o fluxo atual), os arquivos envolvidos e os casos de teste da seção 10. O executor implementa só esse recorte, o Gate 1 executa os testes e valida o aceite, e o Gate 2 confere se a mudança segue o padrão do projeto. Se um gate apontar problema crítico, alto ou médio, a task volta ao executor no loop de correção; se apontar só algo baixo, como um nome pouco claro, isso fica anotado como débito e a entrega conclui.

---

## Erros comuns e como sair deles

* **Usar TaskCard para feature com várias histórias:** a card vira um documento gigante e perde o foco. Se há 1 a 3 histórias de usuário distintas, suba para [miniSpec](minispec.md); se há decisão arquitetural nova, vá de [SDD](sdd.md). Na dúvida, rode `/agent-spec-pre-refinement` antes.
* **Pedido vago demais:** "melhorar o cadastro" não fecha escopo nem aceite. Descreva a mudança concreta e o comportamento esperado; a skill pergunta o que faltar, mas quanto mais fechado o pedido, melhor a TaskCard.
* **Pular os gates sem motivo:** `gates: [qa]` e o modo CRUD Fast-Path existem para padrão repetido sem decisão nova. Fora disso, mantenha os dois gates, é eles que seguram regressão e desvio de padrão.
* **Executor não registrado:** o framework não inclui executor pronto. Registre o agente da sua stack em `.claude/agents/` seguindo [Custom Executor](../customization/custom-executor.md) antes de executar.

---

## Acompanhamento

Ao salvar a TaskCard, o framework cria `docs/specs/features/{feature}/{version}/status.md` com as etapas do TaskCard e o Índice de Desenvolvimento de cada card. O run reescreve esse arquivo a cada gate. Detalhes em [status.md](../observability/status.md).

## Próximos passos

* [agent-spec-taskcard-generate (skill)](../skills/taskcard/taskcard-generate.md)
* [agent-spec-taskcard-run (skill)](../skills/taskcard/taskcard-run.md)
* [Pipeline — agent-spec-taskcard-run](../pipeline/taskcard-run.md) — operacional.
* [miniSpec](minispec.md) — para escopo um pouco maior.
* [Strategy Selector](../discovery/strategy-selector.md) — checklist de decisão.

---

> 🧭 **Ficou alguma dúvida sobre este caminho ou sobre o AgentSpec?**
> Pergunte diretamente para a skill de guia do framework: é só chamar **`/agent-spec-guide`** no seu agente e perguntar, por exemplo: "quando devo usar TaskCard em vez de miniSpec?" ou "o que acontece se um quality gate reprovar minha task?". Ela orienta sem alterar nenhum arquivo.
