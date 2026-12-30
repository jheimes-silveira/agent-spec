<p align="center">
  <img src="doc/img/logo.svg" alt="Logo do AgentSpec: cérebro metade marca-texto amarelo e metade papel branco sobre fundo off-white, com circuito em tinta preta e terminais magenta" width="120" />
</p>

<h1 align="center">AgentSpec Framework</h1>

<p align="center">
  <strong>Especifique antes de codar, no tamanho certo da demanda.</strong>
</p>

<p align="center">
  <em>Skills, agentes especializados e regras de governança para desenvolver com IA sem perder contexto, qualidade nem rastreabilidade.</em>
</p>

<p align="center">
  <a href="https://agent-spec-doc.web.app"><img src="https://img.shields.io/badge/Documentação_oficial-agent--spec--doc.web.app-D6006D?style=for-the-badge&labelColor=1A1A1A" alt="Documentação oficial em agent-spec-doc.web.app" /></a>
</p>

<p align="center">
  <a href="https://github.com/jheimes-silveira/agent-spec"><img src="https://img.shields.io/badge/GitHub-jheimes--silveira%2Fagent--spec-1A1A1A?logo=github&labelColor=1A1A1A" alt="Repositório no GitHub" /></a>
  <a href="https://agent-spec-doc.web.app"><img src="https://img.shields.io/badge/Site-docs%20%2B%20diagramas-D6006D?labelColor=1A1A1A" alt="Site de documentação" /></a>
  <a href="doc/concepts/spec-driven.md"><img src="https://img.shields.io/badge/Metodologia-Spec--Driven%20Development-D6006D?labelColor=1A1A1A" alt="Spec-Driven Development" /></a>
  <a href="doc/concepts/gates-loops.md"><img src="https://img.shields.io/badge/Quality%20Gates-QA%20%2B%20Staff%20Review-1A1A1A?labelColor=D6006D" alt="Quality Gates" /></a>
  <a href="https://docs.claude.com/claude-code"><img src="https://img.shields.io/badge/Claude%20Code-Compatível-D6006D?labelColor=1A1A1A" alt="Claude Code" /></a>
  <a href="doc/prefacio.md"><img src="https://img.shields.io/badge/Docs-Markdown%20no%20repo-1A1A1A?labelColor=D6006D" alt="Documentação em Markdown no repositório" /></a>
</p>

## Instalar

> **Para instalar o AgentSpec, copie o texto abaixo e cole no chat da IA que você está usando.** A IA conduz o wizard.

```text
Instale o AgentSpec neste projeto.

Origem: https://github.com/jheimes-silveira/agent-spec
Use o wizard oficial de instalação.
Faça as perguntas uma por vez e grave o framework na raiz deste projeto.
```

[O que cada pergunta do wizard significa e por que ela é feita](doc/getting-started/wizard-questions.md)

Guia completo em [Instalação](doc/getting-started/installation.md).

<p align="center">
  <img src="doc/img/fluxograma-visao-geral.gif" alt="Fluxograma animado do AgentSpec: comece pela conversa direta com a IA para aprender, explorar, debug ou decisão curta, sem artefato e sem gates; se a demanda crescer, a ideia estiver vaga ou você estiver indeciso sobre o caminho, invoque /agent-spec-pre-refinement com o que aprendeu e refine junto com a IA, com ancoragem no projeto, esqueleto de rumos validado por você, Tree of Thought e convergência separando fato, hipótese e dúvida; a IA mede a complexidade por amplitude, personas, novidade e decisão transversal nova, recomenda o caminho mais leve entre TaskCard, miniSpec ou SDD em ramificação OU, salva pre-refinement.md e mostra o comando exato sem iniciar sozinha, e você decide, com override respeitado e registrado; especificação com aprovação onde o caminho pede e testes delegados ao QA; execução por task com Gate 1 QA executando a suíte e Gate 2 Staff conferindo arquitetura e ADRs, reprovação em loop até 3 tentativas, só achados baixos virando débito anotado, bloqueio escalando para você e conclusão com git add sem commit" width="720" />
</p>

## O que é, em 30 segundos

