---
id: "status"
title: "status.md — índices humanos da feature"
sidebar_position: 3
---
# status.md — índices humanos da feature

Há dois arquivos `status.md`, um para a spec e outro para o ciclo de testes.

## Spec e implementação

Na inicialização do ciclo, o AgentSpec grava:

```text
docs/specs/features/{feature}/{version}/status.md
```

O arquivo nasce no primeiro passo da feature/versão (pré-refinamento, PRD, intent ou TaskCard) e acompanha o processo até o fim.

### Índice de acompanhamento

Além do resumo (`Andamento`, `Última atualização`, `Interação`), a tabela lista **todas as etapas** daquele caminho, cada uma com estado e percentual. Etapa ainda não começada permanece visível em `pendente` / `0%`.

Exemplo no SDD, logo após o PRD:

| Etapa | Estado | Andamento |
|---|---|---|
| PRD | em andamento | 0% |
| Tech spec | pendente | 0% |
| Plano de tasks | pendente | 0% |
| Desenvolvimento | pendente | 0% |

### Índice de Desenvolvimento

A segunda tabela, no mesmo estilo, registra o percentual de cada parte do desenvolvimento: `T1`, `T2`, … `TN`, ou a divisão daquele ciclo (cards do TaskCard, por exemplo). Antes do plano, a linha é `aguardando o plano`. Depois do plano, cada parte mostra `N / D` dos processos daquela task (execução, Gate 1, Gate 2, salvo gate pulado).

O arquivo também mostra:

- andamento geral em percentual e fração, exemplo `92% (11 / 12)`;
- última atualização no formato `YYYY-MM-DD HH:MM` (fuso local);
- interação corrente;
- débitos, só quando existirem;
- o que falta, em índice.

## Ciclo de testes

O ciclo só começa depois que TaskCard, miniSpec ou SDD completa 100% da implementação e o usuário aceita o teste real. Então o AgentSpec grava:

```text
docs/plan-tests/features/{feature}/{version}/status.md
```

Este arquivo usa o mesmo desenho: Índice de acompanhamento com todas as etapas da rodada e Índice de Desenvolvimento com o percentual de cada parte (`T-01`, `T-02`, … e bugs, no modo corrigir). Também mostra ambientes desta execução, modo do bug, próximo item e o que falta. A linha **Trava ativa** só aparece se o mesmo obstáculo falhou 3 vezes.

O arquivo e as pastas usam nome em inglês. O conteúdo permanece em pt-BR.

## O que os arquivos não substituem

| Artefato | Papel |
|---|---|
| `docs/specs/.../status.md` | índice humano da spec e da implementação |
| `docs/plan-tests/.../status.md` | índice humano do ciclo de testes |
| `_run/sdd_state.yaml` / `_run/minispec_state.yaml` | estado de máquina |
| `_run/run-report.md` | relatório do run e débitos |
| `_run/workflow-report.md` | telemetria |

Os dois `status.md` são gerados pelo helper `write-status.mjs`. Edição manual pode ser sobrescrita no próximo avanço. Contrato nas skills: `skills/_shared/status-write.md` e templates em `skills/_shared/status-template.md` / `test-status-template.md`.

Desenvolvimento em 100% só é gravado quando o Índice de Desenvolvimento está fechado e cada task `Concluído` tem evidência em `_run/workflow-report.md`: executor invocado e gates aplicáveis aprovados. Código já presente no working tree, suíte verde ou checklist marcado à mão não fecham a task. O helper chama `assert-execution-close.mjs --require-complete` e recusa a escrita se a evidência faltar. `--init` não zera um `status.md` já existente. O teste real só é oferecido depois desse 100% comprovado.

Feature legada sem o arquivo de specs não quebra o run: a próxima escrita de progresso cria o arquivo.
