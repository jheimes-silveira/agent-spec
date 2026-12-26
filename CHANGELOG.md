# Changelog

Todas as mudanças relevantes deste repositório são registradas aqui.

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
