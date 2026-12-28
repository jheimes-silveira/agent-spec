---
name: agent-spec-install
description: Instala ou atualiza o AgentSpec no projeto hospedeiro com wizard em pt-BR. Varre o ambiente, aceita vários hosts, configura especialização de QA, pergunta a documentação de arquitetura, pergunta o gerenciamento de dados sensíveis com environments e compara a tag instalada com as tags disponíveis. User-invocable via /agent-spec-install.
user-invocable: true
argument-hint: "[--hosts cursor,opencode] [--yes]"
---

# /agent-spec-install

Execute o instalador oficial:

```bash
node tools/install/agent-spec-install.mjs
```

Se o command estiver rodando de um clone do AgentSpec, use esse clone como origem. Caso contrário, a origem padrão é `https://github.com/jheimes-silveira/agent-spec`.

O wizard, uma pergunta por vez, em pt-BR:

1. Origem e tag (última tag estável ou `main`).
2. Raiz do projeto hospedeiro.
3. Varredura de IDE, extensões, pastas e CLIs — sem enviar dado para fora da máquina.
4. Destino com multi-select: Claude Code, Cursor, VS Code + OpenCode, Antigravity, OpenCode CLI, outro.
5. Gravação por host, sem sobrescrever a visão do outro ambiente.
6. Recomendação de modelos.
7. Especialização 1.5: frentes e tecnologias em multi-select; um ou mais fixers.
8. Documentação de arquitetura 1.6: habilitada ou desabilitada.
9. Dados sensíveis 1.7: environments ativo ou desativado.
10. Se já houver instalação: compara tags, oferece atualizar, preserva configuração e pergunta só o dado faltante.
11. Checklist final e próximo passo `/agent-spec-pre-refinement`.

Não instala IDE. Não cria executor de implementação sozinho. Não gera HTML da Archify na instalação. Não atualiza a lib sem o usuário escolher a tag.

Reexecução lê `.agent-spec/install.json`.

## Entrada

$ARGUMENTS
