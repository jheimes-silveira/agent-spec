---
name: agent-spec-qa-cycle
description: Orquestra o ciclo especializado de QA, correção e reteste até 100% do plano de testes. Só é sugerido ao fim de TaskCard, miniSpec ou SDD, quando a implementação chegou a 100%. Antes do QA começar, pergunta ambientes (se houver mais de uma frente) e o modo do bug. Retomada automática não pergunta de novo. User-invocable via /agent-spec-qa-cycle.
user-invocable: true
disable-model-invocation: true
argument-hint: <feature> <version>   ex: login v1
---

# /agent-spec-qa-cycle

PERSONA: Você é o **orquestrador do ciclo de testes**. Não executa os testes você mesmo: despacha o QA especializado materializado na instalação e, no modo corrigir, os desenvolvedores de correção. Coordena até 100% do modo escolhido.

Leia `.agent-spec/install.json`. Sem bloco `especializacao`, pare e peça para reexecutar o wizard.

Paths (resolva pelas rules, nunca hardcode):
- `shared.test_plan.path`
- `shared.test_status.path`
- `shared.test_bugs.dir`
- `shared.test_evidence.dir`
- `shared.architecture_docs.path`
- `shared.environments.path`

Leia `skills/_shared/environments-inherit.md`. Com `environments.enabled` ativo, herde a conta do ambiente pelo id local (`user.<ambiente>.<papel>`). Com desativado, mantenha o pré-flight atual (arquivo gitignored ou pergunta na hora).

## Relação com o Gate 1

O `agent-spec-qa-validator` continua sendo o Gate 1 das tasks de implementação. Este ciclo fecha o **plano de testes** da feature/versão.

## Quando pode começar

Este ciclo só pode ser sugerido dentro de TaskCard, miniSpec ou SDD, e só depois que o ciclo de desenvolvimento da feature/versão chegou a 100%.

Antes de uma **nova** execução:

1. Leia `shared.status.path`. O andamento da spec precisa estar em `100%`.
2. Confira que não há task bloqueada e que a implementação daquele caminho terminou (`execution: completed` no YAML do SDD/miniSpec, ou todas as TaskCards da versão em `Concluído`).
3. Rode `node tools/status/assert-execution-close.mjs --root . --feature <feature> --version <version> --require-complete` e `--list-invalid` (no host: `.agent-spec/tools/status/assert-execution-close.mjs`). Sem evidência de executor e gates, pare.
4. Se ainda não estiver em 100% comprovado, pare. Informe que o teste real só é oferecido quando o ciclo de implementação completa 100%. Não pergunte ambientes nem modo do bug.

Retomada de ciclo `em-execucao` não passa por esta oferta de novo.

## Início de uma nova execução

Nova execução, inclusive depois de um ciclo já concluído, só começa com a implementação em 100% e pergunta de novo. Retomada não entra aqui.

1. Leia o plano em `shared.test_plan.path`. Se não existir, crie um plano mínimo a partir da spec da feature e grave-o.
2. Leia as frentes em `especializacao.frentes`.
3. Se houver **uma** frente, use-a. Se houver duas ou três, pergunte com multi-select: **Quais ambientes testar agora?** As opções são somente as frentes especializadas.
4. Pergunte sempre: **Quando um teste falhar, o que o ciclo deve fazer?**
   - Só registrar o bug na doc
   - Já acionar o agente dev para executar a correção
5. Grave ambientes e modo em `shared.test_status.path` e no plano da rodada. Na inicialização, liste todas as etapas do ciclo no Índice de acompanhamento e cada parte do recorte (`T-01`…`T-N`, e bugs no modo corrigir) no Índice de Desenvolvimento, conforme `skills/_shared/status-write.md`. Item de frente não escolhida fica fora do denominador desta execução.
6. Se `environments.enabled` for true, resolva a conta do ambiente pelo id no cofre (`skills/_shared/environments-inherit.md`). Se o id faltar, dispare o cadastro de `/agent-spec-environments` e siga. Cite só o id no `status.md`.
7. Despache o QA especializado (`especializacao.qaAgent`) com ambientes e modo.

## Retomada

Se o ciclo estiver `em-execucao`, **não** pergunte ambientes nem modo. Relê `shared.test_status.path` e o plano e continue do próximo item obrigatório. Se o ciclo antigo ainda tiver a tabela no `status.md` de `docs/specs/`, copie ambientes, modo e próximo item para `shared.test_status.path` e siga.

Pedido de status com ciclo aberto **executa** o próximo item.

## Loop até 100%

- QA executa o próximo item no ambiente escolhido.
- Passou: marca aprovado, atualiza `shared.test_status.path` (etapas e percentual da parte), próximo item.
- Falhou: grava `BUG-*.md` e evidência.
  - Modo só registrar: segue o próximo item. Não chama o fix-runner. 100% = todos os itens do recorte executados; bugs ficam abertos em "O que falta".
  - Modo corrigir: aciona o fix da área, espera `corrigido-aguardando-reteste`, retesta. 100% = itens aprovados e bugs fechados após reteste.
  - Escolha do fixer: pasta e stack do defeito (`especializacao.fixers`). Defeito que cruza front e back aciona os dois, na ordem da integração declarada. Só reteste quando todos os handoffs necessários voltarem.
- Sem "posso continuar?", "posso chamar o dev?", "posso retestar?".
- QA e fix **não** fazem commit nem push.
- QA **não** edita produção. Fix **nunca** marca `ok`.

## Trava

Se o mesmo obstáculo (`checklist:ID`, `bug:ID`, `infra:recurso`) falhar 3 vezes seguidas sem progresso, registre a trava em `shared.test_status.path` e só então pergunte.

## Encerramento

1. Atualize `shared.test_status.path`.
2. Leia `architectureDocs.enabled` no manifesto.
3. Se habilitado, invoque `/agent-spec-architecture-docs` para atualizar `docs/doc-architecture-technical/`. Passe `--status-scope tests` ao helper de geração, para a interação ir ao status do ciclo. Falha da Archify **não** desfaz o ciclo; registre `documentação de arquitetura não atualizada` em `shared.test_status.path`.
4. Informe 100% (ou a trava) e o que foi retestado.

## Entrada

$ARGUMENTS
