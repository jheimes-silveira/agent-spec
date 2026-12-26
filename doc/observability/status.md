---
id: "status"
title: "status.md — índices humanos da feature"
sidebar_position: 3
---
# status.md — índices humanos da feature

Há dois arquivos `status.md`, um para a spec e outro para o ciclo de testes.

## Spec e implementação

Quando o plano de uma feature/versão é criado, o AgentSpec grava:

```text
docs/specs/features/{feature}/{version}/status.md
```

Este arquivo mostra:

- andamento em percentual e fração, exemplo `92% (11 / 12)`;
- última atualização no formato `YYYY-MM-DD HH:MM` (fuso local);
- interação corrente;
- débitos, só quando existirem;
- o que falta, em índice.

## Ciclo de testes

Quando `/agent-spec-qa-cycle` começa, o AgentSpec grava:

```text
docs/plan-tests/features/{feature}/{version}/status.md
```

Este arquivo mostra andamento do plano de testes, ambientes desta execução, modo do bug, próximo item e o que falta. A linha **Trava ativa** só aparece se o mesmo obstáculo falhou 3 vezes.

O arquivo e as pastas usam nome em inglês. O conteúdo permanece em pt-BR.

## O que os arquivos não substituem

| Artefato | Papel |
|---|---|
| `docs/specs/.../status.md` | índice humano da spec e da implementação |
| `docs/plan-tests/.../status.md` | índice humano do ciclo de testes |
| `_run/sdd_state.yaml` / `_run/minispec_state.yaml` | estado de máquina |
| `_run/run-report.md` | relatório do run e débitos |
| `_run/workflow-report.md` | telemetria |

Os dois `status.md` são gerados. Edição manual pode ser sobrescrita no próximo avanço.

Feature legada sem o arquivo de specs não quebra o run: a próxima escrita de progresso cria o arquivo.
