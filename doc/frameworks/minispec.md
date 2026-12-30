---
id: "minispec"
title: "miniSpec"
sidebar_position: 4
---
# miniSpec

`miniSpec`

Caminho intermediário. **Intent + (Tech Direction opcional) + Scope + Tasks**. Para features médias com 1-3 User Stories, módulo existente, sem ADR nova.

![Fluxograma animado do miniSpec: Intent com 5 perguntas aprovado por você, tech alignment opcional invocado manualmente, Scope na variante web, mobile ou backend aprovado, ADRs com conformidade literal e candidatos só sinalizados, Tasks atômicas com testes da seção 5 delegados ao QA Test Generator consolidados por camada; artefatos intent.md, scope.md, task_plan.md, tasks/ e estado em _run/; execução por fases com dependências e lote paralelo re-verificado de no máximo 4, gates sequenciais por task, loop até 3 tentativas, só baixo virando débito anotado e conclusão com git add sem commit](../img/fluxograma-minispec.gif)

> 🗺️ **[Fluxograma completo do miniSpec](fluxogramas/minispec.md)** — ecossistema visual com o fluxo principal e todos os alternativos (reprovações nos gates, loops de correção, débito).

> 🧭 **Ficou alguma dúvida sobre este caminho ou sobre o AgentSpec?**
> Pergunte diretamente para a skill de guia do framework: é só chamar **`/agent-spec-guide`** no seu agente e perguntar, por exemplo: "minha feature tem 2 histórias, miniSpec basta ou preciso de SDD?" ou "onde altero o caminho onde o intent.md é salvo?". Ela orienta sem alterar nenhum arquivo.


---

## Por que miniSpec existe

Entre TaskCard (1 task atômica) e SDD (feature grande, multi-persona), há um espaço enorme: **features com 1-3 US, uma persona, decisões técnicas claras mas que precisam decomposição em tasks**.

A miniSpec cobre esse espaço sem o overhead do PRD, Tech Spec formal e ADRs do SDD. Mantém:

* **Rastreabilidade**: Intent → Scope → Tasks → CTs.
* **Gates ativos**: cada task passa por QA + Tech Review.
* **Anti-fragmentação**: regras de decomposição evitam tasks atômicas demais.

E elimina:

* PRD pesado (Intent é mais leve).
* Tech Spec longo com 16 seções (Scope é direto).
* ADRs novas (assume reuso de padrões existentes).

---

## Quando usar

* **1-3 User Stories** distintas.
* Envolve **produto ou design** (revisão de UX).
* **Incremento em módulo existente** (não greenfield).
* **Sem decisão arquitetural nova** que vire ADR.

**Exemplos**:

* "Adicionar filtros e ordenação no catálogo".
* "Implementar password reset".
* "Adicionar export CSV nos relatórios".

## Quando **não** usar

* Task isolada com 1-3 arquivos → use [TaskCard](taskcard.md).
* ≥ 4 US, multi-persona, ADR nova, greenfield → use [SDD](sdd.md).
* Spike/aprendizado → use [Conversa direta](conversa-direta.md).

---

## Variantes do Scope

A skill [agent-spec-minispec-generate-scope](../skills/minispec/minispec-generate-scope.md) detecta automaticamente (ou confirma com o usuário) a frente do projeto e seleciona um template especializado:

| Variante | Template | Seções-chave |
| --- | --- | --- |
| **Web** | `scope_template_web.md` | Páginas/Componentes, Estado (Redux/Zustand/Context/Signals), Integração com APIs, i18n/a11y, Feature Flags |
| **Mobile** | `scope_template_mobile.md` | Telas/Componentes, Estado (BLoC/Riverpod/Provider), Hardware (câmera/GPS/biometria/NFC), Offline-first |
| **Backend** | `scope_template_backend.md` | Endpoints/Rotas, Banco de Dados (tabelas + migrações), Services/Regras de Negócio, Integrações Externas, Observabilidade |

A variante é escolhida na **FASE 0.0** da skill, gravada em `_run/minispec_state.yaml` e no cabeçalho do SCOPE. Veja [Variantes do Scope — referência completa](../reference/scope-variants.md).

---

## Skills do framework

