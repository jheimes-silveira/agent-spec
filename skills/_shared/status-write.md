# Escrita do `status.md`

Resolva o path por `shared.status.path`. Nunca grave `status.md` dentro de `_run/`.

## Quando criar

- Mínimo: ao salvar o plano (TaskCard gerada, `task_plan.md` do miniSpec ou do SDD).
- Desejável: criar cedo se a pasta `{feature}/{version}` já existir.
- Feature legada sem o arquivo: recrie a partir de `task_plan.md`, tasks, `_run/*_state.yaml` e `_run/run-report.md`. Não aborte o run.

## Formato

Use o template em `skills/_shared/status-template.md`. No clone, o helper `tools/status/write-status.mjs` regrava o arquivo; no host instalado, use `.agent-spec/tools/status/write-status.mjs`.

- Andamento: `round(100 * numerador / denominador)` e fração `N / D`.
- Última atualização: `YYYY-MM-DD HH:MM` no fuso local.
- Interação: passo corrente.
- Linha **Débitos** só se `_run/run-report.md` tiver débito anotado.
- **O que falta**: checklist do pendente agora. Item concluído sai da lista.
- Ciclo 1.5: tabela própria, com denominador separado. A linha **Trava ativa** só entra se o mesmo obstáculo falhou 3 vezes. Preserve a tabela do ciclo ao reescrever o andamento das tasks, salvo se o ciclo tiver encerrado.
- Se o arquivo não puder ser gravado, reporte a falha. Não finja sucesso. O resume continua em `_run/`.

## Denominador

**TaskCard com 1 card:** TaskCard gerada; execução; Gate 1; Gate 2. Se `gates: none`, Gate 2 sai do denominador.

**miniSpec:** intent aprovado; scope aprovado; plano gerado; por task: execução + Gate 1 + Gate 2.

**SDD:** PRD aprovado; tech spec aprovada; plano gerado; por task: execução + Gate 1 + Gate 2.

Opcionais (pré-refinamento, tech alignment, design, challenge-spec) entram só se iniciados ou obrigatórios naquela feature.

Quando o plano nasce, o denominador fica estável. Task nova no meio do run sobe o denominador e recalcula o percentual.

## Transições do run

| Evento | Interação | Andamento |
|---|---|---|
| Início da task | `Executando T3` | numerador igual |
| Gate 1 aprovado | `Gate 1 da T3 aprovado` | +1 |
| Gate 1 rejeitado | `Loop de correção da T3 (tentativa N)` | numerador igual |
| Gate 2 aprovado | `T3 concluída` | +1 |
| Task bloqueada | `T3 bloqueada após 3 tentativas` | numerador igual |
| Débito baixo anotado | interação da task | linha Débitos aparece |
| Run concluído | `versão concluída` | 100% se nada faltar |
| Ciclo 1.5 | tabela Ciclo de testes | denominador próprio |
| Fim do ciclo com 1.6 | `documentação de arquitetura atualizada` ou a falha | numerador igual |

Reescreva o arquivo inteiro. Não appende histórico. Histórico continua em `_run/workflow-report.md`.
