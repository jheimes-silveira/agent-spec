# Escrita dos índices `status.md`

Há dois arquivos, com papéis distintos:

| Índice | Path | Quem escreve |
|---|---|---|
| Spec e implementação | `shared.status.path` → `/docs/specs/features/{feature}/{version}/status.md` | skills de geração e `*-run-tasks` / `taskcard-run` |
| Ciclo de testes | `shared.test_status.path` → `/docs/plan-tests/features/{feature}/{version}/status.md` | `/agent-spec-qa-cycle` e o QA runner |

Nunca grave `status.md` dentro de `_run/`. Não misture o andamento do ciclo de testes no `status.md` de `docs/specs/`.

## Status da spec (`shared.status.path`)

### Quando criar

- **Obrigatório na inicialização:** assim que `{feature}/{version}` existir, a skill que abre o ciclo cria `status.md` com todas as etapas daquele caminho e o Índice de Desenvolvimento.
- Pré-refinamento, PRD, intent e TaskCard criam o arquivo no primeiro salvamento. Não espere o plano.
- Ao salvar o plano, o Índice de Desenvolvimento passa a listar cada parte (`T1`, `T2`, … `TN`, ou o ID do card).
- Feature legada sem o arquivo: recrie a partir de `task_plan.md`, tasks, `_run/*_state.yaml` e `_run/run-report.md`. Não aborte o run.

### Formato

Use o template em `skills/_shared/status-template.md`. No clone, o helper `tools/status/write-status.mjs` regrava o arquivo; no host instalado, use `.agent-spec/tools/status/write-status.mjs`. O helper, sem `--scope` ou com `--scope specs`, grava este arquivo.

O arquivo tem três blocos, nesta ordem:

1. **Índice de acompanhamento** — resumo (`Andamento`, `Última atualização`, `Interação`) e a tabela de **todas as etapas** do ciclo, cada uma com estado e percentual.
2. **Índice de Desenvolvimento** — mesma ideia de tabela, com o percentual de cada parte do desenvolvimento (`T1`, `T2`, … `TN`, ou a divisão daquele ciclo) e o total.
3. **O que falta** — checklist do pendente agora.

Regras de preenchimento:

- Andamento: `round(100 * numerador / denominador)` e fração `N / D`.
- Última atualização: `YYYY-MM-DD HH:MM` no fuso local.
- Interação: passo corrente.
- Linha **Débitos** só se `_run/run-report.md` tiver débito anotado.
- Etapa ainda não começada permanece na tabela, com estado `pendente` e `0%`.
- Item concluído sai de **O que falta**. A etapa concluída permanece no índice, em `100%`.
- Se o arquivo não puder ser gravado, reporte a falha. Não finja sucesso. O resume continua em `_run/`.

### Etapas do Índice de acompanhamento

Liste, desde a inicialização, as etapas canônicas do caminho. Opcionais entram quando forem iniciados ou marcados como obrigatórios.

**TaskCard:** TaskCard; Desenvolvimento. Pré-refinamento entra se tiver sido iniciado.

**miniSpec:** Intent; Scope; Plano de tasks; Desenvolvimento. Pré-refinamento, tech alignment, design e challenge-spec entram se iniciados.

**SDD:** PRD; Tech spec; Plano de tasks; Desenvolvimento. Pré-refinamento, tech alignment, design e challenge-spec entram se iniciados.

Estado da etapa: `pendente`, `em andamento` ou `concluído`. Percentual da etapa de spec: `0%` até concluir, `100%` quando aprovada ou gerada conforme o denominador. A etapa **Desenvolvimento** usa o percentual do Índice de Desenvolvimento.

### Índice de Desenvolvimento

Cada parte tem os processos daquela divisão:

- Task com Gate 1 e Gate 2: execução, Gate 1, Gate 2 (`3` processos).
- `gates: [qa]`: execução e Gate 1 (`2`).
- `gates: none`: só execução (`1`).

Antes do plano existir, o índice tem uma linha `aguardando o plano` em `0%`. Depois do plano, uma linha por `T1`…`TN` (ou por card, no TaskCard com vários cards) e a linha **Total**.

No meio do run, a coluna **Etapa corrente** registra o passo daquela parte: `pendente`, `Executando T3`, `Gate 1`, `loop de correção`, `Gate 2`, `bloqueada`, `concluída`.