```
[discovery opcional]
   │
   ▼
agent-spec-minispec-generate-intent
   │
   ▼ (intent.md aprovado)
[agent-spec-generate-tech-alignment — opcional]
   │
   ▼ (tech-alignment salvo ou pulado)
[agent-spec-generate-design — opcional, sugerido se web/mobile com interface]
   │
   ▼ (design.md salvo ou pulado)
agent-spec-minispec-generate-scope
   │
   ▼ (scope.md aprovado)
agent-spec-minispec-generate-tasks (delega §5 consolidado por camada ao agent-spec-qa-test-generator)
   │
   ▼ (task_plan.md + tasks/T*.md aprovados)
agent-spec-minispec-run-tasks (executor + Gate 1 QA + Gate 2 Tech Review)
```

| Skill | Etapa | Tipo |
| --- | --- | --- |
| [agent-spec-minispec-generate-intent](../skills/minispec/minispec-generate-intent.md) | Intent (O QUE / POR QUÊ) | Generator |
| [agent-spec-generate-tech-alignment](../skills/shared/generate-tech-alignment.md) | Tech Alignment direto (compartilhado SDD/miniSpec) | Expert |
| [agent-spec-generate-design](../skills/shared/generate-design.md) | Design da feature (opcional, sugerido após a Intent se houver interface web/mobile) | Generator |
| [agent-spec-minispec-generate-scope](../skills/minispec/minispec-generate-scope.md) | Scope (COMO) | Generator |
| [agent-spec-minispec-generate-tasks](../skills/minispec/minispec-generate-tasks.md) | Task Plan + tasks individuais | Generator |
| [agent-spec-minispec-run-tasks](../skills/minispec/minispec-run-tasks.md) | Execução com gates | Orchestrator |

> **Tech Alignment é opcional**: gera um documento curto com decisões técnicas que o usuário já tem na cabeça (REST vs GraphQL, stack, padrões). Pule esta etapa se a feature for trivial e nenhuma decisão precisa ser registrada.

> **Design é opcional**: depois da Intent aprovada e antes do Scope, o fluxo sugere `/agent-spec-generate-design` quando identifica interface web ou mobile. Gera o `design.md`. Recusar não bloqueia o Scope.

---

## Artefatos gerados

```
docs/specs/features/<feature>/v1/
├── intent.md                   # O QUE / POR QUÊ
├── tech-alignment.md           # decisões técnicas curtas (opcional)
├── scope.md                    # COMO
├── task_plan.md                # índice (fases + tabela)
├── tasks/
│   ├── T1.md
│   ├── T2.md
│   └── ... TN.md
└── _run/
    ├── qa_context.md           # contexto de QA extraído proativamente
    ├── minispec_state.yaml     # estado do pipeline
    └── run-report.md           # relatório da execução e débitos anotados
```

Paths resolvidos pelas rules `agent-spec-minispec-workflow-rules.md` e `agent-spec-workflow-rules.md`. Veja [Path Templates](../configuration/path-templates.md).

| Artefato | Quem gera | O que contém | Quem consome |
| --- | --- | --- | --- |
| `intent.md` | `/agent-spec-minispec-generate-intent` | O quê e por quê: problema, histórias de usuário e critérios de aceite | Scope, tasks e os gates |
| `tech-alignment.md` (opcional) | `/agent-spec-generate-tech-alignment` | Decisões técnicas curtas já tomadas | Scope e executor |
| `scope.md` | `/agent-spec-minispec-generate-scope` | O como: desenho técnico na variante Web, Mobile ou Backend | Tasks e executor |
| `task_plan.md` + `tasks/T{n}.md` | `/agent-spec-minispec-generate-tasks` | Plano e tasks atômicas com testes por task | `/agent-spec-minispec-run-tasks` e os gates |
| `_run/qa_context.md` | `/agent-spec-minispec-generate-tasks` | Contexto enxuto de QA extraído da especificação | Gate 1 e Gate 2 |
| `_run/minispec_state.yaml` | Skills do pipeline | Estado e aprovações de cada etapa | Skills seguintes do pipeline |
| `_run/run-report.md` | `/agent-spec-minispec-run-tasks` | Relatório humano da execução e débitos baixos anotados | Você e a `/agent-spec-debt-resolution` |

---

## Pipeline (fluxo completo)

```
1. /agent-spec-pre-refinement (opcional)                  → pre-refinement.md (recomenda miniSpec)
2. /agent-spec-minispec-generate-intent                   → intent.md
3. /agent-spec-generate-tech-alignment                    → tech-alignment.md (opcional)
4. /agent-spec-minispec-generate-scope                    → detecta variante (FASE 0.0: Web|Mobile|Backend) → scope.md
5. /agent-spec-minispec-generate-tasks                     → task_plan.md + tasks/ + .qa_context.md
6. /agent-spec-minispec-run-tasks <task_plan> <agent>     → executa com gates
7. /agent-spec-debt-resolution <feature_path> [agent]     → OPCIONAL — gera v{N+1}-debits/ com cleanup
8. /agent-spec-minispec-run-tasks v{N+1}-debits/...       → executa cleanup
```

