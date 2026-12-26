#!/usr/bin/env node
/**
 * Atualiza docs/doc-architecture-technical/ do projeto hospedeiro com a Archify.
 * Uso: node tools/architecture-docs/generate.mjs --root <projeto> [--cycle "SDD login / v1"] [--feature login] [--version v1] [--status-scope specs|tests]
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";

function arg(name, fallback = null) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}

function exists(p) {
  try { fs.accessSync(p); return true; } catch { return false; }
}

function findArchify(root) {
  const candidates = [
    process.env.ARCHIFY_CLI,
    path.join(root, ".agents/skills/archify/bin/archify.mjs"),
    path.join(root, ".claude/skills/archify/bin/archify.mjs"),
    path.join(root, "node_modules/archify/bin/archify.mjs"),
  ].filter(Boolean);
  return candidates.find(exists) || null;
}

function detectLanguage(root) {
  if (exists(path.join(root, "go.mod"))) return "go";
  if (exists(path.join(root, "pom.xml")) || exists(path.join(root, "build.gradle")) || exists(path.join(root, "build.gradle.kts"))) return "java";
  if (exists(path.join(root, "Cargo.toml"))) return "rust";
  if (exists(path.join(root, "pyproject.toml")) || exists(path.join(root, "requirements.txt"))) return "py";
  if (exists(path.join(root, "package.json"))) return "ts";
  return null;
}

function archifyVersion(cli) {
  const skill = path.join(path.dirname(cli), "..", "SKILL.md");
  if (!exists(skill)) return "3.4.0";
  const text = fs.readFileSync(skill, "utf8");
  const match = text.match(/version:\s*"([^"]+)"/);
  if (!match) return "3.4.0";
  return /^\d+\.\d+$/.test(match[1]) ? `${match[1]}.0` : match[1];
}

function topLevelDirs(root) {
  return fs.readdirSync(root, { withFileTypes: true })
    .filter((entry) => entry.isDirectory() && !entry.name.startsWith(".") && !["node_modules", "dist", "build", "coverage", "_site"].includes(entry.name))
    .map((entry) => entry.name)
    .slice(0, 8);
}

function starterArchitecture(root) {
  const dirs = topLevelDirs(root);
  const components = [
    { id: "app", type: "backend", label: "Aplicação", sublabel: path.basename(root) },
    ...dirs.map((name, index) => ({
      id: `dir-${index + 1}`,
      type: name === "docs" ? "database" : "backend",
      label: name,
      sublabel: "pasta do repositório",
    })),
  ];
  const connections = dirs.map((_, index) => ({
    id: `app-dir-${index + 1}`,
    from: "app",
    to: `dir-${index + 1}`,
    label: "contém",
  }));
  return {
    schema_version: 1,
    diagram_type: "architecture",
    meta: {
      title: `Arquitetura de ${path.basename(root)}`,
      locale: "pt-BR",
      output: "architecture.html",
      quality_profile: "standard",
    },
    layout: { mode: "auto" },
    components,
    connections,
  };
}

const root = path.resolve(arg("--root", process.cwd()));
const cycle = arg("--cycle", "ciclo AgentSpec");
const feature = arg("--feature", "");
const version = arg("--version", "");
const manifestPath = path.join(root, ".agent-spec/install.json");
const outDir = path.join(root, "docs/doc-architecture-technical");

if (exists(manifestPath)) {
  const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
  if (manifest.architectureDocs && manifest.architectureDocs.enabled === false) {
    console.log("architectureDocs.enabled=false; nada a gerar.");
    process.exit(0);
  }
}

fs.mkdirSync(outDir, { recursive: true });

const now = new Date();
const stamp = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")} ${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
const revision = spawnSync("git", ["rev-parse", "--short", "HEAD"], { cwd: root, encoding: "utf8" }).stdout.trim();

function writeLast(result, detail, versionLabel = "3.4.0") {
  fs.writeFileSync(
    path.join(outDir, "last-update.md"),
    `# Última atualização\n\n| Campo | Valor |\n|---|---|\n| Quando | ${stamp} |\n| Ciclo | ${cycle} |\n| Commit | ${revision || "indisponível"} |\n| Resultado | ${result} |\n| Detalhe | ${detail} |\n| Archify | ${versionLabel} |\n`,
  );
}

function touchStatus(interaction) {
  if (!feature || !version) return;
  const statusScope = (arg("--status-scope", "specs") || "specs").toLowerCase();
  const statusPath = statusScope === "tests"
    ? path.join(root, "docs/plan-tests/features", feature, version, "status.md")
    : path.join(root, "docs/specs/features", feature, version, "status.md");
  if (!exists(statusPath)) return;
  const current = fs.readFileSync(statusPath, "utf8");
  const next = current.replace(/\| Interação \| (.*) \|/, (_, prev) => {
    const base = String(prev).replace(/;?\s*documentação de arquitetura (não )?atualizada/g, "").trim();
    const value = base ? `${base}; ${interaction}` : interaction;
    return `| Interação | ${value} |`;
  });
  fs.writeFileSync(statusPath, next);
}

const major = Number(process.versions.node.split(".")[0]);
if (major < 18) {
  writeLast("falha", `Node.js ${process.versions.node} abaixo de 18`);
  touchStatus("documentação de arquitetura não atualizada");
  console.error("Node.js 18+ é necessário para a Archify.");
  process.exit(0);
}

const cli = findArchify(root);
if (!cli) {
  writeLast("falha", "skill Archify não encontrada no projeto");
  touchStatus("documentação de arquitetura não atualizada");
  console.error("Archify não encontrada. Instale a skill archify no projeto.");
  process.exit(0);
}
const versionLabel = archifyVersion(cli);

const archJson = path.join(outDir, "architecture.json");
const archHtml = path.join(outDir, "architecture.html");
if (!exists(archJson)) {
  fs.writeFileSync(archJson, JSON.stringify(starterArchitecture(root), null, 2));
} else {
  const current = JSON.parse(fs.readFileSync(archJson, "utf8"));
  const missingPos = (current.components || []).some((c) => !Array.isArray(c.pos));
  if (!current.layout && missingPos) {
    current.layout = { mode: "auto" };
    fs.writeFileSync(archJson, JSON.stringify(current, null, 2));
  }
}

const receiptDir = fs.mkdtempSync(path.join(os.tmpdir(), "agent-spec-archify-receipt-"));
function finalize(quality) {
  return spawnSync(
    process.execPath,
    [cli, "finalize", "architecture", archJson, archHtml, "--quality", quality, "--json", "--repo-root", root, "--receipt", path.join(receiptDir, "architecture.delivery.json"), "--out-dir", receiptDir],
    { cwd: root, encoding: "utf8" },
  );
}

function sweepGeneratedNoise() {
  for (const name of fs.readdirSync(outDir)) {
    if (/^architecture\.(browser-check|delivery|finalize|finalize-summary)\.json$/.test(name)) {
      fs.rmSync(path.join(outDir, name), { force: true });
    }
  }
  const leftover = path.join(outDir, ".archify-analysis");
  if (exists(leftover)) fs.rmSync(leftover, { recursive: true, force: true });
}

let fin = finalize("showcase");
if (fin.status !== 0) fin = finalize("standard");
if (fin.status !== 0) {
  writeLast("falha", "finalize architecture falhou", versionLabel);
  touchStatus("documentação de arquitetura não atualizada");
  sweepGeneratedNoise();
  console.error(fin.stdout || fin.stderr);
  process.exit(0);
}

const lang = detectLanguage(root);
let diagnosisOk = false;
if (lang) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "agent-spec-archify-analysis-"));
  const analysisConfig = path.join(tmp, "analysis.config.json");
  fs.writeFileSync(analysisConfig, JSON.stringify({
    schema_version: 1,
    exclude: [
      "**/node_modules/**",
      "**/dist/**",
      "**/build/**",
      "**/target/**/*.java",
      "**/target/**/*.kt",
      "**/coverage/**",
      "**/*.d.ts",
      "**/venv/**",
      "**/venv-*/**",
      "**/.venv/**",
      "**/site-packages/**",
      "**/__pycache__/**",
      "**/.pytest_cache/**",
      "**/.git/**",
      "**/_archive/**",
      "**/.agents/**",
      "**/.claude/**",
      "**/.opencode/**",
      "**/.agent-spec/**",
      "**/docs/doc-architecture-technical/**",
    ],
  }, null, 2));
  // A CLI 3.4 da Archify aceita só en|zh-CN no diagnóstico. O diagrama usa meta.locale pt-BR.
  const prep = spawnSync(
    process.execPath,
    [cli, "code-analysis", "prepare", root, "--out", tmp, "--language", lang, "--locale", "en", "--ir", archJson, "--config", analysisConfig],
    { cwd: root, encoding: "utf8" },
  );
  const html = path.join(tmp, "analysis/repo.analysis.html");
  if (prep.status === 0 && exists(html)) {
    fs.copyFileSync(html, path.join(outDir, "diagnosis.html"));
    diagnosisOk = true;
  }
}

fs.writeFileSync(
  path.join(outDir, "README.md"),
  `# Documentação técnica de arquitetura

Projeto hospedeiro atualizado ao fim do ciclo ${cycle}.

- Diagrama: [architecture.html](architecture.html)
- Diagnóstico: ${diagnosisOk ? "[diagnosis.html](diagnosis.html)" : "não gerado nesta atualização"}
- Última atualização: ver [last-update.md](last-update.md)

Abra os HTML no navegador. Não é necessário ter a Archify instalada para visualizar.

Gerado com [Archify](https://github.com/tt-a1i/archify) (Apache-2.0).
`,
);

const htmlOk = exists(archHtml);
const diagnosisExpected = Boolean(lang);
const ok = htmlOk && (!diagnosisExpected || diagnosisOk);
writeLast(
  ok ? "ok" : htmlOk ? "parcial" : "falha",
  ok ? "artefatos mínimos gravados" : htmlOk ? "diagnosis.html ausente" : "architecture.html ausente",
  versionLabel,
);
touchStatus(ok ? "documentação de arquitetura atualizada" : "documentação de arquitetura não atualizada");
sweepGeneratedNoise();
console.log(`Documentação de arquitetura atualizada em ${outDir}`);
