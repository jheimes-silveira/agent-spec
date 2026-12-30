#!/usr/bin/env node
/**
 * Wizard de instalação e atualização do AgentSpec.
 * Uso: node tools/install/agent-spec-install.mjs [--hosts cursor,opencode] [--yes] [--target PATH] [--architecture habilitada|desabilitada] [--environments ativo|desativado]
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import readline from "node:readline";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const FRAMEWORK_ROOT = path.resolve(__dirname, "../..");
let SOURCE_ROOT = FRAMEWORK_ROOT;
const DEFAULT_ORIGIN = "https://github.com/jheimes-silveira/agent-spec";
const ARCHIFY_ORIGIN = "https://github.com/tt-a1i/archify.git";

const HOSTS = [
  { id: "claude", label: "Claude Code" },
  { id: "cursor", label: "Cursor" },
  { id: "vscode-opencode", label: "VS Code + OpenCode" },
  { id: "antigravity", label: "Antigravity" },
  { id: "opencode", label: "OpenCode (CLI)" },
];

function parseArgs(argv) {
  const out = { hosts: null, yes: false, target: null, architecture: null, environments: null };
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === "--yes") out.yes = true;
    else if (argv[i] === "--hosts") out.hosts = String(argv[++i] || "").split(",").map((s) => s.trim()).filter(Boolean);
    else if (argv[i] === "--target") out.target = argv[++i];
    else if (argv[i] === "--architecture") out.architecture = String(argv[++i] || "").trim().toLowerCase();
    else if (argv[i] === "--environments") out.environments = String(argv[++i] || "").trim().toLowerCase();
  }
  return out;
}

function exists(p) {
  try { fs.accessSync(p); return true; } catch { return false; }
}

function which(bin) {
  const cmd = process.platform === "win32" ? "where" : "which";
  const r = spawnSync(cmd, [bin], { encoding: "utf8" });
  return r.status === 0;
}

function askFactory(yes) {
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  const ask = (q, fallback = "") =>
    new Promise((resolve) => {
      if (yes) return resolve(fallback);
      rl.question(q, (answer) => resolve(String(answer || "").trim() || fallback));
    });
  ask.close = () => rl.close();
  return ask;
}

function scan(projectRoot) {
  const evidence = [];
  const detected = new Set();
  const mark = (id, reason) => { detected.add(id); evidence.push(reason); };

  if (exists(path.join(projectRoot, ".claude"))) mark("claude", "pasta `.claude/` encontrada");
  if (exists(path.join(projectRoot, ".cursor"))) mark("cursor", "pasta `.cursor/` encontrada");
  if (exists(path.join(projectRoot, ".vscode"))) evidence.push("pasta `.vscode/` encontrada");
  if (exists(path.join(projectRoot, ".opencode"))) {
    mark("opencode", "pasta `.opencode/` encontrada");
    mark("vscode-opencode", "pasta `.opencode/` encontrada");
  }
  if (exists(path.join(projectRoot, "GEMINI.md")) || which("agy")) mark("antigravity", "sinal Antigravity encontrado");
  else if (exists(path.join(projectRoot, ".agents")) && !exists(path.join(projectRoot, ".cursor"))) {
    mark("antigravity", "pasta `.agents/` encontrada");
  }
  if (exists(path.join(projectRoot, "AGENTS.md"))) evidence.push("`AGENTS.md` encontrado");
  if (exists(path.join(projectRoot, "CLAUDE.md"))) evidence.push("`CLAUDE.md` encontrado");
  if (exists(path.join(projectRoot, "GEMINI.md"))) evidence.push("`GEMINI.md` encontrado");
  if (exists(path.join(projectRoot, "opencode.jsonc"))) evidence.push("`opencode.jsonc` encontrado");
  if (process.env.CURSOR_TRACE_ID || process.env.CURSOR_SESSION) mark("cursor", "sessão Cursor detectada");
  if (process.env.VSCODE_PID) evidence.push("VS Code/Cursor em execução (VSCODE_PID)");
  if (process.env.TERM_PROGRAM) evidence.push(`TERM_PROGRAM=${process.env.TERM_PROGRAM}`);
  if (which("opencode")) { mark("opencode", "`opencode` está no PATH"); mark("vscode-opencode", "`opencode` está no PATH"); }
  if (which("claude")) mark("claude", "`claude` está no PATH");
  if (which("cursor")) mark("cursor", "`cursor` está no PATH");
  if (which("agy")) mark("antigravity", "`agy` está no PATH");
  if (which("codex")) evidence.push("`codex` está no PATH");
  evidence.push("modelos do host: não detectado");

  const stackHints = [];
  const toolHints = [];
  const frenteHints = [];
  if (exists(path.join(projectRoot, "pubspec.yaml"))) {
    stackHints.push("Flutter");
    toolHints.push("flutter test");
    frenteHints.push("mobile");
  }
  if (exists(path.join(projectRoot, "package.json"))) {
    toolHints.push("npm test");
    frenteHints.push("web");
    try {
      const pkg = JSON.parse(fs.readFileSync(path.join(projectRoot, "package.json"), "utf8"));
      const deps = { ...(pkg.dependencies || {}), ...(pkg.devDependencies || {}) };
      if (deps.react || deps["react-dom"]) stackHints.push("React");
      else stackHints.push("JavaScript/TypeScript");
      if (deps.express || deps.fastify || deps["@nestjs/core"] || deps.koa) {
        stackHints.push("Node.js");
        frenteHints.push("api");
      }
    } catch {
      stackHints.push("JavaScript/TypeScript");
    }
  }
  if (exists(path.join(projectRoot, "go.mod"))) {
    stackHints.push("Go");
    toolHints.push("go test");
    frenteHints.push("api");
  }
  if (exists(path.join(projectRoot, "pom.xml"))) {
    stackHints.push("Java");
    toolHints.push("mvn test");
    frenteHints.push("api");
  }
  if (exists(path.join(projectRoot, "playwright.config.ts")) || exists(path.join(projectRoot, "playwright.config.js"))) toolHints.push("Playwright");

  return { evidence, detected: [...detected], stackHints, toolHints, frenteHints: [...new Set(frenteHints)] };
}

function copyDir(src, dest, { skip = [] } = {}) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (skip.includes(entry.name) || entry.name === ".DS_Store" || entry.name === "__MACOSX") continue;
    const from = path.join(src, entry.name);
    const to = path.join(dest, entry.name);
    if (entry.isDirectory()) copyDir(from, to, { skip });
    else fs.copyFileSync(from, to);
  }
}

function adaptClaudeToAgents(text) {
  return text
    .replaceAll(".claude/skills/", ".agents/skills/")
    .replaceAll(".claude/rules/", ".agents/rules/")
    .replaceAll(".claude/agents/", ".agents/agents/")
    .replaceAll(".claude/", ".agents/")
    .replaceAll("CLAUDE.md", "AGENTS.md");
}

function yamlQuote(value) {
  return `"${String(value || "").replaceAll("\\", "\\\\").replaceAll('"', '\\"')}"`;
}

function splitFrontmatter(text) {
  const normalized = String(text || "").replaceAll("\r\n", "\n");
  const match = normalized.match(/^---\n([\s\S]*?)\n---\n/);
  if (!match) return { fm: "", body: normalized, data: {} };
  const data = {};
  let current = null;
  for (const line of match[1].split("\n")) {
    const key = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (key && !/^\s/.test(line)) {
      current = key[1];
      data[current] = key[2].trim();
    } else if (current && /^\s/.test(line)) {
      data[current] = `${data[current]} ${line.trim()}`.trim();
    }
  }
  return { fm: match[1], body: normalized.slice(match[0].length), data };
}

function cleanDesc(value) {
  let text = String(value || "").trim();
  if (text.startsWith(">-") || text.startsWith("|") || text.startsWith(">")) text = text.replace(/^(>-|\||>)\s*/, "");
  if (text.startsWith('"') && text.endsWith('"')) text = text.slice(1, -1);
  return text.replace(/\s+/g, " ").trim();
}

