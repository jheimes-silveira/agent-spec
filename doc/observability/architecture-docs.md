---
id: "architecture-docs"
title: "Documentação técnica de arquitetura"
sidebar_position: 4
---
# Documentação técnica de arquitetura

Recurso opcional do projeto hospedeiro. Quando habilitado, cada ciclo do AgentSpec, ao finalizar, atualiza:

```text
docs/doc-architecture-technical/
```

A geração usa a [Archify](https://github.com/tt-a1i/archify) (Apache-2.0).

## Arquivos mínimos

| Arquivo | Função |
|---|---|
| `README.md` | índice humano em pt-BR |
| `architecture.html` | diagrama interativo |
| `architecture.json` | fonte editável |
| `diagnosis.html` | diagnóstico, quando a stack for suportada |
| `last-update.md` | ciclo, data e resultado |

Os HTML abrem no navegador sem a Archify instalada.

## Liga e desliga

- wizard de instalação;
- `/agent-spec-architecture-docs on|off`.

Desligar não apaga a pasta. Falha da Archify não desfaz o ciclo. No ciclo de testes, `docs/plan-tests/features/{feature}/{version}/status.md` registra que a documentação não foi atualizada. No fim do run de implementação, o registro vai para o `status.md` de `docs/specs/`.