![Parte 1 de 2 do pipeline miniSpec, geração: entrada direta ou via discovery com source no state, glossário de domínio, Intent com 5 perguntas aprovado, tech alignment opcional invocado por você, Scope na variante aprovado, ADRs com conformidade literal, challenge opcional, decomposição em tasks, testes da seção 5 delegados ao QA com qa_context e aprovação do conjunto com ramo de ajuste sem gravar state; artefatos intent.md, scope.md, task_plan.md, tasks/ e _run/minispec_state.yaml, terminando no nó Pronto para executar](../img/fluxograma-minispec-detalhe-1-geracao.gif)

A parte 2 continua do nó **Pronto para executar**, com a execução e os gates:

![Parte 2 de 2 do pipeline miniSpec, execução: continuação do nó Pronto para executar, executor resolvido, DAG reconciliado entre task_plan e tasks, lote paralelo re-verificado de no máximo 4 sem barreira entre tasks, gates sequenciais com vereditos, loop de correção com 3 tentativas no total e escalação de modelo, débito baixo anotado com cleanup manual v{N+1}-debits selecionado por você, bloqueio propagando a dependentes e conclusão com git add sem commit, state atualizado e critérios finais com build e testes](../img/fluxograma-minispec-detalhe-2-execucao.gif)

Aprovação humana **mandatória entre cada etapa**. Claude não avança sem aprovação.

Na execução, o miniSpec roda por fases. Lote paralelo só quando todos os guards passam: DAG independente, paths disjuntos, símbolos disjuntos, nenhum arquivo de alta contenção compartilhado, teto de 4, e serialização de QA se duas tasks do lote tiverem integração/E2E no mesmo working tree. Dentro da mesma task, Gate 1 e Gate 2 continuam sequenciais. Se um guard falhar, o orquestrador cai para sequencial e registra o motivo em `_run/workflow-report.md`.

### Pós-execução: cleanup de débitos (opcional)

Após o passo 6, `_run/run-report.md` da v{N} pode conter débitos baixos anotados pela política débito-controlado vigente (críticos, altos e médios bloqueiam; médios só aparecem anotados em features rodadas sob a política antiga). A skill [`/agent-spec-debt-resolution`](../skills/shared/debt-resolution.md) consome esses débitos:

* Lê `_run/run-report.md` da v{N}.
* Pergunta o especialista da stack (Go/Flutter/JS/etc.) via descoberta interativa.
* Especialista classifica cada débito como `recomendado_corrigir` ou `perfumaria`.
* Usuário escolhe interativamente quais incluir.
* Gera `docs/specs/features/<feature>/v{N+1}-debits/` com `intent.md` + `scope.md` + `task_plan.md` + `tasks/T{n}.md` (frontmatter `gates: [qa]` — cleanup é `code_review_only`).
* Executar com `/agent-spec-minispec-run-tasks v{N+1}-debits/task_plan.md`.

A versão `v{N+1}-debits/` é uma **versão técnica de cleanup**, não funcional — coexiste com a próxima `v{N+1}/` funcional sem conflito.

---

## Frontmatter de cada task

```markdown
- model: sonnet                # ou opus se crítico
- risk: low                    # low | medium | high
- gates: [qa, tech_review]     # default
```

Detalhes em [Model Selection](../advanced/model-selection.md) e [Fast-path Gates](../advanced/fast-path-gates.md).

---

## Gates ativos

Idêntico ao [SDD](sdd.md) e [TaskCard](taskcard.md):

* **Gate 1**: [agent-spec-qa-validator](../agents/qa-validator.md).
* **Gate 2**: [agent-spec-staff-architecture-review](../agents/staff-architecture-review-agent.md).
* Loop de correção até 3 tentativas com auto-escalação sonnet→opus.
* Política débito-controlado vigente: críticos, altos e médios rejeitam e voltam para correção; só os baixos viram débito anotado em `_run/run-report.md`, recolhido por `/agent-spec-debt-resolution`.

Detalhes em [Gates e Loops](../concepts/gates-loops.md). Operacional em [Pipeline — agent-spec-minispec-run-tasks](../pipeline/minispec-run-tasks.md).