function adaptSkillMarkdown(text, skillDir) {
  const { body, data } = splitFrontmatter(text);
  const name = data.name || skillDir;
  const desc = cleanDesc(adaptClaudeToAgents(data.description || ""));
  let adaptedBody = adaptClaudeToAgents(body);
  if (skillDir === "agent-spec-generate-claude-md") {
    adaptedBody = "> **Adaptação de host**: o artefato-alvo desta skill neste projeto é o always-on do host (`AGENTS.md` ou `CLAUDE.md`).\n\n" + adaptedBody.replace(/^\s+/, "");
  }
  return `---\nname: ${name}\ndescription: ${yamlQuote(desc)}\n---\n\n${adaptedBody.replace(/^\n+/, "")}`;
}

function adaptRuleMarkdown(text) {
  const { fm, body, data } = splitFrontmatter(text);
  const paths = [...fm.matchAll(/^\s*-\s*"([^"]+)"/gm)].map((m) =>
    m[1].replaceAll(".claude/skills/", ".agents/skills/").replaceAll(".claude/rules/", ".agents/rules/").replaceAll(".claude/agents/", ".agents/agents/").replaceAll(".claude/", ".agents/"),
  );
  for (const extra of [".agents/rules/**", ".agents/agents/**", ".opencode/agents/**", ".opencode/commands/**"]) {
    if (!paths.includes(extra)) paths.push(extra);
  }
  const desc = cleanDesc(adaptClaudeToAgents(data.description || ""));
  return `---\ndescription: ${yamlQuote(desc)}\ntrigger: glob\nglobs: ${yamlQuote(paths.join(", "))}\n---\n\n${adaptClaudeToAgents(body).replace(/^\n+/, "")}`;
}

function adaptAntigravityAgent(text, fileName) {
  const { body, data } = splitFrontmatter(text);
  const name = data.name || fileName.replace(/\.md$/, "");
  const desc = cleanDesc(adaptClaudeToAgents(data.description || ""));
  const adaptedBody = adaptClaudeToAgents(body).replaceAll(/\bsonnet\b/g, "flash").replaceAll(/\bopus\b/g, "pro");
  return `---\nname: ${name}\ndescription: ${yamlQuote(desc)}\nmodel: inherit\nmainAgent: false\nsubagent: true\n---\n\n${adaptedBody.replace(/^\n+/, "")}`;
}

function adaptCursorAgent(text, fileName) {
  const { body, data } = splitFrontmatter(text);
  const name = data.name || fileName.replace(/\.md$/, "");
  const desc = cleanDesc(adaptClaudeToAgents(data.description || ""));
  const adaptedBody = adaptClaudeToAgents(body);
  return `---\nname: ${name}\ndescription: ${yamlQuote(desc)}\nmodel: inherit\n---\n\n${adaptedBody.replace(/^\n+/, "")}`;
}

function mirrorCustomExecutorsToCursor(projectRoot) {
  const sources = [".agents/agents", ".claude/agents", ".opencode/agents"];
  const destDir = path.join(projectRoot, ".cursor/agents");
  const written = [];
  for (const rel of sources) {
    const srcDir = path.join(projectRoot, rel);
    if (!exists(srcDir)) continue;
    for (const file of fs.readdirSync(srcDir)) {
      if (!file.endsWith(".md") || file.startsWith("agent-spec-")) continue;
      fs.mkdirSync(destDir, { recursive: true });
      const target = path.join(destDir, file);
      if (exists(target)) continue;
      fs.writeFileSync(target, adaptCursorAgent(fs.readFileSync(path.join(srcDir, file), "utf8"), file));
      written.push(target);
    }
  }
  return written;
}

