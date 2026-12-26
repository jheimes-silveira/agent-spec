---
id: "agent-spec-docs-sync"
title: "agent-spec-docs-sync"
sidebar_position: 11
---
# agent-spec-docs-sync

`Maintenance`
> **Resumo**: Pente fino contínuo da documentação em `doc/` contra o estado real do código em `skills/`, `agents/` e `rules/` (ou nos diretórios equivalentes do host). Roda em duas fases — **Auditoria** (varre artefatos e produz um relatório de divergências) e **Aplicação** (gera o diff de cada item aprovado e aplica). **NUNCA aplica sozinha**: toda alteração passa por confirmação explícita via `AskUserQuestion`.

---

## Por que existe

Código e documentação derivam com o tempo: uma skill nova nasce sem página, uma flag muda no `SKILL.md` mas não na doc, um capítulo da espinha narrativa fica pendente de migração, um link interno quebra. Sem uma auditoria sistemática, esse débito documental se acumula silenciosamente — e a Referência deixa de ser confiável como fonte de consulta.

`agent-spec-docs-sync` fecha esse ciclo: compara as duas camadas da documentação (espinha narrativa + Referência técnica) com as fontes de verdade, reporta as divergências por severidade e propõe correções — sempre com diff revisável, nunca aplicando direto.

---

## Quando usar

* Depois de mexer em skills, agents ou rules do host — para garantir que a Referência reflete a mudança.
* Antes de cada release — para auditar divergências acumuladas.
* Após adicionar/renomear/remover uma skill — para gerar/atualizar a página da Referência.
* Periodicamente, para evitar acúmulo de débito documental.

## Quando NÃO usar

| Cenário | Por quê |
| --- | --- |
| Documentação ainda em rascunho local (sem commit) | A skill audita o working tree — use após estabilizar |
| Skills, agents ou rules do host em sincronização ativa | Espere terminar para evitar relatório inconsistente |
| Você quer migrar UMA Parte específica da espinha narrativa | Use o gabarito em [`/contributing/docs-style-guide`](../../contributing/docs-style-guide.md) — a skill é para auditoria, não escrita criativa |
| Você quer republicar o site visual | O site em https://agent-spec-doc.web.app é outro pipeline; esta skill audita `doc/` neste clone |

---

## Fontes de verdade

| Fonte | Tipo | O que documenta |
| --- | --- | --- |
| Diretório de skills do host (`skills/` no clone; `.claude/skills/`, `.agents/skills/` ou equivalente no hospedeiro) | Skill | Capacidade/comando disponível ao agente |
| Diretório de agents do host | Agent | Subagente especializado (gates, executores, geradores) |
| Diretório de rules do host | Rule | Regras carregadas no system-prompt |
| `doc/agent-spec-completo.md` | Espelho | Fonte canônica da espinha narrativa. O site publicado é outro artefato; não finja que `docs/site` existe neste clone |

**Convenção de grupo da skill** (inferida pelo slug): `sdd-*` → `skills/sdd/` · `minispec-*` → `skills/minispec/` · `taskcard-*` → `skills/taskcard/` · `adr-*` → `skills/adr/` · demais → `skills/shared/`.

---

## As 5 dimensões da auditoria

| # | Dimensão | O que detecta | Severidade típica |
| --- | --- | --- | --- |
| 1 | **Skills/agents/rules sem doc** | Artefato no diretório de skills/agents/rules do host sem página correspondente na Referência | alta |
| 2 | **Drift de conteúdo** | Comando/flag no `SKILL.md` ausente na doc (média); flag na doc inexistente na fonte (alta); `description` divergente do "Visão Geral" | média/alta |
| 3 | **Capítulos da espinha narrativa pendentes** | Capítulos do PDF (0–25) + Apêndices (A–G) ainda não migrados ou desatualizados | INFO |
| 4 | **Conformidade de gabarito** | Os 7 critérios do guia de estilo (frontmatter, pergunta-guia, callout, diagrama, `## 📚 Aprofundamento na Referência`, links válidos, exercícios com gabarito) | baixa/média |
| 5 | **Links internos quebrados** | Link relativo inválido em `doc/**/*.md` | alta |

A Dimensão 2 usa **heurísticas simples** (presença/ausência de tokens), não embedding — a skill é determinística.

---

## Fluxo de execução

### FASE 0 — Calibração

Pergunta o **escopo** via `AskUserQuestion`: **Completa** (5 dimensões), **Só código → docs**, **Só espinha narrativa** ou **Só links**.

### FASE 1 — Coleta

Levanta o inventário factual de cada fonte (skills locais, agents, rules, páginas de doc, sumário do PDF). Não interpreta ainda.

### FASE 2 — Análise por dimensão

Executa apenas as dimensões selecionadas, produzindo um item estruturado por divergência (`tipo`, `severidade`, `artefato`, `esperado`, `acao_sugerida`).

### FASE 3 — Apresentação do relatório

Mostra tabela consolidada **antes** de propor mudanças, depois `AskUserQuestion` em **4 ondas** (mesmo padrão de [`/agent-spec-debt-resolution`](debt-resolution.md)):

1. **Atalho global** — "Aplicar TODAS / Escolher uma por uma / Só altas / Cancelar".
2. **Altas** (multiSelect, blocos de 4) — se onda 1 = "Escolher um por um".
3. **Médias** — idem.
4. **Baixas** — idem, se ≥ 5 baixas.

Itens **INFO** (pendência de planejamento, ex.: capítulo da espinha narrativa não migrado) não entram em pergunta — viram sugestão de próximos passos.

### FASE 4 — Aplicação com diff revisável

Para cada item aprovado: gera o conteúdo (template da skill ou do guia de estilo), **mostra o diff**, aguarda confirmação e aplica via `Write`/`Edit`.

### FASE 5 — Validação e fechamento

Valida os links internos relativos em `doc/`. O site publicado em https://agent-spec-doc.web.app é outro pipeline; não dependa de `docs/site` nem de `npm run build` neste clone.

---

## Comando

```bash
/agent-spec-docs-sync
```

---

## Guardrails invioláveis

| # | Guardrail |
| --- | --- |
| 1 | **NUNCA** sobrescrever conteúdo conceitual existente sem confirmar |
| 2 | **NUNCA** apagar página da Referência (URL pode estar bookmarked) |
| 3 | **NUNCA** fingir que `docs/site` existe neste clone |
| 4 | **SEMPRE** seguir as 7 regras do guia de estilo ao criar capítulo da espinha narrativa |
| 5 | **SEMPRE** preservar URLs existentes; movimentação só com redirect ou link cruzado |
| 6 | **SEMPRE** validar links internos de `doc/` ao final |
| 7 | **NUNCA** aplica sozinha — toda alteração passa por `AskUserQuestion` |

---

## Skills relacionadas

* [agent-spec-curate-project-rules](curate-project-rules.md) — avalia se uma convenção vira regra; docs-sync audita se a regra já existente está refletida na doc.
* [agent-spec-semantic-commit](semantic-commit.md) — registra no git as mudanças de doc que docs-sync aplicar.

---

## Próximos passos

* [Guia de estilo da documentação](../../contributing/docs-style-guide.md) — os 7 critérios de gabarito e o inventário de migração.
* [Skills — visão geral](../overview.md) — mapa de todas as skills auditadas.
* [Agents — visão geral](../../agents/overview.md) — os agents auditados pela Dimensão 1.