### Denominador do andamento geral

**TaskCard com 1 card:** TaskCard gerada; execução; Gate 1; Gate 2. Se `gates: none`, Gate 2 sai do denominador.

**miniSpec:** intent aprovado; scope aprovado; plano gerado; por task: execução + Gate 1 + Gate 2.

**SDD:** PRD aprovado; tech spec aprovada; plano gerado; por task: execução + Gate 1 + Gate 2.

Opcionais (pré-refinamento, tech alignment, design, challenge-spec) entram só se iniciados ou obrigatórios naquela feature.

Na inicialização, o denominador já inclui as etapas canônicas conhecidas daquele caminho. Enquanto o plano não existe, o desenvolvimento ainda não soma `T1`…`TN`. Quando o plano nasce, o denominador fica estável. Task nova no meio do run sobe o denominador e recalcula o percentual.

### Transições do run

| Evento | Interação | Andamento |
|---|---|---|
| Início da task | `Executando T3` | numerador igual; T3 passa a `em andamento` no Índice de Desenvolvimento |
| Gate 1 aprovado | `Gate 1 da T3 aprovado` | +1 no geral e na T3 |
| Gate 1 rejeitado | `Loop de correção da T3 (tentativa N)` | numerador igual |
| Gate 2 aprovado | `T3 concluída` | +1; T3 vai a `100%` |
| Task bloqueada | `T3 bloqueada após 3 tentativas` | numerador igual |
| Débito baixo anotado | interação da task | linha Débitos aparece |
| Run concluído | `versão concluída` | 100% se nada faltar |
| Fim do run com 1.6 | `documentação de arquitetura atualizada` ou a falha | numerador igual |

Reescreva o arquivo inteiro. Não appende histórico. Histórico continua em `_run/workflow-report.md`.

Não edite `status.md` à mão. Use o helper. `--init` só cria o arquivo na primeira escrita; se `status.md` já existe, etapas e partes são preservadas. Andamento `100%` só é gravado se o Índice de Desenvolvimento estiver fechado e `assert-execution-close.mjs --require-complete` confirmar, para cada task `Concluído`, as linhas `[T{N}] executor invocado`, Gate 1 e Gate 2 aplicáveis. Sem essa evidência o helper recusa a escrita. Código já presente no working tree não fecha task. Contrato: `skills/_shared/execution-close-guard.md`.

Helper na inicialização do SDD:

```text
node tools/status/write-status.mjs --root . --feature login --version v1 --init --cycle sdd --done 0 --total 3 --interaction "aguardando aprovação do PRD" --missing "Aprovar PRD|Gerar tech spec|Gerar plano de tasks"
```

Helper depois do plano, com as partes:

```text
node tools/status/write-status.mjs --root . --feature login --version v1 --cycle sdd --done 3 --total 12 --interaction "aguardando início do run" --parts "T1:0:3:pendente|T2:0:3:pendente|T3:0:3:pendente" --missing "Executar T1|Gate 1 da T1|Gate 2 da T1"
```

## Status do ciclo de testes (`shared.test_status.path`)

Nasce no início de `/agent-spec-qa-cycle`. Use o template `skills/_shared/test-status-template.md`. O helper com `--scope tests` grava este arquivo.

Na inicialização do ciclo:

- **Índice de acompanhamento** lista todas as etapas daquela rodada: plano de testes, execução e conclusão; no modo `corrigir`, também correção e reteste.
- **Índice de Desenvolvimento** lista cada parte do recorte (`T-01`, `T-02`, …) e, no modo `corrigir`, cada bug aberto.

Demais regras:

- Andamento próprio do plano de testes, com denominador do recorte da rodada.
- Ambientes desta execução e modo do bug.
- Próximo item obrigatório.
- **O que falta** lista itens e bugs abertos do ciclo.
- A linha **Trava ativa** só entra se o mesmo obstáculo falhou 3 vezes.
- Fim do ciclo com 1.6: a interação registra `documentação de arquitetura atualizada` ou a falha.

Retomada lê este arquivo e o plano em `shared.test_plan.path`. Se o ciclo antigo ainda tiver a tabela no `status.md` de `docs/specs/`, copie ambientes, modo e próximo item para o arquivo de `docs/plan-tests/` e siga.