const OPENCODE_PERMS = {
  "agent-spec-qa-validator": [["edit", "deny"], ["shell", "allow"], ["skill", "deny"]],
  "agent-spec-staff-architecture-review": [["edit", "deny"], ["shell", "deny"], ["skill", "deny"]],
  "agent-spec-qa-test-generator": [["edit", "allow"], ["shell", "allow"], ["skill", "deny"]],
};

function adaptOpenCodeAgent(text, fileName) {
  const { body, data } = splitFrontmatter(text);
  const name = data.name || fileName.replace(/\.md$/, "");
  const desc = cleanDesc(adaptClaudeToAgents(data.description || ""));
  const perms = OPENCODE_PERMS[name] || (
    name.includes("qa")
      ? [["edit", "deny"], ["shell", "allow"], ["skill", "deny"]]
      : [["edit", "allow"], ["shell", "allow"], ["skill", "deny"]]
  );
  const permBlock = perms.map(([action, effect]) => `  - action: ${action}\n    resource: "*"\n    effect: ${effect}`).join("\n");
  return `---\ndescription: ${yamlQuote(desc)}\nmode: subagent\npermissions:\n${permBlock}\n---\n\n${adaptClaudeToAgents(body).replace(/^\n+/, "")}`;
}

function writeAdaptedSkills(srcDir, destDir) {
  fs.mkdirSync(destDir, { recursive: true });
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true })) {
    if (entry.name === ".DS_Store" || entry.name === "__MACOSX" || entry.name === "evals") continue;
    const from = path.join(srcDir, entry.name);
    const to = path.join(destDir, entry.name);
    if (entry.isDirectory()) writeAdaptedSkills(from, to);
    else if (entry.name === "SKILL.md") fs.writeFileSync(to, adaptSkillMarkdown(fs.readFileSync(from, "utf8"), path.basename(srcDir)));
    else if (entry.name.endsWith(".md")) fs.writeFileSync(to, adaptClaudeToAgents(fs.readFileSync(from, "utf8")));
    else fs.copyFileSync(from, to);
  }
}

function writeAdaptedTree(srcDir, destDir, adapter) {
  fs.mkdirSync(destDir, { recursive: true });
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true })) {
    const from = path.join(srcDir, entry.name);
    const to = path.join(destDir, entry.name);
    if (entry.isDirectory()) writeAdaptedTree(from, to, adapter);
    else if (entry.name.endsWith(".md")) fs.writeFileSync(to, adapter(fs.readFileSync(from, "utf8")));
    else fs.copyFileSync(from, to);
  }
}

function appendAlwaysOn(file, block) {
  const markerStart = "<!-- AGENT-SPEC:START -->";
  const markerEnd = "<!-- AGENT-SPEC:END -->";
  const wrapped = `${markerStart}\n${block.trim()}\n${markerEnd}\n`;
  if (!exists(file)) {
    fs.writeFileSync(file, wrapped);
    return;
  }
  const current = fs.readFileSync(file, "utf8");
  if (current.includes(markerStart)) {
    fs.writeFileSync(file, current.replace(new RegExp(`${markerStart}[\\s\\S]*?${markerEnd}\\n?`), wrapped));
  } else {
    fs.writeFileSync(file, current.replace(/\s*$/, "\n\n") + wrapped);
  }
}

function fillTemplate(template, vars) {
  return template.replace(/\{\{([A-Z0-9_]+)\}\}/g, (_, key) => vars[key] ?? "");
}

function materializeAgents(projectRoot, hosts, spec) {
  const qaTpl = fs.readFileSync(path.join(SOURCE_ROOT, "agents/templates/agent-spec-qa-runner.md"), "utf8");
  const fixTpl = fs.readFileSync(path.join(SOURCE_ROOT, "agents/templates/agent-spec-fix-runner.md"), "utf8");
  const qaName = spec.qaAgent;
  const varsQa = {
    AGENTE_QA: qaName,
    FRENTES_TESTE: spec.frentes.join(", "),
    STACK_QA: spec.tecnologias.join(", "),
    FERRAMENTAS_QA: spec.ferramentas.join(", "),
    PASTAS_PRODUTO: spec.pastasProduto || "(detectar no projeto)",
    AGENTES_FIX: spec.fixers.map((f) => f.name).join(", "),
    AGENTE_FIX_PADRAO: spec.fixers[0]?.name || "",
    PREFLIGHT: spec.preflight || "Confira se o ambiente da frente escolhida está no ar.",
  };
  const writes = [];
  const dests = [];
  if (hosts.includes("claude")) dests.push({ dir: path.join(projectRoot, ".claude/agents"), dialect: "claude" });
  if (hosts.includes("antigravity") || hosts.includes("cursor")) dests.push({ dir: path.join(projectRoot, ".agents/agents"), dialect: "agents" });
  if (hosts.includes("cursor")) dests.push({ dir: path.join(projectRoot, ".cursor/agents"), dialect: "cursor" });
  if (hosts.includes("opencode") || hosts.includes("vscode-opencode")) dests.push({ dir: path.join(projectRoot, ".opencode/agents"), dialect: "opencode" });

  const writeAgent = (dest, fileName, raw) => {
    fs.mkdirSync(dest.dir, { recursive: true });
    const target = path.join(dest.dir, fileName);
    const body = dest.dialect === "opencode"
      ? adaptOpenCodeAgent(raw, fileName)
      : dest.dialect === "agents"
        ? adaptAntigravityAgent(raw, fileName)
        : dest.dialect === "cursor"
          ? adaptCursorAgent(raw, fileName)
          : raw;
    fs.writeFileSync(target, body);
    writes.push(target);
  };

  for (const dest of dests) {
    writeAgent(dest, `${qaName}.md`, fillTemplate(qaTpl, varsQa));
    for (const fixer of spec.fixers) {
      writeAgent(dest, `${fixer.name}.md`, fillTemplate(fixTpl, {
        AGENTE_FIX: fixer.name,
        STACK_FIX: fixer.stack,
        AREA_FIX: fixer.area,
        PASTAS_FIX: fixer.pastas,
        COMANDOS_VALIDACAO: fixer.comandos,
        INTEGRACAO: spec.integracao || "nenhuma",
      }));
    }
  }
  return writes;
}

