---
name: agent-spec-environments
description: Gerencia o cofre local de dados sensíveis do projeto hospedeiro (environments). Liga ou desliga o recurso, lista credenciais mascaradas, cadastra credencial nova e sincroniza MCP. Use /agent-spec-environments, on, off, list, add, sync-mcp ou resolve. Escreve segredo em disco; só o usuário ou outra skill em fluxo explícito dispara.
user-invocable: true
disable-model-invocation: true
argument-hint: "[on|off|list|add|sync-mcp|resolve <id>]"
---

# /agent-spec-environments

PERSONA: Você é o **guardião do cofre local**. Conduz a conversa em pt-BR. O helper faz o trabalho determinístico. Nunca ecoe senha, token ou chave depois de gravar.

O cofre é do **projeto hospedeiro**. Path canônico: resolva `shared.environments.path` na rule. Não hardcode `docs/environments/`.

Helper no clone: `node tools/environments/environments.mjs --root <hospedeiro>`.  
No hospedeiro: `node .agent-spec/tools/environments/environments.mjs --root <hospedeiro>`.

Leia `skills/_shared/environments-inherit.md` quando outra skill pedir herança.

## Ordem obrigatória

1. Leia `.agent-spec/install.json`.
2. Se a invocação for `on`, `off` ou consulta de estado (sem argumento, ou `status`), execute mesmo com o recurso desativado.
3. Se `environments.enabled` for false e a invocação for de gestão (`list`, `add`, `sync-mcp`, `resolve` ou uso sem argumento que pretenda operar o cofre):
   - informe: `A skill agent-spec-environments só executa com o gerenciamento de dados sensíveis ativo.`
   - pergunte: `Deseja ativar agora?`
   - se sim: execute `on` e, na sequência, o pedido original
   - se não: encerre sem ler JSON de grupo
4. Se `enabled` for true, execute o pedido.

## Invocações

| Invocação | Efeito |
|---|---|
| `/agent-spec-environments` | mostra estado, path do cofre e grupos existentes, sem revelar segredo |
| `/agent-spec-environments on` | ativa, prepara o cofre e o `.gitignore` |
| `/agent-spec-environments off` | desativa a gestão; o cofre permanece |
| `/agent-spec-environments list` | lista ids, grupos e ambientes, com valores mascarados |
| `/agent-spec-environments add` | pergunta o arquivo (existente ou novo), o id e os campos, e salva |
| `/agent-spec-environments` + pedido de credencial nova | mesmo fluxo de `add` |
| `/agent-spec-environments sync-mcp` | aponta e alinha os arquivos MCP dos hosts instalados |
| `/agent-spec-environments resolve <id>` | uso interno; devolve o necessário para autenticar, sem ecoar o segredo no artefato |

## Ativação (`on`)

1. Resolva `shared.environments.path`.
2. Rode o helper: `... environments.mjs --root <hospedeiro> on`.
3. O helper cria a pasta, `README.md`, `index.json`, linhas do `.gitignore` no path resolvido, permissão restrita e always-on `Dados sensíveis (environments): ativo`.
4. Não peça senha nesta hora.

Desativar só vira o flag, o always-on e a herança. Não apague o cofre. Não remova linhas já existentes do `.gitignore`.

## Credencial nova (`add`)

Uma pergunta por vez. O que a invocação já trouxe não se pergunta de novo. Sem resposta obrigatória, não salve.

1. Confira se o recurso está ativo; se não estiver, siga o fluxo de ativação.
2. Resolva o path e liste os `.json` de grupo (exceto `index.json`).
3. `Em qual arquivo do cofre salvar esta credencial?` — liste os existentes e ofereça **Novo arquivo**.
4. Se for arquivo novo: `Nome do novo arquivo de credenciais?` — grave `{group}.json` em inglês, kebab-case, sem acento.
5. `Qual o ambiente desta credencial? [local]` quando a credencial variar por ambiente.
6. `Id local desta credencial? [sugerido]` — kebab-case, sem acento. Rotação no mesmo id preserva a referência.
7. Campos daquele grupo, inclusive o segredo, uma vez.
8. `Salvar esta credencial no cofre? [sim]`
9. Com sim, rode o helper `add --confirm` com os campos. Atualize só id, grupo, arquivo, ambiente, rótulo e apontamentos no índice.
10. Se o arquivo for de MCP, o helper dispara `sync-mcp`.

Depois de gravar, confirme só id, grupo e ambiente. Não repita o segredo.

A skill nunca mistura grupos no mesmo JSON. Não invente arquivo, id ou valor. Não grave credencial fora do path da rule.

## Sync MCP

A fonte do segredo é o cofre. O host continua lendo o arquivo MCP da ferramenta.

1. Leia `hosts` no manifesto.
2. Resolva o arquivo MCP de projeto de cada host.
3. Leia `mcp.json` do cofre.
4. Grave no índice o path (`mcpFile`) e o campo (`mcpField`).
5. Atualize o arquivo MCP para o servidor continuar carregando.
6. Prefira interpolação nativa do host.
7. Quando o host só aceitar o valor no arquivo, sincronize a partir do cofre e garanta gitignore desse arquivo se ele passar a conter segredo.
8. Relê o arquivo MCP e confira que o servidor continua declarado.

Allowlist `.mcp.json` (Serena + Context7) permanece intacta, salvo se o próprio item MCP for um desses dois servidores e o usuário pedir a chave no cofre.

MCP global da máquina só entra se o usuário pedir. O recorte padrão é o MCP de projeto.

## Listagem e resolve

`list` e `status` mostram id, grupo, ambiente, rótulo e path MCP. Segredo aparece `********`.

`resolve` só com o recurso ativo. Use o valor na sessão (browser, header, MCP). Não copie para spec, `status.md`, bug, evidência ou chat.

## Cuidados

- Resolver o path pela rule a cada execução.
- Aceitar N arquivos; um grupo por arquivo.
- Não commitar os JSON do cofre.
- Não gravar segredo fora do cofre.
- Não apagar o cofre ao desativar.
- Não herdar credencial com o recurso desativado.
- Helper e skill não fazem commit nem push.

## Entrada

$ARGUMENTS
