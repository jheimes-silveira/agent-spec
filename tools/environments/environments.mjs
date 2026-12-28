#!/usr/bin/env node
/**
 * Cofre local de dados sensíveis do AgentSpec (environments).
 * Uso:
 *   node tools/environments/environments.mjs --root <projeto> <comando> [opções]
 *
 * Comandos: status | on | off | list | groups | add | sync-mcp | resolve | export-env
 * O path do cofre sai da rule shared.environments.path. Sem hardcode no fluxo.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";

const SECRET_KEYS = /^(password|secret|token|api[_-]?key|key|value|client[_-]?secret|access[_-]?token|refresh[_-]?token)$/i;
const SUGGESTED_GROUPS = ["users", "mcp", "api-keys"];
const FRAMEWORK_MCP = new Set(["serena", "context7"]);

function arg(name, fallback = null) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}

function hasFlag(name) {
  return process.argv.includes(name);
}

function collectRepeated(name) {
  const out = [];
  for (let i = 0; i < process.argv.length; i++) {
    if (process.argv[i] === name && process.argv[i + 1]) out.push(process.argv[++i]);
  }
  return out;
}

function exists(p) {
  try { fs.accessSync(p); return true; } catch { return false; }
}

function read(p) {
  return exists(p) ? fs.readFileSync(p, "utf8") : "";
}

function writeJson(file, data) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, JSON.stringify(data, null, 2) + "\n");
}

function fail(message, code = 1) {
  console.error(message);
  process.exit(code);
}

function positionalCommand() {
  const skip = new Set(["--root", "--id", "--group", "--file", "--environment", "--label", "--json", "--field", "--rule"]);
  const args = process.argv.slice(2);
  for (let i = 0; i < args.length; i++) {
    if (skip.has(args[i])) { i++; continue; }
    if (args[i].startsWith("--")) continue;
    return args[i];
  }
  return "status";
}

function findRuleFile(root) {
  const explicit = arg("--rule");
  if (explicit) return path.resolve(explicit);
  const candidates = [
    path.join(root, ".agents/rules/agent-spec-workflow-rules.md"),
    path.join(root, ".claude/rules/agent-spec-workflow-rules.md"),
    path.join(root, "rules/agent-spec-workflow-rules.md"),
  ];
  return candidates.find((file) => exists(file)) || null;
}

function parseRulePath(ruleText, key) {
  const re = new RegExp(`\\*\\*${key.replaceAll(".", "\\.")}\\*\\*:\\s*\`([^\`]+)\``);
  const match = String(ruleText || "").match(re);
  return match ? match[1].trim() : null;
}

function normalizeVaultRel(raw) {
  let value = String(raw || "").trim().replaceAll("\\", "/");
  value = value.replace(/^\/+/, "").replace(/\/+$/, "");
  return value;
}

function resolveVault(root) {
  const ruleFile = findRuleFile(root);
  if (!ruleFile) fail("Rule agent-spec-workflow-rules.md não encontrada. O path do cofre sai de shared.environments.path.");
  const text = read(ruleFile);
  const raw = parseRulePath(text, "shared.environments.path");
  if (!raw) fail("A rule não declara shared.environments.path.");
  const rel = normalizeVaultRel(raw);
  if (!rel) fail("shared.environments.path está vazio.");
  return {
    ruleFile,
    rel,
    abs: path.join(root, rel),
    indexRel: normalizeVaultRel(parseRulePath(text, "shared.environments.index") || `${rel}/index.json`),
    filePattern: parseRulePath(text, "shared.environments.file_pattern") || `/${rel}/{group}.json`,
  };
}

function loadManifest(root) {
  const manifestPath = path.join(root, ".agent-spec/install.json");
  if (!exists(manifestPath)) fail("Manifesto .agent-spec/install.json não encontrado.");
  return { manifestPath, manifest: JSON.parse(fs.readFileSync(manifestPath, "utf8")) };
}

function saveManifest(manifestPath, manifest) {
  fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
}

function environmentsBlock(manifest, vaultRel, enabled) {
  return {
    ...(manifest.environments || {}),
    enabled: enabled === true,
    vaultPath: `${vaultRel}/`,
    inheritCredentials: enabled === true,
  };
}

function isEnabled(manifest) {
  return manifest?.environments?.enabled === true;
}

function updateAlwaysOn(root, enabled) {
  const label = enabled ? "ativo" : "desativado";
  for (const file of ["AGENTS.md", "CLAUDE.md", "GEMINI.md"]) {
    const abs = path.join(root, file);
    if (!exists(abs)) continue;
    const current = fs.readFileSync(abs, "utf8");
    if (/Dados sensíveis \(environments\):/.test(current)) {
      fs.writeFileSync(abs, current.replace(/Dados sensíveis \(environments\): .*/g, `Dados sensíveis (environments): ${label}`));
      continue;
    }
    if (current.includes("<!-- AGENT-SPEC:END -->")) {
      fs.writeFileSync(
        abs,
        current.replace("<!-- AGENT-SPEC:END -->", `Dados sensíveis (environments): ${label}\n<!-- AGENT-SPEC:END -->`),
      );
    }
  }
}