function installHost(projectRoot, host) {
  const written = [];
  const skillsSrc = path.join(SOURCE_ROOT, "skills");
  const agentsSrc = path.join(SOURCE_ROOT, "agents");
  const rulesSrc = path.join(SOURCE_ROOT, "rules");

  if (host === "claude") {
    copyDir(skillsSrc, path.join(projectRoot, ".claude/skills"), { skip: ["evals"] });
    copyDir(agentsSrc, path.join(projectRoot, ".claude/agents"), { skip: ["templates"] });
    copyDir(rulesSrc, path.join(projectRoot, ".claude/rules"));
    written.push(".claude/skills", ".claude/agents", ".claude/rules");
  }

  const wantsAgentsLayer = host === "antigravity" || host === "cursor" || host === "opencode" || host === "vscode-opencode";
  if (wantsAgentsLayer) {
    writeAdaptedSkills(skillsSrc, path.join(projectRoot, ".agents/skills"));
    written.push(".agents/skills");
  }
  if (wantsAgentsLayer) {
    fs.mkdirSync(path.join(projectRoot, ".agents/rules"), { recursive: true });
    for (const file of fs.readdirSync(rulesSrc)) {
      if (!file.endsWith(".md")) continue;
      fs.writeFileSync(path.join(projectRoot, ".agents/rules", file), adaptRuleMarkdown(fs.readFileSync(path.join(rulesSrc, file), "utf8")));
    }
    written.push(".agents/rules");
  }
  if (host === "antigravity" || host === "cursor") {
    fs.mkdirSync(path.join(projectRoot, ".agents/agents"), { recursive: true });
    for (const file of fs.readdirSync(agentsSrc)) {
      if (!file.endsWith(".md")) continue;
      fs.writeFileSync(
        path.join(projectRoot, ".agents/agents", file),
        adaptAntigravityAgent(fs.readFileSync(path.join(agentsSrc, file), "utf8"), file),
      );
    }
    written.push(".agents/agents");
  }
  if (host === "cursor") {
    fs.mkdirSync(path.join(projectRoot, ".cursor/agents"), { recursive: true });
    for (const file of fs.readdirSync(agentsSrc)) {
      if (!file.endsWith(".md")) continue;
      fs.writeFileSync(
        path.join(projectRoot, ".cursor/agents", file),
        adaptCursorAgent(fs.readFileSync(path.join(agentsSrc, file), "utf8"), file),
      );
    }
    written.push(".cursor/agents");
  }
  if (host === "antigravity") {
    const gemini = path.join(projectRoot, "GEMINI.md");
    if (!exists(gemini)) {
      fs.writeFileSync(gemini, "Este arquivo aponta para AGENTS.md.\n\nVeja [AGENTS.md](AGENTS.md).\n");
      written.push("GEMINI.md");
    }
  }
  if (host === "opencode" || host === "vscode-opencode") {
    fs.mkdirSync(path.join(projectRoot, ".opencode/agents"), { recursive: true });
    fs.mkdirSync(path.join(projectRoot, ".opencode/commands"), { recursive: true });
    for (const file of fs.readdirSync(agentsSrc)) {
      if (!file.endsWith(".md")) continue;
      fs.writeFileSync(
        path.join(projectRoot, ".opencode/agents", file),
        adaptOpenCodeAgent(fs.readFileSync(path.join(agentsSrc, file), "utf8"), file),
      );
    }
    if (!which("opencode")) {
      console.log("Aviso: os arquivos do OpenCode foram escritos; a extensão/CLI não foi detectada.");
    }
    for (const skill of fs.readdirSync(skillsSrc, { withFileTypes: true })) {
      if (!skill.isDirectory() || skill.name.startsWith("_")) continue;
      fs.writeFileSync(
        path.join(projectRoot, ".opencode/commands", `${skill.name}.md`),
        `---\ndescription: "Executa a skill ${skill.name}."\n---\n\nCarregue e siga \`.agents/skills/${skill.name}/SKILL.md\`.\n\nEntrada: $ARGUMENTS\n`,
      );
    }
    const oc = path.join(projectRoot, "opencode.jsonc");
    if (!exists(oc)) {
      fs.writeFileSync(oc, '{\n  "instructions": [".agents/rules/*.md"]\n}\n');
      written.push("opencode.jsonc");
    }
    written.push(".opencode/agents", ".opencode/commands");
  }
  return written;
}

function copyFrameworkTools(projectRoot) {
  const dest = path.join(projectRoot, ".agent-spec/tools");
  copyDir(path.join(SOURCE_ROOT, "tools/status"), path.join(dest, "status"));
  copyDir(path.join(SOURCE_ROOT, "tools/architecture-docs"), path.join(dest, "architecture-docs"));
  copyDir(path.join(SOURCE_ROOT, "tools/environments"), path.join(dest, "environments"));
  return [".agent-spec/tools/status", ".agent-spec/tools/architecture-docs", ".agent-spec/tools/environments"];
}

