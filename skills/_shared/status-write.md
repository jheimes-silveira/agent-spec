# Escrita dos índices `status.md`

Há dois arquivos, com papéis distintos:

| Índice | Path | Quem escreve |
|---|---|---|
| Spec e implementação | `shared.status.path` → `/docs/specs/features/{feature}/{version}/status.md` | skills de geração e `*-run-tasks` / `taskcard-run` |
| Ciclo de testes | `shared.test_status.path` → `/docs/plan-tests/features/{feature}/{version}/status.md` | `/agent-spec-qa-cycle` e o QA runner |

Nunca grave `status.md` dentro de `_run/`. Não misture o andamento do ciclo de testes no `status.md` de `docs/specs/`.

## Status da spec (`shared.status.path`)

### Quando criar

- Mínimo: ao salvar o plano (TaskCard gerada, `task_plan.md` do miniSpec ou do SDD).
- Desejável: criar cedo se a pasta `{feature}/{version}` já existir.
- Feature legada sem o arquivo: recrie a partir de `task_plan.md`, tasks, `_run/*_state.yaml` e `_run/run-report.md`. Não aborte o run.

### Formato

Use o template em `skills/_shared/status-template.md`. No clone, o helper `tools/status/write-status.mjs` regrava o arquivo; no host instalado, use `.agent-spec/tools/status/write-status.mjs`. O helper, sem `--scope` ou com `--scope specs`, grava este arquivo.

- Andamento: `round(100 * numerador / denominador)` e fração `N / D`.
- Última atualização: `YYYY-MM-DD HH:MM` no fuso local.
- Interação: passo corrente.
- Linha **Débitos** só se `_run/run-report.md` tiver débito anotado.
- **O que falta**: checklist do pendente agora. Item concluído sai da lista.
- Se o arquivo não puder ser gravado, reporte a falha. Não finja sucesso. O resume continua em `_run/`.

### Denominador

**TaskCard com 1 card:** TaskCard gerada; execução; Gate 1; Gate 2. Se `gates: none`, Gate 2 sai do denominador.

**miniSpec:** intent aprovado; scope aprovado; plano gerado; por task: execução + Gate 1 + Gate 2.

**SDD:** PRD aprovado; tech spec aprovada; plano gerado; por task: execução + Gate 1 + Gate 2.

Opcionais (pré-refinamento, tech alignment, design, challenge-spec) entram só se iniciados ou obrigatórios naquela feature.

Quando o plano nasce, o denominador fica estável. Task nova no meio do run sobe o denominador e recalcula o percentual.

### Transições do run

| Evento | Interação | Andamento |
|---|---|---|
| Início da task | `Executando T3` | numerador igual |
| Gate 1 aprovado | `Gate 1 da T3 aprovado` | +1 |
| Gate 1 rejeitado | `Loop de correção da T3 (tentativa N)` | numerador igual |
| Gate 2 aprovado | `T3 concluída` | +1 |
| Task bloqueada | `T3 bloqueada após 3 tentativas` | numerador igual |
| Débito baixo anotado | interação da task | linha Débitos aparece |
| Run concluído | `versão concluída` | 100% se nada faltar |
| Fim do run com 1.6 | `documentação de arquitetura atualizada` ou a falha | numerador igual |

Reescreva o arquivo inteiro. Não appende histórico. Histórico continua em `_run/workflow-report.md`.

## Status do ciclo de testes (`shared.test_status.path`)

Nasce no início de `/agent-spec-qa-cycle`. Use o template `skills/_shared/test-status-template.md`. O helper com `--scope tests` grava este arquivo.

- Andamento próprio do plano de testes, com denominador do recorte da rodada.
- Ambientes desta execução e modo do bug.
- Próximo item obrigatório.
- **O que falta** lista itens e bugs abertos do ciclo.
- A linha **Trava ativa** só entra se o mesmo obstáculo falhou 3 vezes.
- Fim do ciclo com 1.6: a interação registra `documentação de arquitetura atualizada` ou a falha.

Retomada lê este arquivo e o plano em `shared.test_plan.path`. Se o ciclo antigo ainda tiver a tabela no `status.md` de `docs/specs/`, copie ambientes, modo e próximo item para o arquivo de `docs/plan-tests/` e siga.
