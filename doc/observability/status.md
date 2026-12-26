---
id: "status"
title: "status.md — índice humano da feature"
sidebar_position: 3
---
# status.md — índice humano da feature

Quando o plano de uma feature/versão é criado, o AgentSpec grava:

```text
docs/specs/features/{feature}/{version}/status.md
```

O arquivo e as pastas usam nome em inglês. O conteúdo permanece em pt-BR.

## O que o arquivo mostra

- andamento em percentual e fração, exemplo `92% (11 / 12)`;
- última atualização no formato `YYYY-MM-DD HH:MM` (fuso local);
- interação corrente;
- débitos, só quando existirem;
- o que falta, em índice.

Durante o ciclo de testes, uma segunda tabela (**Ciclo de testes**) mostra andamento do plano, ambientes, modo do bug e o próximo item. A linha **Trava ativa** só aparece se o mesmo obstáculo falhou 3 vezes.

## O que o arquivo não substitui

| Artefato | Papel |
|---|---|
| `status.md` | índice humano |
| `_run/sdd_state.yaml` / `_run/minispec_state.yaml` | estado de máquina |
| `_run/run-report.md` | relatório do run e débitos |
| `_run/workflow-report.md` | telemetria |

O `status.md` é gerado. Edição manual pode ser sobrescrita no próximo avanço.

Feature legada sem o arquivo não quebra o run: a próxima escrita de progresso cria o arquivo.
