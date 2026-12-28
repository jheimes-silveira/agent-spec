# Como contribuir

O AgentSpec é o framework de Spec-Driven Development de Jheime Silveira: quatro caminhos, dois quality gates e débito controlado.

## Onde mudar o quê

- Metodologia, skill, agent, rule ou `doc/`: neste repositório.
- Adaptação de host: o wizard em `tools/install/` gera a visão do host. Não edite uma cópia adaptada como fonte.
- Site visual: repositório `agent-spec-doc`, publicado em https://agent-spec-doc.web.app

## Fluxo

1. Abra uma issue descrevendo o problema ou a proposta.
2. Crie uma branch a partir de `main`.
3. Altere a fonte (skills, agents, rules, `doc/`).
4. Rode o checklist documental abaixo.
5. Abra um pull request.

## Checklist documental (obrigatório antes de tag)

1. `/agent-spec-docs-sync` (ou equivalente) contra `doc/` e as pastas reais de `skills/`, `agents/` e `rules/`.
2. Zero ocorrência vigente de `médios/baixos` como política atual, de `30 skills` / `36 skills` / `39 skills` desatualizados e de `execução ainda é sequencial`. O catálogo vigente tem 40 skills.
3. Toda pasta em `skills/` tem entrada em `doc/skills/overview.md` (hoje: 40 skills).
4. FAQ, pipeline e skills descrevem o mesmo paralelismo.

A política canônica: críticos, altos e médios bloqueiam; só baixos viram débito anotado em `_run/run-report.md`.
