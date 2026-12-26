---
id: "agent-spec-guide"
title: "agent-spec-guide"
---
# agent-spec-guide

`Expert`
> **Resumo**: Navegador read-only do framework. Responde qual skill executar, como o fluxo funciona e qual rule alterar. Consulta os arquivos reais do host em que está rodando.

---

## Quando usar

* "Qual skill uso para...?"
* "Como funcionam os gates?"
* "Onde altero o path das specs?"
* "Onde vejo o andamento da feature?" — aponta para `docs/specs/features/{feature}/{version}/status.md`, com todas as etapas e o percentual de cada parte. O andamento do ciclo de testes fica em `docs/plan-tests/features/{feature}/{version}/status.md`.
* "Quando entra o teste real na plataforma?" — só depois que TaskCard, miniSpec ou SDD completa 100% da implementação. O run informa a conclusão e pergunta se deseja o teste.

## Fontes

* Skills, agents e rules do host (`skills/`, `agents/`, `rules/` no clone; `.claude/` ou `.agents/` no hospedeiro).
* Documentação em `doc/`. O site publicado em https://agent-spec-doc.web.app é outro artefato.

A skill não cria nem edita arquivos.
