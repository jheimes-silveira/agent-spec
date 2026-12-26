---
id: "agent-spec-qa-cycle"
title: "agent-spec-qa-cycle"
---
# agent-spec-qa-cycle

`Orchestrator`
> **Resumo**: Conduz o plano de testes da feature/versão até 100%. Antes do QA começar, pergunta ambientes (se houver mais de uma frente) e o modo do bug. Despacha o QA especializado e, no modo corrigir, os fixers materializados pelo wizard.

---

## Quando usar

* Depois da implementação, para fechar o plano de testes.
* Na retomada de um ciclo `em-execucao`.

## Relação com o Gate 1

O `agent-spec-qa-validator` continua sendo o Gate 1 das tasks. Este ciclo fecha o **plano de testes** em `docs/plan-tests/features/{feature}/{version}/`.

## Início da rodada

1. Lê o plano. Se não existir, cria um plano mínimo a partir da spec.
2. Uma frente especializada: usa essa frente. Duas ou três: pergunta quais ambientes testar agora.
3. Pergunta o modo do bug: só registrar na doc, ou acionar o agente dev.
4. Grava ambientes e modo em `docs/plan-tests/features/{feature}/{version}/status.md` e no plano.
5. Despacha o QA. Sem "posso continuar?" até 100% ou trava de 3 falhas no mesmo obstáculo.

Retomada automática não pergunta de novo.

## Encerramento

Atualiza `docs/plan-tests/features/{feature}/{version}/status.md`. Se `architectureDocs.enabled` for true, atualiza `docs/doc-architecture-technical/`. Falha da Archify não desfaz o ciclo.