> **[Documentação oficial — https://agent-spec-doc.web.app](https://agent-spec-doc.web.app)**  
> Guia completo no navegador: navegação, trilha de capacitação, diagramas e páginas interativas. No repositório, o mesmo conteúdo em Markdown está em [`doc/`](doc/README.md).

O **AgentSpec** é um framework de **Spec-Driven Development (SDD)**, desenvolvimento orientado a especificações, para trabalhar com agentes de IA. Em vez de pedir código direto e gastar horas corrigindo o resultado, você especifica a demanda antes, no peso certo para o tamanho dela, e cada task implementada passa por dois filtros automáticos de qualidade, os **quality gates**. São **40 skills**, **3 agentes de gate**, templates de QA e correção, **6 arquivos de regras** e a documentação oficial — **[leia online](https://agent-spec-doc.web.app)** ou em [`doc/`](doc/README.md). Este repositório é o framework de Jheime Silveira para Spec-Driven Development com quality gates.

> 🧭 **Tem dúvidas sobre o AgentSpec? Pergunte direto para a skill de guia.**
>
> Chame **`/agent-spec-guide`** no seu agente e pergunte qualquer coisa sobre o framework, por exemplo: "qual caminho devo usar para uma feature média?", "o que são os quality gates?" ou "onde altero o caminho onde as specs são salvas?". Ela responde qual skill executar, como cada fluxo funciona e onde cada comportamento é configurado, sem alterar nenhum arquivo.

## O problema e como ele resolve

| Desafio ao desenvolver com IA | Como o AgentSpec resolve |
| :--- | :--- |
| Processo pesado demais para tarefa pequena, ou leve demais para feature complexa | O `/agent-spec-pre-refinement` aplica o **Strategy Selector** e recomenda conversa direta, TaskCard, miniSpec ou SDD pelo tamanho e risco da demanda |
| Perda de contexto entre sessões | Artefatos versionados em Markdown no próprio projeto, como `intent.md`, `scope.md`, `prd.md` e `task-01-slug.md` |
| Qualidade inconsistente e regressões | **Gate 1 (QA Validator)** valida critérios de aceite e executa os testes; **Gate 2 (Staff Architecture Review)** valida arquitetura, segurança e conformidade com ADRs |
| Custo e tokens desperdiçados | Contexto mínimo por subagente e modelo mínimo viável, com escalada automática em áreas sensíveis como autenticação e pagamentos |
| Dívida técnica invisível | Achados críticos, altos e médios bloqueiam e voltam para correção; só os baixos viram débito anotado e rastreável, pago depois com `/agent-spec-debt-resolution` |

## Os 3 caminhos: escolha pelo tamanho da demanda

<p align="center">
  <a href="doc/frameworks/taskcard.md"><img src="doc/img/caminho-taskcard.png" width="32%" alt="TaskCard, caminho leve para 1 task pontual: salva direto sem aprovação prévia, 11 seções com a Seção 10 delegada ao QA, execução de 1 card por vez sem paralelismo e modo CRUD Fast-Path com gates só QA; artefatos task-01-slug.md e task_plan.md só se 2 ou mais cards; suba para miniSpec com várias histórias ou SDD com decisão nova" /></a>
  <a href="doc/frameworks/minispec.md"><img src="doc/img/caminho-minispec.png" width="32%" alt="miniSpec, caminho intermediário para 2 a 3 rumos em módulo existente: intent, scope e tasks aprovados etapa a etapa, tech alignment opcional manual, execução por fases sem barreira entre tasks com lote paralelo seguro de até 4 e sem decisão arquitetural nova; artefatos intent.md, scope.md, task_plan.md e tasks/; suba para SDD com 4 ou mais rumos, multi-persona, greenfield ou ADR nova" /></a>
  <a href="doc/frameworks/sdd.md"><img src="doc/img/caminho-sdd.png" width="32%" alt="SDD, caminho completo para 4 ou mais rumos ou greenfield: PRD e Tech Spec aprovados com estratégia de testes delegada, barreira de gates com todos os QAs do lote antes dos Tech Reviews e ADR apenas se houver decisão nova, com criação manual; artefatos prd.md, tech_spec.md, task_plan.md e tasks/; desça para miniSpec com 2 a 3 rumos ou TaskCard em task pontual" /></a>
</p>

<p align="center">
  📄 <a href="doc/frameworks/taskcard.md">TaskCard</a> ·
  📄 <a href="doc/frameworks/minispec.md">miniSpec</a> ·
  📄 <a href="doc/frameworks/sdd.md">SDD</a>
</p>

| TaskCard | miniSpec | SDD |
| :---: | :---: | :---: |
| **1 task pontual** | **2 a 3 rumos** | **Feature complexa** |
| Artefato: `task-01-slug.md` | Artefatos: `intent.md` · `scope.md`<br>`task_plan.md` · `tasks/` | Artefatos: `prd.md` · `tech_spec.md`<br>`task_plan.md` · `tasks/` |
| Bug, ajuste ou CRUD repetido | Feature média em módulo existente | 4+ rumos, greenfield ou decisão nova |
| 📄 [Ver descrição completa](doc/frameworks/taskcard.md) | 📄 [Ver descrição completa](doc/frameworks/minispec.md) | 📄 [Ver descrição completa](doc/frameworks/sdd.md) |

Existe ainda a [conversa direta](doc/frameworks/conversa-direta.md), sem artefato e sem gates, para spikes, exploração e dúvidas. Na dúvida sobre qual caminho usar, comece pelo `/agent-spec-pre-refinement`, que recomenda o caminho, ou pergunte ao **`/agent-spec-guide`**. O comparativo completo está em [Frameworks — Visão Geral](doc/frameworks/overview.md) e o checklist de decisão em [Strategy Selector](doc/discovery/strategy-selector.md).

## Como funciona, do pedido ao código

1. **Discovery:** `/agent-spec-pre-refinement` clareia a ideia e recomenda o caminho pelo Strategy Selector.
2. **Especificação:** o caminho escolhido gera seus artefatos com aprovação humana entre as etapas, da TaskCard única ao PRD e Tech Spec do SDD.
3. **Execução:** depois do plano ou da TaskCard aprovados, o orquestrador percorre T1…TN (ou as cards da versão) sem nova aprovação e delega cada task ao **executor da stack**, o agente especialista da sua linguagem que você registra no projeto. O orquestrador coordena, não implementa.
4. **Gate 1, QA Validator:** valida critérios de aceite e casos de uso e é o único gate que executa a suíte de testes.
5. **Gate 2, Staff Architecture Review:** valida arquitetura, qualidade, segurança e conformidade com as ADRs, as decisões arquiteturais registradas.
6. **Loop de correção:** achados críticos, altos e médios bloqueiam e voltam ao executor, até 3 tentativas com escalada de modelo. Só os baixos viram débito anotado em `_run/run-report.md`, para cleanup futuro com `/agent-spec-debt-resolution`.
7. **Acompanhamento:** na inicialização, o framework grava `docs/specs/features/{feature}/{version}/status.md` com todas as etapas e o percentual de cada parte. Quando TaskCard, miniSpec ou SDD chega a 100% da implementação, o run informa a conclusão e pergunta se deseja um teste real na plataforma escolhida. Aceito, `/agent-spec-qa-cycle` fecha o plano de testes e grava `docs/plan-tests/features/{feature}/{version}/status.md`. Com a documentação de arquitetura habilitada, o fim do ciclo atualiza `docs/doc-architecture-technical/`.

Detalhes em [Pipeline — Visão Geral](doc/pipeline/overview.md), [Gates e Loops](doc/concepts/gates-loops.md) e [Os Quatro Caminhos](doc/concepts/four-paths.md).

## Instalação e primeiro uso

A instalação começa no topo desta página: copie o texto do wizard e cole no chat da IA.

O wizard varre o ambiente, aceita vários hosts, configura a especialização de QA e pergunta se a documentação de arquitetura fica habilitada. Novas versões são oferecidas por tag.

Depois registre o executor da sua stack seguindo o [guia de executor customizado](doc/customization/custom-executor.md) e dispare a primeira demanda:

```bash
/agent-spec-pre-refinement "Quero implementar autenticação com JWT e refresh token"
```

> 🧭 **Travou em alguma etapa da instalação ou do primeiro uso?** Pergunte direto para a skill de guia com **`/agent-spec-guide`**, por exemplo: "como configuro o executor de stack da minha linguagem?" ou "qual skill executo depois do pré-refinamento?".

Guia completo em [Instalação](doc/getting-started/installation.md), [Perguntas do wizard](doc/getting-started/wizard-questions.md), [Quick Start](doc/getting-started/quick-start.md) e [Primeira Feature Completa](doc/getting-started/first-feature.md).

## Quality gates e princípios

Toda task que gera código passa pelos dois gates antes de ser considerada concluída, nos três caminhos. O que muda entre TaskCard, miniSpec e SDD é a densidade da especificação antes da execução, não a qualidade da validação.

1. **Spec antes de código:** incerteza se resolve na especificação, onde iterar é barato.
2. **Contexto mínimo por subagente:** cada agente recebe só as interfaces, contratos e regras da sua função.
3. **Modelo mínimo viável:** modelo eficiente por padrão, escalada automática em caminhos críticos.
4. **Débito técnico controlado:** críticos, altos e médios bloqueiam; baixos são anotados e rastreados, nunca esquecidos.

Aprofunde em [Gates e Loops](doc/concepts/gates-loops.md), [Contexto Mínimo](doc/concepts/minimum-context.md) e [ADR — Visão Geral](doc/adr/overview.md).

## Estrutura do repositório

```text
agent-spec/
├── agents/   # 3 agentes: QA Validator, Staff Architecture Review e QA Test Generator
├── rules/    # 6 arquivos de regras: paths canônicos, critical paths e governança
├── skills/   # 40 skills executáveis (/agent-spec-*)
├── tools/    # wizard de instalação, status.md, geração Archify e cofre environments
└── doc/      # documentação oficial em Markdown
    ├── getting-started/  # instalação, quick start e primeira feature
    ├── frameworks/       # TaskCard, miniSpec, SDD, conversa direta e fluxogramas
    ├── discovery/        # pré-refinamento e Strategy Selector
    ├── pipeline/         # como cada caminho executa com os gates
    ├── skills/           # catálogo das skills
    ├── agents/           # especificação dos agentes
    ├── concepts/         # fundamentos, gates e contexto mínimo
    ├── adr/              # decisões arquiteturais
    ├── partes/           # trilha de capacitação completa (Partes I a VIII)
    └── img/              # logo e ilustrações, com o gerador gerar-ilustracoes.py
```

Para começar a ler: [Capítulo 0 — O Framework em 5 Minutos](doc/capitulo-0.md) e depois o caminho que combina com a sua demanda na tabela acima.

## Documentação oficial (site)

A documentação canônica para leitura e consulta está publicada em:

### [https://agent-spec-doc.web.app](https://agent-spec-doc.web.app)

Inclui o mapa completo do framework, trilha de capacitação, diagramas e páginas interativas (HTML) no **Firebase Hosting**. O diretório [`doc/`](doc/README.md) neste repositório espelha o conteúdo em Markdown.

## Mapa da documentação

**Começar agora**
[Instalar pelo chat da IA](#instalar) · **[Site — agent-spec-doc.web.app](https://agent-spec-doc.web.app)** · [Prefácio](doc/prefacio.md) · [Capítulo 0](doc/capitulo-0.md) · [Instalação](doc/getting-started/installation.md) · [Perguntas do wizard](doc/getting-started/wizard-questions.md) · [Quick Start](doc/getting-started/quick-start.md) · [Primeira Feature](doc/getting-started/first-feature.md) · [FAQ](doc/faq.md) · [Glossário](doc/glossary.md)

**Escolher o caminho**
[Frameworks — Visão Geral](doc/frameworks/overview.md) · [Conversa Direta](doc/frameworks/conversa-direta.md) · [TaskCard](doc/frameworks/taskcard.md) · [miniSpec](doc/frameworks/minispec.md) · [SDD](doc/frameworks/sdd.md) · [Strategy Selector](doc/discovery/strategy-selector.md) · [Pré-Refinamento](doc/discovery/pre-refinement.md)

**Entender a execução**
[Pipeline](doc/pipeline/overview.md) · [Gates e Loops](doc/concepts/gates-loops.md) · [Contexto Mínimo](doc/concepts/minimum-context.md) · [Agentes](doc/agents/overview.md) · [Catálogo de Skills](doc/skills/overview.md)

**Aprofundar**
[Trilha de Capacitação](doc/partes/parte-1/index.md) · [Conceitos](doc/concepts/overview.md) · [ADRs](doc/adr/overview.md) · [Configuração de Paths](doc/configuration/framework-paths.md) · [Executor Customizado](doc/customization/custom-executor.md) · [Troubleshooting](doc/troubleshooting.md) · [Documentação Consolidada](doc/agent-spec-completo.md)

## Perguntas frequentes

**Preciso usar o caminho completo sempre?**
Não. O peso do processo acompanha a demanda: conversa direta para explorar, TaskCard para 1 task, miniSpec para 1 a 3 histórias e SDD para feature complexa. O `/agent-spec-pre-refinement` recomenda o caminho.

**O AgentSpec funciona com a minha stack?**
Sim, ele é agnóstico de linguagem. Você registra um executor especialista da sua stack no diretório de agents do host e os gates validam qualquer frente, backend, frontend ou mobile. Veja [Executor Customizado](doc/customization/custom-executor.md).

**Onde as specs ficam salvas?**
Nos paths canônicos definidos nas rules, por exemplo `docs/specs/features/{feature}/{version}/` para os artefatos e `docs/prds/features/{feature}/{version}/prd.md` para o PRD do SDD. Para mudar, edite a rule do caminho, sem tocar nas skills.

**E se um gate reprovar a task?**
Achados críticos, altos e médios voltam ao executor no loop de correção, até 3 tentativas com escalada de modelo. Só os baixos passam como débito anotado, recolhido depois com `/agent-spec-debt-resolution`.

**Ainda ficou alguma dúvida sobre o framework?**
Pergunte direto para a skill de guia: chame **`/agent-spec-guide`** no seu agente e pergunte, por exemplo, "qual skill uso para criar uma rule?" ou "como funcionam os gates do run?". Ela orienta sem alterar nenhum arquivo.

## Autor e licença

Criado por [Jheime Silveira](https://github.com/jheimes-silveira), com foco em engenharia de software confiável com IA.

Licença: [MIT](LICENSE).