function gitignoreLines(vaultRel) {
  return [
    "# Cofre local de dados sensíveis do AgentSpec",
    `${vaultRel}/*.json`,
    `${vaultRel}/**/*.json`,
  ];
}

function ensureGitignore(root, lines) {
  const file = path.join(root, ".gitignore");
  const current = exists(file) ? fs.readFileSync(file, "utf8") : "";
  const missing = lines.filter((line) => !current.split(/\r?\n/).includes(line));
  if (!missing.length) return;
  const prefix = current && !current.endsWith("\n") ? "\n" : "";
  const block = `${prefix}${current && !current.endsWith("\n\n") ? "\n" : ""}${missing.join("\n")}\n`;
  fs.writeFileSync(file, current + block);
}

function restrictPath(target, isDir) {
  if (!exists(target)) return;
  if (process.platform === "win32") {
    const user = process.env.USERNAME || process.env.USER || os.userInfo().username;
    const grant = isDir ? `${user}:(OI)(CI)F` : `${user}:F`;
    spawnSync("icacls", [target, "/inheritance:r", "/grant:r", grant], { encoding: "utf8" });
    return;
  }
  fs.chmodSync(target, isDir ? 0o700 : 0o600);
}

function vaultReadme() {
  return `# Cofre de dados sensíveis (environments)

Esta pasta guarda as credenciais locais do projeto. Os arquivos JSON **não entram no git**.

- \`index.json\` lista ids, grupos, ambientes e apontamentos. Não guarda senha, token nem chave.
- Cada grupo vive em um arquivo \`{group}.json\`. O cofre aceita N arquivos.
- Specs, \`status.md\`, always-on e o chat citam só o **id local**.

Para cadastrar ou rotacionar uma credencial, use \`/agent-spec-environments\`.
`;
}

function emptyIndex(vaultRel) {
  return { version: 1, vaultPath: `${vaultRel}/`, groups: {}, refs: [], mcpScan: [] };
}

function loadIndex(vault) {
  const file = path.join(vault.abs, "index.json");
  if (!exists(file)) return emptyIndex(vault.rel);
  try {
    const data = JSON.parse(fs.readFileSync(file, "utf8"));
    data.groups = data.groups || {};
    data.refs = data.refs || [];
    data.mcpScan = data.mcpScan || [];
    return data;
  } catch {
    return emptyIndex(vault.rel);
  }
}

function saveIndex(vault, index) {
  const file = path.join(vault.abs, "index.json");
  writeJson(file, index);
  restrictPath(file, false);
}

function listGroupFiles(vault) {
  if (!exists(vault.abs)) return [];
  return fs.readdirSync(vault.abs)
    .filter((name) => name.endsWith(".json") && name !== "index.json")
    .sort();
}

function groupNameFromFile(file) {
  return String(file || "").replace(/\.json$/i, "");
}

