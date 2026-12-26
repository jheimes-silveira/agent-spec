---
id: "agent-spec-migrate-specs"
title: "agent-spec-migrate-specs"
---
# agent-spec-migrate-specs

`Maintenance`
> **Resumo**: Avalia features já existentes e migra cada uma para o layout `_run/`. Com `--apply`, cria `status.md` quando a feature ainda não tiver o índice humano.

---

## Quando usar

* Features antigas com artefatos de run na raiz da versão.
* Depois de atualizar o framework, para alinhar paths e criar o índice humano.

Não aborta um run em andamento. A migração é explícita.
