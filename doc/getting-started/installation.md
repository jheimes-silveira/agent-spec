---
id: "installation"
title: "Instalação"
sidebar_position: 1
---
# Instalação

## Pré-requisitos

* Node.js 18+ (o wizard e a Archify usam Node).
* `git` no projeto (necessário para `base_sha` e diffs).
* Um host suportado: Claude Code, Cursor, VS Code + OpenCode, Antigravity ou OpenCode CLI.
* Projeto com qualquer stack. O framework é agnóstico — o executor de implementação continua sendo registrado por você.

---

## Wizard oficial

Copie o texto do [README](../../README.md#instalar) e cole no chat da IA. Cada pergunta e o porquê dela estão em [Perguntas do wizard](wizard-questions.md).

A IA conduz o instalador:

```bash
node tools/install/agent-spec-install.mjs
```

O wizard:

1. parte do link do projeto (`https://github.com/jheimes-silveira/agent-spec`);
2. varre IDE, extensões, pastas e CLIs;
3. pergunta o destino com multi-select;
4. grava a visão de cada host sem sobrescrever a do outro;
5. recomenda modelos;
6. conduz a especialização de QA e dos desenvolvedores de correção;
7. pergunta se a documentação de arquitetura fica habilitada ou desabilitada;
8. pergunta se o gerenciamento de dados sensíveis com environments fica ativo ou desativado;
9. se já houver instalação, compara a tag instalada com as tags disponíveis.

Atalho não interativo:

```bash
node tools/install/agent-spec-install.mjs --hosts cursor,opencode --yes --target .
```

O manifesto fica em `.agent-spec/install.json`.

---

## Destinos por host

| Ambiente | Destino típico |
|---|---|
| Claude Code | `.claude/skills`, `.claude/agents`, `.claude/rules`, `CLAUDE.md` |
| Cursor | `.agents/skills`, `.agents/rules`, `.agents/agents`, `.cursor/agents`, `AGENTS.md` |
| OpenCode | `.agents/skills`, `.opencode/agents`, `.opencode/commands` |
| Antigravity | `.agents/skills`, `.agents/agents`, `.agents/rules`, `AGENTS.md` |

Skills e rules compartilhadas não divergem entre hosts no mesmo projeto.

---

## Depois de instalar

1. Registre o executor da stack seguindo [Custom Executor](../customization/custom-executor.md), se o wizard avisar que falta.
2. Dispare `/agent-spec-pre-refinement`. Depois, avance a spec com `sim` e `continuar`. Depois do plano aprovado, o run executa as tasks sem nova aprovação.
3. Desde a inicialização, acompanhe `docs/specs/features/{feature}/{version}/status.md`. Quando a implementação chegar a 100%, o run pergunta se deseja um teste real na plataforma escolhida. No ciclo de testes, acompanhe `docs/plan-tests/features/{feature}/{version}/status.md`.

No Cursor, recarregue a janela depois da instalação para o `Task` registrar os subagentes de `.cursor/agents/`. Sem esses arquivos, o run não consegue invocar o executor nem os gates.

A cópia manual para `.claude/` continua possível, mas o caminho documentado é o wizard.

---

## Próximos passos

* [Perguntas do wizard](wizard-questions.md)
* [Quick Start](quick-start.md)
* [Primeira feature completa](first-feature.md)
* [Custom Executor](../customization/custom-executor.md)
