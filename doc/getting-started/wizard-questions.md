---
id: "wizard-questions"
title: "Perguntas do wizard de instalação"
sidebar_position: 2
---
# Perguntas do wizard de instalação

O wizard faz uma pergunta por vez, em pt-BR. A varredura do projeto sugere respostas; você confirma ou corrige. Esta página explica **cada pergunta** e **por que ela é feita**.

Para instalar, copie o texto do [README](../../README.md#instalar) e cole no chat da IA.

A varredura em si não é pergunta: o wizard só lista o que encontrou (pastas, CLIs, stack) para pré-marcar as respostas seguintes.

## Instalação nova

### 1. Raiz do projeto hospedeiro

**Pergunta:** `Raiz do projeto hospedeiro [pasta atual]`

**Por quê:** o AgentSpec grava skills, agents, rules e o manifesto `.agent-spec/install.json` no repositório em que você vai desenvolver. A pasta confirmada é o destino de toda a instalação.

### 2. Hosts

**Pergunta:** `Hosts [detectados]`

Multi-select, separado por vírgula ou pelo número da opção:

1. Claude Code
2. Cursor
3. VS Code + OpenCode
4. Antigravity
5. OpenCode (CLI)

**Por quê:** cada host lê skills, agents e rules em pastas diferentes. Marcar mais de um configura cada ambiente e preserva a visão do outro. A varredura só sugere; a escolha final é sua. É preciso marcar pelo menos um host.

### 3. Recomendação de modelos

**Pergunta:** `Confirma a recomendação de modelos? [sim]`

**Por quê:** o framework usa um modelo econômico no caminho comum e um modelo avançado em área crítica ou em nova tentativa. A recomendação muda com o host: `sonnet`/`opus` no Claude Code, `flash`/`pro` no Antigravity, ou o modelo da sessão nos demais. Confirmar grava essa escolha no manifesto. Se o manifesto já tiver a recomendação, o wizard segue sem repetir a pergunta.

## Especialização de QA e correção

Estas perguntas definem o que o projeto **sabe testar**. Na execução do ciclo, o QA ainda pergunta quais ambientes testar naquela rodada.

Se a instalação já tiver especialização completa, a reexecução preserva as respostas e só pergunta de novo o que estiver faltando.

### 4. Frentes de teste

**Pergunta:** `Frentes [sugeridas]` — `mobile`, `web` e/ou `api`. Pode marcar mais de uma.

**Por quê:** o agente de QA é materializado a partir das frentes. Com essa lista, o ciclo de testes sabe se o projeto testa aplicativo, tela ou API.

### 5. Tecnologias

**Pergunta:** `Tecnologias [sugeridas pela varredura]` — multi-select.

**Por quê:** o QA e os desenvolvedores de correção precisam da stack real (Flutter, React, Go, Node.js, Java e outras). A varredura lê `pubspec.yaml`, `package.json`, `go.mod`, `pom.xml` e arquivos parecidos; você corrige se a sugestão estiver incompleta.

### 6. Ferramentas de teste

**Pergunta:** `Ferramentas [sugeridas]` — multi-select.

**Por quê:** o QA executa a suíte com a ferramenta do projeto (`flutter test`, Playwright, `go test`, `npm test`, browser do host). Essa lista diz ao ciclo como validar.

### 7. Quantidade de desenvolvedores de correção

**Pergunta:** `Quantos desenvolvedores de correção? [N]`

**Por quê:** um defeito de front e um de back pedem especialistas diferentes. O número define quantos agentes de correção o wizard vai gravar. O padrão é um fixer por tecnologia marcada.

### 8. Dados de cada fixer

Para cada desenvolvedor de correção, o wizard pergunta cinco coisas:

| Pergunta | Por quê |
|---|---|
| `Nome curto do fixer [sugerido]` | vira o agente `agent-spec-fix-...` no host |
| `Stack desse fixer [sugerida]` | limita a correção à tecnologia daquele especialista |
| `Área (front/back/integração) [sugerida]` | o ciclo escolhe o fixer pela área do defeito |
| `Pastas em que pode editar [.]` | delimita o recorte de código que o fixer pode alterar |
| `Comandos de validação [sugeridos]` | o fixer confere a correção com o comando da stack antes de devolver ao QA |

### 9. Integração front+back

**Pergunta:** `Integração front+back [sugerida ou nenhuma]`

**Por quê:** um defeito que cruza as duas pontas aciona os dois fixers, na ordem da integração. O par define quem é dono do reteste ponta a ponta. Com uma tecnologia só, o padrão é `nenhuma`.

### 10. Pré-flight

**Pergunta:** `Pré-flight [URL local, healthcheck e credencial de teste em arquivo gitignored]`

**Por quê:** o QA só começa quando o ambiente mínimo está no ar. Segredo fica em arquivo local fora do git e não entra no texto do agente. Esta pergunta prepara o ambiente técnico; na execução, o ciclo ainda pergunta quais ambientes testar naquela rodada.

### 11. Confirmação do elenco

**Pergunta:** `Confirma o elenco? [sim]`

**Por quê:** o wizard mostra o QA, os fixers, as frentes, as tecnologias e a integração antes de gravar os agentes. A confirmação fecha a especialização com o elenco visível.

## Documentação de arquitetura

### 12. Habilitada ou desabilitada

**Pergunta:** `Documentação técnica de arquitetura habilitada ou desabilitada? [desabilitada]`

**Por quê:** com habilitada, cada ciclo finalizado atualiza `docs/doc-architecture-technical/` com a Archify. Com desabilitada, o ciclo termina sem gerar essa pasta. Dá para ligar ou desligar depois, na reexecução do wizard.

### 13. Node ausente

Só aparece se você habilitou a documentação de arquitetura e o Node.js não está no PATH.

**Pergunta:** `Manter habilitado mesmo assim? [sim]`

**Por quê:** a Archify usa Node.js. Sem Node, a primeira geração falha até o Node existir. Você pode manter o recurso habilitado e instalar o Node depois, ou desligar o recurso agora.

## Dados sensíveis (environments)

### 14. Ativo ou desativado

**Pergunta:** `Gerenciar dados sensíveis com environments ativo ou desativado? [desativado]`

**Por quê:** com ativo, o AgentSpec guarda credenciais no Cofre de dados sensíveis (environments), no path da rule (padrão: `docs/environments/`). O cofre pode ter N arquivos, um por grupo, e as skills herdam pelo id local. Com desativado, o framework não gerencia esse cofre. Dá para ligar ou desligar depois, a qualquer momento. O wizard não pede senha, token nem chave nesta hora.

## Reexecução (já existe instalação)

O wizard lê `.agent-spec/install.json`, mostra a tag instalada e a tag disponível, e refaz a varredura.

### 15. Atualizar, manter ou cancelar

Só aparece quando existe tag publicada mais nova que a instalada.

**Pergunta:** `Atualizar para a última tag / tag específica / manter / cancelar [manter]`

**Por quê:** o wizard compara a tag instalada com as tags disponíveis e espera a sua escolha. Atualizar troca a lib e preserva hosts, especialização e a pasta de arquitetura. Manter segue na versão atual. Cancelar encerra sem alterar o projeto.

### 16. Tag específica

Só aparece se você escolheu tag específica na pergunta anterior.

**Pergunta:** `Tag [última]`

**Por quê:** permite instalar uma versão publicada que ainda não é a mais nova, quando o projeto precisa de um degrau intermediário.

### 17. Hosts na reexecução

Na reconfiguração ou na atualização, o wizard pergunta de novo:

**Pergunta:** `Hosts [já instalados ou detectados]`

**Por quê:** você pode acrescentar um host novo ou manter os já configurados. Se escolheu só manter a versão atual e os hosts já estão no manifesto, o wizard preserva essa lista.

### 18. Documentação de arquitetura na reexecução

Quando a instalação já tem o flag e você atualiza a lib, o wizard pergunta:

**Pergunta:** `Documentação técnica de arquitetura [habilitada ou desabilitada atual]`

**Por quê:** a escolha da instalação pode mudar. A reexecução mostra o estado atual. Ligar o recurso instala a skill Archify e prepara a pasta. Desligar interrompe as próximas atualizações e deixa a pasta já gerada no projeto.

### 19. Dados sensíveis na reexecução

Quando a instalação já tem o flag e você atualiza a lib, o wizard pergunta:

**Pergunta:** `Dados sensíveis com environments [ativo ou desativado atual]`

**Por quê:** a escolha da instalação pode mudar. Ligar prepara o cofre, o `.gitignore` e a herança. Desligar interrompe a gestão e deixa o cofre já gravado no disco. Na atualização por tag, se o manifesto antigo não tiver o bloco `environments`, esta pergunta entra como dado faltante.

## O que o wizard não pergunta

- Tipo de diagrama, tema ou path da arquitetura: o path é `docs/doc-architecture-technical/`.
- Path do cofre, contas ou chaves: o path padrão é `docs/environments/`; a preferência se altera na rule `shared.environments.path`. O cadastro fica para `/agent-spec-environments`.
- Criação do executor da stack de implementação: se faltar, o checklist aponta o [guia de executor customizado](../customization/custom-executor.md).
- Disparo de `/agent-spec-pre-refinement`: esse é o próximo passo depois da instalação, feito por você.