---

## Custo típico

| Fase | Tokens |
| --- | --- |
| Intent | ~30-50k |
| Tech Alignment (opcional) | ~10-20k |
| Scope | ~50-80k |
| Task Plan + tasks | ~80-120k |
| Execução (4 tasks, caminho de sucesso) | ~200-300k |
| **Total** | **~400-600k** |

Com otimizações (qa_context, consolidação por camada), pode cair para ~250-400k.

---

## Customização dos paths

Edite `.claude/rules/agent-spec-minispec-workflow-rules.md` para:

* Mover artefatos miniSpec (`minispec.intent.path`, `minispec.scope.path`, etc.).
* Customizar paths de testes / qa_context.

Veja [Path Templates](../configuration/path-templates.md).

---

## Exemplo

```bash
# 1. Discovery
/agent-spec-pre-refinement "filtros e ordenação no catálogo de produtos"

# 2. Intent
/agent-spec-minispec-generate-intent "adicionar filtros e ordenação no catálogo"

# 3. Tech Alignment (opcional)
/agent-spec-generate-tech-alignment docs/specs/features/catalogo-filtros/v1/intent.md \
  "REST padrão existente, filtros via query params, sem persistência por usuário"

# 4. Scope
/agent-spec-minispec-generate-scope docs/specs/features/catalogo-filtros/v1/intent.md

# 5. Tasks
/agent-spec-minispec-generate-tasks docs/specs/features/catalogo-filtros/v1/intent.md \
                          docs/specs/features/catalogo-filtros/v1/scope.md

# 6. Execução
/agent-spec-minispec-run-tasks docs/specs/features/catalogo-filtros/v1/task_plan.md <seu-executor>
```

---

Nesse exemplo, o catálogo já existe e a feature tem histórias claras de filtrar e ordenar sem mudar a arquitetura: o Intent registra o problema e os critérios de aceite, o Scope desenha a solução reaproveitando o padrão de listagem do projeto e as tasks dividem a entrega em passos executáveis, cada um com seus testes. Na execução, cada task passa pelo executor e pelos dois gates; achado crítico, alto ou médio volta para correção e só o baixo fica anotado como débito.

---

## Erros comuns e como sair deles

* **Pular a aprovação entre etapas:** Intent, Scope e Tasks têm aprovação humana mandatória entre si. Aprovar sem ler transfere o erro de entendimento para o código, onde corrigir custa mais.
* **Usar miniSpec com decisão arquitetural nova:** se a feature exige padrão novo, integração externa crítica ou ADR, o caminho é [SDD](sdd.md). O miniSpec assume reuso dos padrões existentes.
* **Histórias demais para o caminho:** passou de 3 histórias de usuário ou entrou outra persona, suba para SDD antes de gerar o Scope. Na dúvida, `/agent-spec-pre-refinement` recomenda o caminho.
* **Scope genérico:** o Scope precisa fechar o como na variante certa, Web, Mobile ou Backend. Se ele só repete o Intent, as tasks nascem vagas e os gates reprovam por falta de critério.

---

## Acompanhamento

Na inicialização, o framework cria `docs/specs/features/{feature}/{version}/status.md` com todas as etapas do miniSpec e o Índice de Desenvolvimento. Ao salvar o plano, o índice passa a listar `T1`…`TN`. O run reescreve esse arquivo a cada task e a cada gate. Detalhes em [status.md](../observability/status.md).

## Próximos passos

* [Pipeline — agent-spec-minispec-run-tasks](../pipeline/minispec-run-tasks.md) — execução operacional.
* [TaskCard](taskcard.md) — alternativa para escopo menor.
* [SDD](sdd.md) — alternativa formal para escopo maior.
* [Strategy Selector](../discovery/strategy-selector.md) — checklist de decisão.
* [Gates e Loops](../concepts/gates-loops.md) — pipeline de validação.
* [agent-spec-debt-resolution](../skills/shared/debt-resolution.md) — pós-execução opcional para cleanup de débitos.

---

> 🧭 **Ficou alguma dúvida sobre este caminho ou sobre o AgentSpec?**
> Pergunte diretamente para a skill de guia do framework: é só chamar **`/agent-spec-guide`** no seu agente e perguntar, por exemplo: "minha feature tem 2 histórias, miniSpec basta ou preciso de SDD?" ou "onde altero o caminho onde o intent.md é salvo?". Ela orienta sem alterar nenhum arquivo.
