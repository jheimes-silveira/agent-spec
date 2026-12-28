---
id: "agent-spec-qa-cycle"
title: "agent-spec-qa-cycle"
---
# agent-spec-qa-cycle

`Orchestrator`
> **Resumo**: Só entra depois que TaskCard, miniSpec ou SDD completa 100% da implementação. O run informa a conclusão e pergunta se deseja um teste real na plataforma escolhida. Aceito, conduz o plano de testes até 100%. Antes do QA começar, pergunta ambientes (se houver mais de uma frente) e o modo do bug. Despacha o QA especializado e, no modo corrigir, os fixers materializados pelo wizard.

---

## Quando usar

* Ao fim de TaskCard, miniSpec ou SDD, quando a implementação chegou a 100% e o usuário aceitou o teste real.
* Na retomada de um ciclo `em-execucao`.

Não sugira este ciclo durante a geração da spec nem no meio da implementação.

## Relação com o Gate 1

O `agent-spec-qa-validator` continua sendo o Gate 1 das tasks. Este ciclo fecha o **plano de testes** em `docs/plan-tests/features/{feature}/{version}/`.

## Início da rodada

1. Confere se a implementação da feature/versão está em 100% comprovado (`status.md` em 100% e `assert-execution-close.mjs --require-complete`). Se não estiver, recusa a nova execução.
2. Lê o plano. Se não existir, cria um plano mínimo a partir da spec.
3. Uma frente especializada: usa essa frente. Duas ou três: pergunta quais ambientes testar agora.
4. Pergunta o modo do bug: só registrar na doc, ou acionar o agente dev.
5. Grava ambientes e modo em `docs/plan-tests/features/{feature}/{version}/status.md` e no plano. Na inicialização, o arquivo lista todas as etapas da rodada e o percentual de cada parte.
6. Com `environments.enabled` ativo, herda a conta do ambiente pelo id local no cofre. Com desativado, segue o pré-flight atual.
7. Despacha o QA. Sem "posso continuar?" até 100% ou trava de 3 falhas no mesmo obstáculo.

Retomada automática não pergunta de novo.

## Encerramento

Atualiza `docs/plan-tests/features/{feature}/{version}/status.md`. Se `architectureDocs.enabled` for true, atualiza `docs/doc-architecture-technical/`. Falha da Archify não desfaz o ciclo.
