# Oferta do teste real

O ciclo especializado de QA (`/agent-spec-qa-cycle`) só pode ser sugerido dentro de um ciclo de implementação: TaskCard, miniSpec ou SDD.

A oferta só aparece quando **todo** o ciclo de desenvolvimento daquela feature/versão chegou a 100%: todas as tasks concluídas, nenhuma task bloqueada, `shared.status.path` em `100%`.

Nesse momento, depois do relatório final:

1. Informe: `Você completou 100% do ciclo de desenvolvimento.`
2. Pergunte: `Gostaria de um teste real na plataforma escolhida?`
3. Se a resposta for sim, invoque `/agent-spec-qa-cycle` com a feature e a versão.
4. Se a resposta for não, encerre.

Se o ciclo de implementação ainda não chegou a 100%, não sugira o teste real e não dispare `/agent-spec-qa-cycle`.

Retomada de um ciclo de testes já `em-execucao` continua pelo próprio `/agent-spec-qa-cycle`, sem repetir esta oferta.
