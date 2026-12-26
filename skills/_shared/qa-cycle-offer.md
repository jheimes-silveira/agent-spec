# Oferta do teste real

O ciclo especializado de QA (`/agent-spec-qa-cycle`) só pode ser sugerido dentro de um ciclo de implementação: TaskCard, miniSpec ou SDD.

A oferta só aparece quando **todo** o ciclo de desenvolvimento daquela feature/versão chegou a 100%: todas as tasks concluídas, nenhuma task bloqueada, `shared.status.path` em `100%`, e `assert-execution-close.mjs --require-complete` passou (executor invocado e gates aplicáveis registrados em `_run/workflow-report.md`). Rode também `--list-invalid`. Se qualquer task `Concluído` não tiver evidência válida, o ciclo **não** está em 100%.

Nesse momento, depois do relatório final, use exatamente estas frases:

1. Informe: `Você completou 100% do ciclo de desenvolvimento.`
2. Pergunte: `Gostaria de um teste real na plataforma escolhida?`
3. Se a resposta for sim, invoque `/agent-spec-qa-cycle` com a feature e a versão.
4. Se a resposta for não, encerre.

Se o ciclo de implementação ainda não chegou a 100% comprovado, não sugira o teste real e não dispare `/agent-spec-qa-cycle`. Não parafraseie a oferta. Não ofereça commit, suíte verde ou “código já existia” no lugar da implementação. A oferta não entra na geração da spec, no meio do run, nem depois de uma task isolada.

Retomada de um ciclo de testes já `em-execucao` continua pelo próprio `/agent-spec-qa-cycle`, sem repetir esta oferta.
