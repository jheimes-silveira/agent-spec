---
id: "agent-spec-install"
title: "agent-spec-install"
---
# agent-spec-install

`Maintenance`
> **Resumo**: Instala ou atualiza o AgentSpec no projeto hospedeiro com wizard em pt-BR. Varre o ambiente, aceita vários hosts, configura a especialização de QA, pergunta a documentação de arquitetura, pergunta o gerenciamento de dados sensíveis com environments e compara a tag instalada com as tags disponíveis.

---

## Quando usar

* Primeira instalação no projeto.
* Atualização quando existir tag nova.
* Reconfigurar hosts, especialização ou documentação de arquitetura.

## Como executar

Copie o texto do [README](../../../README.md#instalar) e cole no chat da IA. A explicação de cada pergunta está em [Perguntas do wizard](../../getting-started/wizard-questions.md).

O instalador por baixo do wizard:

```bash
node tools/install/agent-spec-install.mjs
```

Atalho não interativo:

```bash
node tools/install/agent-spec-install.mjs --hosts cursor,opencode --yes --target .
```

## O que o wizard faz

1. Origem padrão `https://github.com/jheimes-silveira/agent-spec` e tag disponível.
2. Raiz do projeto hospedeiro.
3. Varredura de IDE, extensões, pastas e CLIs.
4. Destino com multi-select.
5. Gravação por host, sem apagar a visão do outro ambiente. No Cursor, agents também vão para `.cursor/agents/` (o `Task` não lê `.agents/agents/`).
6. Recomendação de modelos.
7. Especialização: frentes, tecnologias, ferramentas, fixers, integração e pré-flight.
8. Documentação de arquitetura habilitada ou desabilitada.
9. Dados sensíveis com environments ativo ou desativado.
10. Se já houver instalação: compara tags, preserva configuração e pergunta só o que faltar.
11. Checklist final e próximo passo `/agent-spec-pre-refinement`.

Manifesto: `.agent-spec/install.json`.

Não instala IDE. Não cria o executor de implementação. Não gera HTML da Archify na instalação. Não atualiza a lib sem o usuário escolher a tag.