function findLocalArchifySkill() {
  const candidates = [
    process.env.ARCHIFY_SKILL_DIR,
    path.join(FRAMEWORK_ROOT, ".agents/skills/archify"),
    path.join(FRAMEWORK_ROOT, "../agent-spec-doc/.agents/skills/archify"),
    path.join(FRAMEWORK_ROOT, "../agent-spec-doc/tools/archify/archify"),
    path.join(FRAMEWORK_ROOT, "tools/archify/archify"),
  ].filter(Boolean);
  return candidates.find((dir) => exists(path.join(dir, "SKILL.md")) && exists(path.join(dir, "bin/archify.mjs"))) || null;
}

function cloneArchifySkill() {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "agent-spec-archify-"));
  const clone = spawnSync("git", ["clone", "--depth", "1", ARCHIFY_ORIGIN, tmp], { encoding: "utf8" });
  if (clone.status !== 0) return null;
  const skill = path.join(tmp, "archify");
  return exists(path.join(skill, "bin/archify.mjs")) ? skill : null;
}

function installArchify(projectRoot, hosts) {
  const src = findLocalArchifySkill() || cloneArchifySkill();
  if (!src) return { ok: false, paths: [] };
  const dests = [];
  if (hosts.includes("claude")) dests.push(path.join(projectRoot, ".claude/skills/archify"));
  if (hosts.some((h) => h !== "claude")) dests.push(path.join(projectRoot, ".agents/skills/archify"));
  const written = [];
  for (const dest of dests) {
    copyDir(src, dest);
    written.push(path.relative(projectRoot, dest).replaceAll("\\", "/"));
  }
  return { ok: true, paths: written };
}

function listTags() {
  const local = spawnSync("git", ["tag", "--list", "v*"], { cwd: FRAMEWORK_ROOT, encoding: "utf8" });
  const tags = (local.stdout || "").split(/\r?\n/).map((s) => s.trim()).filter(Boolean);
  const remote = spawnSync("git", ["ls-remote", "--tags", "--refs", "origin"], { cwd: FRAMEWORK_ROOT, encoding: "utf8", timeout: 8000 });
  if (remote.status === 0) {
    for (const line of (remote.stdout || "").split(/\r?\n/)) {
      const m = line.match(/refs\/tags\/(v\S+)$/);
      if (m) tags.push(m[1]);
    }
  }
  return [...new Set(tags)].sort(compareTags);
}

function compareTags(a, b) {
  const pa = String(a).replace(/^v/, "").split(".").map((n) => Number(n) || 0);
  const pb = String(b).replace(/^v/, "").split(".").map((n) => Number(n) || 0);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    const d = (pa[i] || 0) - (pb[i] || 0);
    if (d) return d;
  }
  return String(a).localeCompare(String(b));
}

function latestTag(tags) {
  return tags.length ? tags[tags.length - 1] : null;
}

function resolveFrameworkRoot(tag) {
  if (!tag || tag === "main") return FRAMEWORK_ROOT;
  const listed = spawnSync("git", ["rev-parse", "--verify", `${tag}^{commit}`], { cwd: FRAMEWORK_ROOT, encoding: "utf8" });
  if (listed.status !== 0) {
    console.log(`Aviso: a tag ${tag} não está neste clone. A instalação usa a árvore atual.`);
    return FRAMEWORK_ROOT;
  }
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "agent-spec-tag-"));
  const tarPath = path.join(tmp, "src.tar");
  // git archive em stdout estoura o maxBuffer padrão (~1 MiB) em repositório com imagens.
  const archive = spawnSync("git", ["archive", "--format=tar", "-o", tarPath, tag], {
    cwd: FRAMEWORK_ROOT,
    encoding: "utf8",
  });
  if (archive.status !== 0 || !exists(tarPath)) {
    console.log(`Aviso: não foi possível empacotar a tag ${tag}. A instalação usa a árvore atual.`);
    return FRAMEWORK_ROOT;
  }
  const extract = spawnSync("tar", ["-xf", tarPath, "-C", tmp], { encoding: "utf8" });
  if (extract.status !== 0) {
    console.log(`Aviso: não foi possível extrair a tag ${tag}. A instalação usa a árvore atual.`);
    return FRAMEWORK_ROOT;
  }
  return tmp;
}

function originUrl() {
  const remote = spawnSync("git", ["remote", "get-url", "origin"], { cwd: FRAMEWORK_ROOT, encoding: "utf8" });
  const url = (remote.stdout || "").trim();
  return url || DEFAULT_ORIGIN;
}

function splitList(value) {
  return String(value || "").split(",").map((s) => s.trim()).filter(Boolean);
}

function wantsEnabled(value) {
  const v = String(value || "").trim().toLowerCase();
  if (!v) return false;
  if (/^(desabilitad|nao|não|n|off|0|false|keep|manter)/.test(v)) return false;
  return /^(habilitad|sim|s|yes|y|on|1|true)/.test(v);
}

function wantsActive(value) {
  const v = String(value || "").trim().toLowerCase();
  if (!v) return false;
  if (/^(desativad|desabilitad|nao|não|n|off|0|false|keep|manter)/.test(v)) return false;
  return /^(ativ|habilitad|sim|s|yes|y|on|1|true)/.test(v);
}

