# Oferta opcional do design da feature

Registrar o design da página significa produzir o `design.md` da feature (`design.feature.path` → `/docs/specs/features/{feature}/{version}/design.md`) via `/agent-spec-generate-design`.

A etapa é **opcional**. O pipeline **sugere**; o usuário decide. Ausência de `design.md` não bloqueia a tech spec nem o scope.

## Quando oferecer

Ofereça **depois** do documento de produto aprovado (`prd.md` no SDD ou `intent.md` no miniSpec) e **antes** do documento de COMO técnico (`tech_spec.md` ou `scope.md`).

Ofereça somente quando identificar que a feature terá **interface web ou mobile**:

- o PRD/Intent descreve telas, páginas, jornada visual ou interação do usuário com a interface; ou
- o `pre-refinement.md` ou o `tech-alignment.md` indica frente web ou mobile; ou
- na dúvida, pergunte: `Esta feature terá interface web ou mobile?`

Não ofereça quando:

- a feature for só backend, API, job ou integração **sem** interface;
- `design.md` já existir no path da feature;
- `steps.design.status` já estiver `completed` ou `skipped`;
- a oferta já tiver sido recusada nesta versão.

TaskCard não entra nesta oferta: `/agent-spec-generate-design` só aceita `prd.md` ou `intent.md`.

## Ordem no turno

Uma pergunta por vez.

1. No SDD, a pergunta de tech alignment (se ainda não respondida) vem **antes** desta oferta.
2. Se o usuário pediu tech alignment neste turno, **não** ofereça o design agora — a oferta ocorre depois que o alignment for aprovado.
3. Se o usuário recusou o alignment, ou o alignment já foi aprovado, rode esta oferta.

## Como oferecer

Use a ferramenta de perguntas estruturadas do host. Texto:

`Esta feature parece ter interface web ou mobile. Quer registrar o design da página agora (opcional) com /agent-spec-generate-design? Isso gera o design.md antes da tech spec/scope. (sim/não)`

- **sim** → oriente a invocar `/agent-spec-generate-design` com o path do `prd.md` ou `intent.md`. Não inicie a tech spec/scope neste turno. Não peça `continuar` para a etapa técnica enquanto o design aceito não estiver aprovado.
- **não** → marque `steps.design.status: skipped` no estado do pipeline (se o arquivo existir) e siga. Peça `continuar` para a tech spec/scope.

Se a feature for backend, não pergunte e não marque design como etapa aplicável além do que a skill de produto já grava.

## `continuar`

Se o produto está aprovado, a feature tem interface, `design.md` não existe e `steps.design` ainda está `pending`, o `continuar` **não** pula direto para a tech spec/scope: rode esta oferta uma vez. Se o usuário enviar `continuar` de novo sem aceitar, trate como recusa (`skipped`) e inicie a etapa técnica.
