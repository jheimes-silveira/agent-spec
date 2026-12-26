---
name: agent-spec-qa-cycle
description: Orquestra o ciclo especializado de QA, correção e reteste até 100% do plano de testes da feature/versão. Antes do QA começar, pergunta ambientes (se houver mais de uma frente) e o modo do bug (só registrar ou corrigir). Retomada automática não pergunta de novo. User-invocable via /agent-spec-qa-cycle.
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

## Relação com o Gate 1

O `agent-spec-qa-validator` continua sendo o Gate 1 das tasks de implementação. Este ciclo fecha o **plano de testes** da feature/versão.

## Início de uma nova execução

Nova execução, inclusive depois de um ciclo já concluído, pergunta de novo. Retomada não entra aqui.

1. Leia o plano em `shared.test_plan.path`. Se não existir, crie um plano mínimo a partir da spec da feature e grave-o.
2. Leia as frentes em `especializacao.frentes`.
3. Se houver **uma** frente, use-a. Se houver duas ou três, pergunte com multi-select: **Quais ambientes testar agora?** As opções são somente as frentes especializadas.
4. Pergunte sempre: **Quando um teste falhar, o que o ciclo deve fazer?**
   - Só registrar o bug na doc
   - Já acionar o agente dev para executar a correção
5. Grave ambientes e modo em `shared.test_status.path` e no plano da rodada. Item de frente não escolhida fica fora do denominador desta execução.
6. Despache o QA especializado (`especializacao.qaAgent`) com ambientes e modo.

## Retomada

Se o ciclo estiver `em-execucao`, **não** pergunte ambientes nem modo. Relê `shared.test_status.path` e o plano e continue do próximo item obrigatório. Se o ciclo antigo ainda tiver a tabela no `status.md` de `docs/specs/`, copie ambientes, modo e próximo item para `shared.test_status.path` e siga.

Pedido de status com ciclo aberto **executa** o próximo item.

## Loop até 100%

- QA executa o próximo item no ambiente escolhido.
- Passou: marca aprovado, atualiza `shared.test_status.path`, próximo item.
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