function resolveEnvironmentsRel(projectRoot) {
  const candidates = [
    path.join(projectRoot, ".agents/rules/agent-spec-workflow-rules.md"),
    path.join(projectRoot, ".claude/rules/agent-spec-workflow-rules.md"),
    path.join(SOURCE_ROOT, "rules/agent-spec-workflow-rules.md"),
  ];
  for (const file of candidates) {
    if (!exists(file)) continue;
    const text = fs.readFileSync(file, "utf8");
    const match = text.match(/\*\*shared\.environments\.path\*\*:\s*`([^`]+)`/);
    if (match) return match[1].trim().replaceAll("\\", "/").replace(/^\/+/, "").replace(/\/+$/, "");
  }
  return "docs/environments";
}

function applyEnvironments(projectRoot, enabled) {
  const helper = path.join(projectRoot, ".agent-spec/tools/environments/environments.mjs");
  const fallback = path.join(SOURCE_ROOT, "tools/environments/environments.mjs");
  const script = exists(helper) ? helper : fallback;
  if (!exists(script)) return;
  spawnSync(process.execPath, [script, "--root", projectRoot, enabled ? "on" : "off"], {
    encoding: "utf8",
  });
}

function hasSpecialization(manifest) {
  const spec = manifest?.especializacao;
  return Boolean(spec?.frentes?.length && spec?.tecnologias?.length && spec?.qaAgent && spec?.fixers?.length);
}

async function askFixer(ask, suggested) {
  const nameRaw = await ask(`Nome curto do fixer [${suggested.name}]: `, suggested.name);
  const name = nameRaw.startsWith("agent-spec-fix-") ? nameRaw : `agent-spec-fix-${nameRaw}`;
  return {
    name,
    stack: await ask(`Stack desse fixer [${suggested.stack}]: `, suggested.stack),
    area: await ask(`Área (front/back/integração) [${suggested.area}]: `, suggested.area),
    pastas: await ask(`Pastas em que pode editar [${suggested.pastas}]: `, suggested.pastas),
    comandos: await ask(`Comandos de validação [${suggested.comandos}]: `, suggested.comandos),
  };
}

async function askSpecialization(ask, scanResult, previous) {
  if (previous && hasSpecialization({ especializacao: previous })) return previous;

  const defaultFrentes = previous?.frentes?.length ? previous.frentes : (scanResult.frenteHints?.length ? scanResult.frenteHints : ["web"]);
  console.log("\nFrentes de teste (mobile, web, api). Multi-select.");
  const frentes = splitList(await ask(`Frentes [${defaultFrentes.join(",")}]: `, defaultFrentes.join(",")));

  const suggestedTech = previous?.tecnologias?.length ? previous.tecnologias : (scanResult.stackHints.length ? scanResult.stackHints : ["JavaScript/TypeScript"]);
  console.log(`Tecnologias sugeridas: ${suggestedTech.join(", ")}`);
  const tecnologias = splitList(await ask(`Tecnologias [${suggestedTech.join(",")}]: `, suggestedTech.join(",")));

  const suggestedTools = previous?.ferramentas?.length ? previous.ferramentas : (scanResult.toolHints.length ? scanResult.toolHints : ["browser do host"]);
  console.log(`Ferramentas sugeridas: ${suggestedTools.join(", ")}`);
  const ferramentas = splitList(await ask(`Ferramentas [${suggestedTools.join(",")}]: `, suggestedTools.join(",")));

  const defaultFixers = previous?.fixers?.length
    ? previous.fixers
    : tecnologias.map((tech, index) => ({
        name: `agent-spec-fix-${tech.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`,
        stack: tech,
        area: /^(go|java|node(\.js)?|python)$/i.test(tech.trim()) ? "back" : "front",
        pastas: ".",
        comandos: suggestedTools[index] || suggestedTools[0] || "comando de teste da stack",
      }));
  const countRaw = await ask(`Quantos desenvolvedores de correção? [${defaultFixers.length}]: `, String(defaultFixers.length));
  const count = Math.max(1, Number(countRaw) || defaultFixers.length);
  const fixers = [];
  for (let i = 0; i < count; i++) {
    const suggested = defaultFixers[i] || {
      name: `agent-spec-fix-${i + 1}`,
      stack: tecnologias[i] || tecnologias[0] || "a definir",
      area: "back",
      pastas: ".",
      comandos: suggestedTools[0] || "comando de teste da stack",
    };
    fixers.push(await askFixer(ask, suggested));
  }

  const integracaoDefault = previous?.integracao || (tecnologias.length > 1 ? tecnologias.join(" + ") : "");
  const integracao = await ask(`Integração front+back [${integracaoDefault || "nenhuma"}]: `, integracaoDefault);
  const preflight = await ask(
    `Pré-flight [${previous?.preflight || "URL local, healthcheck e credencial de teste em arquivo gitignored"}]: `,
    previous?.preflight || "Confira URL local, healthcheck e credencial de teste em arquivo gitignored.",
  );

  const spec = {
    frentes,
    tecnologias,
    ferramentas,
    qaAgent: previous?.qaAgent || `agent-spec-qa-${frentes.join("-")}`,
    fixers,
    integracao,
    preflight,
    pastasProduto: previous?.pastasProduto || ".",
  };
  console.log("\nElenco gerado:");
  console.log(`QA: ${spec.qaAgent}`);
  for (const fixer of spec.fixers) console.log(`Fix: ${fixer.name}`);
  console.log(`Frentes: ${spec.frentes.join(", ")}`);
  console.log(`Tecnologias: ${spec.tecnologias.join(", ")}`);
  console.log(`Integração: ${spec.integracao || "nenhuma"}`);
  await ask("Confirma o elenco? [sim]: ", "sim");
  return spec;
}

async function main() {
  const args = parseArgs(process.argv);
  const ask = askFactory(args.yes);
  console.log("AgentSpec — instalação com wizard\n");

  const origin = originUrl();
  const tags = listTags();
  const latest = latestTag(tags);
  console.log(`Origem: ${origin}`);
  console.log(latest ? `Última tag: ${latest}` : "Nenhuma tag publicada ainda; a instalação usa o clone atual / main.");

  const cwd = process.cwd();
  const suggested = args.target || cwd;
  const projectRoot = path.resolve(await ask(`Raiz do projeto hospedeiro [${suggested}]: `, suggested));
  fs.mkdirSync(projectRoot, { recursive: true });

  const manifestPath = path.join(projectRoot, ".agent-spec/install.json");
  let previous = exists(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, "utf8")) : null;
  let chosenTag = latest || "main";
  let updateMode = previous ? "reconfigure" : "install";

  if (previous) {
    const installed = previous.framework?.tag || "desconhecida";
    console.log(`Instalação encontrada. instalada ${installed}; disponível ${latest || "main"}.`);
    if (latest && installed !== latest) {
      const choice = (await ask("Atualizar para a última tag / tag específica / manter / cancelar [manter]: ", "manter")).toLowerCase();
      if (choice.startsWith("c")) {
        ask.close();
        return;
      }
      if (choice.startsWith("a") || choice.includes("última") || choice.includes("ultima")) {
        updateMode = "update";
        chosenTag = latest;
      } else if (choice.startsWith("t")) {
        const specific = await ask(`Tag [${latest}]: `, latest);
        updateMode = "update";
        chosenTag = specific || latest;
      } else {
        updateMode = "keep";
        chosenTag = installed;
      }
    } else if (latest) {
      console.log("A instalação já está na última tag disponível. Você pode reconfigurar hosts, especialização ou documentação de arquitetura.");
      chosenTag = installed === "desconhecida" ? latest : installed;
    } else {
      console.log("Nenhuma tag publicada ainda. A instalação continua no clone atual / main.");
      chosenTag = installed === "desconhecida" ? "main" : installed;
    }
  }

  SOURCE_ROOT = resolveFrameworkRoot(chosenTag);
  const scanResult = scan(projectRoot);
  console.log("\nVarredura:");
  for (const item of scanResult.evidence) console.log(`- ${item}`);
  if (!scanResult.evidence.length) console.log("- nenhum sinal óbvio; a escolha fica com você");

  let hosts = args.hosts || previous?.hosts || null;
  if (!args.hosts && (!previous || updateMode !== "keep" || !previous.hosts?.length)) {
    console.log("\nOnde instalar? Multi-select, separado por vírgula.");
    HOSTS.forEach((h, i) => {
      const mark = scanResult.detected.includes(h.id) || previous?.hosts?.includes(h.id) ? "*" : " ";
      console.log(`  ${mark} ${i + 1}. ${h.label} (${h.id})`);
    });
    const fallback = (previous?.hosts || scanResult.detected).join(",") || "cursor";
    const raw = await ask(`Hosts [${fallback}]: `, fallback);
    hosts = splitList(raw).map((token) => {
      const byIndex = HOSTS[Number(token) - 1];
      return byIndex ? byIndex.id : token;
    });
  }
  hosts = [...new Set(hosts || [])];
  if (!hosts.length) throw new Error("Selecione pelo menos um host.");

  const written = [];
  if (updateMode !== "keep") {
    for (const host of hosts) written.push(...installHost(projectRoot, host));
    written.push(...copyFrameworkTools(projectRoot));
  }

  const alwaysOnFiles = [];
  if (hosts.includes("claude")) alwaysOnFiles.push("CLAUDE.md");
  if (hosts.some((host) => host !== "claude")) alwaysOnFiles.push("AGENTS.md");
  const modelHint = previous?.models?.recommendation || (
    hosts.includes("antigravity")
      ? "econômico: flash; avançado: pro"
      : hosts.includes("claude")
        ? "econômico: sonnet; avançado: opus"
        : "herda o modelo da sessão do host"
  );
  if (!previous?.models?.recommendation) {
    console.log(`\nModelos: não detectado. Recomendação: ${modelHint}`);
    if (!args.yes) await ask("Confirma a recomendação de modelos? [sim]: ", "sim");
  }

  const spec = args.yes && previous?.especializacao
    ? previous.especializacao
    : await askSpecialization(ask, scanResult, updateMode === "keep" || updateMode === "update" ? previous?.especializacao : previous?.especializacao);

  if (updateMode !== "keep" || !hasSpecialization(previous)) {
    written.push(...materializeAgents(projectRoot, hosts, spec));
  }

  let architectureEnabled = previous?.architectureDocs?.enabled === true;
  if (args.architecture) {
    architectureEnabled = wantsEnabled(args.architecture);
  } else if (previous?.architectureDocs && typeof previous.architectureDocs.enabled === "boolean" && (args.yes || updateMode === "keep" || updateMode === "update")) {
    architectureEnabled = previous.architectureDocs.enabled;
    if (!args.yes && updateMode !== "keep") {
      const current = architectureEnabled ? "habilitada" : "desabilitada";
      const arch = await ask(`Documentação técnica de arquitetura [${current}]: `, current);
      architectureEnabled = wantsEnabled(arch);
    }
  } else {
    console.log("\nCom habilitado, cada ciclo finalizado atualiza docs/doc-architecture-technical/ com a Archify.");
    const arch = await ask("Documentação técnica de arquitetura habilitada ou desabilitada? [desabilitada]: ", "desabilitada");
    architectureEnabled = wantsEnabled(arch);
  }

  if (architectureEnabled) {
    const archDir = path.join(projectRoot, "docs/doc-architecture-technical");
    fs.mkdirSync(archDir, { recursive: true });
    const archReadme = path.join(archDir, "README.md");
    if (!exists(archReadme)) {
      fs.writeFileSync(archReadme, "# Documentação técnica de arquitetura\n\nA primeira atualização ocorre no fim do primeiro ciclo, com o recurso habilitado.\n");
    }
    if (!which("node")) {
      console.log("Aviso: Node.js não encontrado. A primeira geração da Archify vai falhar até o Node existir.");
      if (!args.yes) {
        const keep = await ask("Manter habilitado mesmo assim? [sim]: ", "sim");
        if (!wantsEnabled(keep) && !/^s/i.test(keep)) architectureEnabled = false;
      }
    }
    if (architectureEnabled) {
      const installed = installArchify(projectRoot, hosts);
      if (installed.ok) written.push(...installed.paths);
      else console.log("Aviso: não foi possível instalar a skill Archify agora. O recurso fica habilitado; a primeira geração vai pedir a skill.");
    }
  }

  let environmentsEnabled = previous?.environments?.enabled === true;
  const missingEnvironments = !previous?.environments || typeof previous.environments.enabled !== "boolean";
  if (args.environments) {
    environmentsEnabled = wantsActive(args.environments);
  } else if (!missingEnvironments && (args.yes || updateMode === "keep" || updateMode === "update")) {
    environmentsEnabled = previous.environments.enabled;
    if (!args.yes && updateMode !== "keep") {
      const current = environmentsEnabled ? "ativo" : "desativado";
      const env = await ask(`Dados sensíveis com environments [${current}]: `, current);
      environmentsEnabled = wantsActive(env);
    }
  } else {
    console.log("\nCom ativo, o AgentSpec guarda credenciais no Cofre de dados sensíveis (environments), no path da rule (padrão: docs/environments/). O cofre pode ter N arquivos, um por grupo, e as skills herdam pelo id local. Com desativado, o framework não gerencia esse cofre. Dá para ligar ou desligar depois, a qualquer momento.");
    const env = await ask("Gerenciar dados sensíveis com environments ativo ou desativado? [desativado]: ", "desativado");
    environmentsEnabled = wantsActive(env);
  }

  const revision = spawnSync("git", ["rev-parse", "HEAD"], { cwd: FRAMEWORK_ROOT, encoding: "utf8" }).stdout.trim();
  const manifest = {
    framework: {
      origin,
      tag: chosenTag,
      revision,
      installedAt: new Date().toISOString(),
    },
    hosts,
    models: { recommendation: modelHint },
    especializacao: spec,
    architectureDocs: {
      enabled: architectureEnabled,
      outputPath: "docs/doc-architecture-technical/",
      archifyVersion: architectureEnabled ? "3.4.0" : null,
    },
    environments: {
      enabled: environmentsEnabled,
      vaultPath: `${resolveEnvironmentsRel(projectRoot)}/`,
      inheritCredentials: environmentsEnabled,
    },
  };
  fs.mkdirSync(path.dirname(manifestPath), { recursive: true });
  fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");

  const alwaysOnBlock = [
    "## AgentSpec",
    "",
    `Hosts: ${hosts.join(", ")}`,
    `Tag: ${manifest.framework.tag}`,
    `QA: ${spec.qaAgent}`,
    `Fixers: ${spec.fixers.map((f) => f.name).join(", ")}`,
    `Documentação de arquitetura: ${architectureEnabled ? "habilitada" : "desabilitada"}`,
    `Dados sensíveis (environments): ${environmentsEnabled ? "ativo" : "desativado"}`,
    "Ciclo: `sim` aprova a etapa. `continuar` inicia a próxima etapa de spec. Depois do plano ou da TaskCard aprovados, o run executa T1…TN sem nova aprovação.",
    "Próximo passo: `/agent-spec-pre-refinement`",
  ].join("\n");
  for (const file of alwaysOnFiles) appendAlwaysOn(path.join(projectRoot, file), alwaysOnBlock);
  applyEnvironments(projectRoot, environmentsEnabled);

  console.log("\nConferência");
  if (previous) console.log(`- versão anterior: ${previous.framework?.tag || "desconhecida"}`);
  console.log(`- hosts: ${hosts.join(", ")}`);
  console.log(`- paths: ${[...new Set(written)].join(", ") || "(preservados)"}`);
  console.log(`- tag: ${manifest.framework.tag}`);
  console.log(`- QA: ${spec.qaAgent}`);
  console.log(`- fixers: ${spec.fixers.map((f) => f.name).join(", ")}`);
  console.log(`- arquitetura: ${architectureEnabled ? "habilitada" : "desabilitada"}`);
  console.log(`- environments: ${environmentsEnabled ? "ativo" : "desativado"}`);
  if (hosts.includes("cursor")) {
    const mirrored = mirrorCustomExecutorsToCursor(projectRoot);
    if (mirrored.length) console.log(`- executor espelhado em .cursor/agents: ${mirrored.map((file) => path.basename(file)).join(", ")}`);
    console.log("- no Cursor, recarregue a janela para o Task registrar os subagentes de .cursor/agents/");
  }
  const hasExecutor = [".claude/agents", ".agents/agents", ".cursor/agents", ".opencode/agents"].some((dir) => {
    const abs = path.join(projectRoot, dir);
    if (!exists(abs)) return false;
    return fs.readdirSync(abs).some((name) => name.endsWith(".md") && !name.startsWith("agent-spec-"));
  });
  if (!hasExecutor) console.log("- falta executor da stack de implementação; veja doc/customization/custom-executor.md");
  console.log("- próximo passo: /agent-spec-pre-refinement");
  ask.close();
}

main().catch((err) => {
  console.error(err.message || err);
  process.exit(1);
});