function sanitizeGroup(name) {
  return String(name || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

function loadGroup(vault, group) {
  const file = path.join(vault.abs, `${group}.json`);
  if (!exists(file)) return { group, items: [] };
  const data = JSON.parse(fs.readFileSync(file, "utf8"));
  data.group = data.group || group;
  data.items = Array.isArray(data.items) ? data.items : [];
  return data;
}

function saveGroup(vault, group, data) {
  const file = path.join(vault.abs, `${group}.json`);
  writeJson(file, data);
  restrictPath(file, false);
}

function maskValue(value) {
  if (value == null || value === "") return "";
  return "********";
}

function maskItem(item) {
  const out = { ...item };
  for (const [key, value] of Object.entries(out)) {
    if (SECRET_KEYS.test(key) && value) out[key] = maskValue(value);
  }
  return out;
}

function isNetworkPath(abs) {
  return abs.startsWith("\\\\") || abs.startsWith("//");
}

function mcpFilesForHosts(root, hosts) {
  const files = [];
  const add = (host, rel) => {
    files.push({ host, file: rel.replaceAll("\\", "/") });
  };
  for (const host of hosts || []) {
    if (host === "cursor") add("cursor", ".cursor/mcp.json");
    if (host === "opencode" || host === "vscode-opencode") add("opencode", "opencode.jsonc");
    if (host === "claude") {
      add("claude", ".claude/settings.local.json");
      add("claude-allowlist", ".mcp.json");
    }
    if (host === "antigravity") {
      const candidates = [".agents/mcp.json", ".gemini/settings.json", "mcp.json"];
      const found = candidates.find((rel) => exists(path.join(root, rel)));
      add("antigravity", found || ".agents/mcp.json");
    }
  }
  return files;
}

function parseJsonc(text) {
  const stripped = String(text || "")
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/^\s*\/\/.*$/gm, "");
  return JSON.parse(stripped || "{}");
}

function readMcpFile(abs) {
  if (!exists(abs)) return {};
  const text = fs.readFileSync(abs, "utf8");
  try {
    return abs.endsWith(".jsonc") ? parseJsonc(text) : JSON.parse(text);
  } catch {
    try { return parseJsonc(text); } catch { return {}; }
  }
}

function mcpServersOf(data, host) {
  if (host === "opencode") return data.mcp?.servers || data.mcpServers || {};
  return data.mcpServers || data.mcp?.servers || {};
}

function writeMcpServers(abs, host, data, servers) {
  const next = { ...data };
  if (host === "opencode") {
    next.mcp = { ...(next.mcp || {}), servers };
  } else {
    next.mcpServers = servers;
  }
  fs.mkdirSync(path.dirname(abs), { recursive: true });
  fs.writeFileSync(abs, JSON.stringify(next, null, 2) + "\n");
}

function envVarName(id) {
  return `AGENT_SPEC_${String(id).toUpperCase().replace(/[^A-Z0-9]+/g, "_")}`;
}

function interpolation(host, envName) {
  if (host === "opencode") return `{env:${envName}}`;
  return `\${env:${envName}}`;
}

function ensureServerShape(existing, item) {
  const server = { ...(existing || {}) };
  if (!server.command && item.command) server.command = item.command;
  if (!server.args && item.args) server.args = item.args;
  server.env = { ...(server.env || {}) };
  return server;
}

function scanMcp(root, manifest, vault, index) {
  const scan = mcpFilesForHosts(root, manifest.hosts || []);
  index.mcpScan = scan;
  saveIndex(vault, index);
  return scan;
}

function prepareVault(root, vault) {
  if (isNetworkPath(vault.abs) && !hasFlag("--allow-network")) {
    fail("O cofre aponta para pasta de rede. Confirme com --allow-network.");
  }
  fs.mkdirSync(vault.abs, { recursive: true });
  restrictPath(vault.abs, true);
  const readme = path.join(vault.abs, "README.md");
  if (!exists(readme)) fs.writeFileSync(readme, vaultReadme());
  const index = loadIndex(vault);
  index.vaultPath = `${vault.rel}/`;
  saveIndex(vault, index);
  ensureGitignore(root, gitignoreLines(vault.rel));
  for (const name of listGroupFiles(vault)) restrictPath(path.join(vault.abs, name), false);
  return index;
}

function requireEnabled(manifest, command) {
  if (["on", "off", "status"].includes(command)) return;
  if (!isEnabled(manifest)) {
    fail("A skill agent-spec-environments só executa com o gerenciamento de dados sensíveis ativo.");
  }
}

function cmdStatus(root) {
  const { manifest } = loadManifest(root);
  const vault = resolveVault(root);
  const enabled = isEnabled(manifest);
  console.log(`estado: ${enabled ? "ativo" : "desativado"}`);
  console.log(`cofre: ${vault.rel}/`);
  if (!enabled) {
    console.log("grupos: gestão bloqueada enquanto o recurso estiver desativado");
    return;
  }
  const files = listGroupFiles(vault);
  console.log(`arquivos: ${files.length}`);
  for (const file of files) console.log(`- ${file}`);
}

function cmdOn(root) {
  const { manifestPath, manifest } = loadManifest(root);
  const vault = resolveVault(root);
  const index = prepareVault(root, vault);
  manifest.environments = environmentsBlock(manifest, vault.rel, true);
  saveManifest(manifestPath, manifest);
  updateAlwaysOn(root, true);
  scanMcp(root, manifest, vault, index);
  console.log("estado: ativo");
  console.log(`cofre: ${vault.rel}/`);
}

function cmdOff(root) {
  const { manifestPath, manifest } = loadManifest(root);
  const vault = resolveVault(root);
  manifest.environments = environmentsBlock(manifest, vault.rel, false);
  saveManifest(manifestPath, manifest);
  updateAlwaysOn(root, false);
  console.log("estado: desativado");
  console.log(`cofre: ${vault.rel}/`);
  console.log("o cofre permanece no disco");
}

function cmdGroups(root) {
  const vault = resolveVault(root);
  const files = listGroupFiles(vault);
  console.log(`cofre: ${vault.rel}/`);
  for (const file of files) console.log(file);
  for (const group of SUGGESTED_GROUPS) {
    if (!files.includes(`${group}.json`)) console.log(`${group}.json (sugerido)`);
  }
  console.log("Novo arquivo");
}

function cmdList(root) {
  const vault = resolveVault(root);
  const files = listGroupFiles(vault);
  console.log("estado: ativo");
  console.log(`cofre: ${vault.rel}/`);
  console.log(`arquivos: ${files.length}`);
  for (const file of files) {
    const group = groupNameFromFile(file);
    const data = loadGroup(vault, group);
    console.log(`\n${group}`);
    for (const item of data.items) {
      const masked = maskItem(item);
      const bits = [masked.id, masked.environment, masked.label || masked.server || masked.service]
        .filter(Boolean);
      const secretKey = Object.keys(item).find((key) => SECRET_KEYS.test(key) && item[key]);
      if (secretKey) bits.push(`${secretKey}: ********`);
      if (masked.mcpFiles) bits.push(Object.values(masked.mcpFiles).join(", "));
      console.log(`- ${bits.join("    ")}`);
    }
  }
}

function parseFields() {
  const fields = {};
  const jsonRaw = arg("--json");
  if (jsonRaw) Object.assign(fields, JSON.parse(jsonRaw));
  for (const pair of collectRepeated("--field")) {
    const idx = pair.indexOf("=");
    if (idx <= 0) continue;
    fields[pair.slice(0, idx)] = pair.slice(idx + 1);
  }
  return fields;
}

function cmdAdd(root) {
  if (!hasFlag("--confirm")) fail("Sem confirmação a skill não salva. Passe --confirm depois das perguntas.");
  const vault = resolveVault(root);
  prepareVault(root, vault);
  const fileArg = arg("--file") || arg("--group");
  if (!fileArg) fail("Informe --file ou --group.");
  const group = sanitizeGroup(groupNameFromFile(fileArg));
  if (!group) fail("Nome de arquivo inválido.");
  const id = String(arg("--id") || "").trim();
  if (!id) fail("Informe --id.");
  const fields = parseFields();
  const environment = arg("--environment") || fields.environment || null;
  const label = arg("--label") || fields.label || id;
  const item = {
    id,
    ...(environment ? { environment } : {}),
    label,
    ...fields,
  };
  delete item.group;

  const data = loadGroup(vault, group);
  const idx = data.items.findIndex((entry) => entry.id === id);
  if (idx >= 0) data.items[idx] = { ...data.items[idx], ...item, id };
  else data.items.push(item);
  saveGroup(vault, group, data);

  const index = loadIndex(vault);
  index.groups[group] = `${group}.json`;
  const ref = {
    id,
    group,
    ...(environment ? { environment } : {}),
    label,
  };
  if (item.mcpFiles) ref.mcpFiles = item.mcpFiles;
  const refIdx = index.refs.findIndex((entry) => entry.id === id);
  if (refIdx >= 0) index.refs[refIdx] = { ...index.refs[refIdx], ...ref };
  else index.refs.push(ref);
  saveIndex(vault, index);

  console.log(`Credencial gravada: ${id} (grupo ${group}${environment ? `, ambiente ${environment}` : ""}).`);
  if (group === "mcp") cmdSyncMcp(root);
}

function findItem(vault, id) {
  for (const file of listGroupFiles(vault)) {
    const group = groupNameFromFile(file);
    const data = loadGroup(vault, group);
    const item = data.items.find((entry) => entry.id === id);
    if (item) return { group, item };
  }
  return null;
}

function cmdResolve(root) {
  const id = arg("--id") || process.argv[process.argv.length - 1];
  if (!id || id === "resolve") fail("Informe o id local.");
  const vault = resolveVault(root);
  const found = findItem(vault, id);
  if (!found) fail(`Id ${id} não encontrado no cofre.`);
  process.stdout.write(JSON.stringify({ id, group: found.group, ...found.item }) + "\n");
}

function cmdExportEnv(root) {
  const vault = resolveVault(root);
  for (const file of listGroupFiles(vault)) {
    const data = loadGroup(vault, groupNameFromFile(file));
    for (const item of data.items) {
      const secretKey = Object.keys(item).find((key) => SECRET_KEYS.test(key) && item[key]);
      if (!secretKey) continue;
      console.log(`${envVarName(item.id)}=${item[secretKey]}`);
    }
  }
}

function cmdSyncMcp(root) {
  const { manifest } = loadManifest(root);
  const vault = resolveVault(root);
  prepareVault(root, vault);
  const index = loadIndex(vault);
  const scan = scanMcp(root, manifest, vault, index);
  const mcpData = loadGroup(vault, "mcp");
  if (!mcpData.items.length) {
    console.log("sync-mcp: nenhum item no grupo mcp; apontamentos registrados.");
    return;
  }

  for (const item of mcpData.items) {
    const hosts = item.hosts?.length ? item.hosts : (manifest.hosts || []);
    const mcpFiles = { ...(item.mcpFiles || {}) };
    const secret = item.secret || item.token || item.apiKey || item.key || "";
    const envName = envVarName(item.id);
    const field = item.envField || item.header || "API_KEY";
    for (const host of hosts) {
      const targets = scan.filter((entry) => entry.host === host || (host === "claude" && entry.host.startsWith("claude")));
      for (const target of targets) {
        if (target.host === "claude-allowlist" && !FRAMEWORK_MCP.has(item.server)) continue;
        const abs = path.join(root, target.file);
        const data = readMcpFile(abs);
        const servers = { ...mcpServersOf(data, target.host === "opencode" ? "opencode" : "cursor") };
        if (target.host === "claude-allowlist" && !servers[item.server]) continue;
        const current = ensureServerShape(servers[item.server], item);
        const hostKey = target.host === "opencode" ? "opencode" : "cursor";
        current.env[field] = interpolation(hostKey, envName);
        servers[item.server] = current;
        writeMcpServers(abs, target.host === "opencode" ? "opencode" : "cursor", data, servers);
        mcpFiles[target.host === "claude-allowlist" ? "claude" : target.host] = target.file;
        const written = readMcpFile(abs);
        const declared = mcpServersOf(written, target.host === "opencode" ? "opencode" : "cursor");
        if (!declared[item.server]) fail(`O arquivo ${target.file} deixou de declarar o servidor ${item.server}.`);
        if (secret && JSON.stringify(declared[item.server]).includes(secret)) {
          ensureGitignore(root, [target.file]);
        }
      }
    }
    item.mcpFiles = mcpFiles;
    const ref = index.refs.find((entry) => entry.id === item.id);
    if (ref) ref.mcpFiles = mcpFiles;
  }
  saveGroup(vault, "mcp", mcpData);
  saveIndex(vault, index);
  console.log("sync-mcp: arquivos MCP dos hosts alinhados ao cofre.");
}

function main() {
  const root = path.resolve(arg("--root", process.cwd()));
  const command = positionalCommand();
  const { manifest } = exists(path.join(root, ".agent-spec/install.json"))
    ? loadManifest(root)
    : { manifest: null };

  if (!manifest && command !== "status") fail("Manifesto .agent-spec/install.json não encontrado.");

  if (command === "status") {
    if (!manifest) fail("Manifesto .agent-spec/install.json não encontrado.");
    cmdStatus(root);
    return;
  }
  if (command === "on") { cmdOn(root); return; }
  if (command === "off") { cmdOff(root); return; }

  requireEnabled(manifest, command);

  if (command === "list") { cmdList(root); return; }
  if (command === "groups") { cmdGroups(root); return; }
  if (command === "add") { cmdAdd(root); return; }
  if (command === "sync-mcp") { cmdSyncMcp(root); return; }
  if (command === "resolve") { cmdResolve(root); return; }
  if (command === "export-env") { cmdExportEnv(root); return; }
  fail(`Comando desconhecido: ${command}`);
}

main();
