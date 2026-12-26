#!/usr/bin/env node
/**
 * Recusa fechar o desenvolvimento sem executor e gates.
 *
 * Uso:
 *   node tools/status/assert-execution-close.mjs --root . --feature login --version v1
 *   node tools/status/assert-execution-close.mjs --root . --feature login --version v1 --require-complete
 *   node tools/status/assert-execution-close.mjs --root . --feature login --version v1 --task TC-001
 *   node tools/status/assert-execution-close.mjs --root . --feature login --version v1 --list-invalid
 */
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

function arg(name, fallback = "") {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}

function hasFlag(name) {
  return process.argv.includes(name);
}

function read(file) {
  return fs.existsSync(file) ? fs.readFileSync(file, "utf8") : "";
}

function field(markdown, label) {
  const re = new RegExp(`\\*\\*${label}\\*\\*:\\s*(.+)`, "i");
  const match = String(markdown || "").match(re);
  return match ? match[1].trim() : "";
}

function normalizeStatus(value) {
  return String(value || "")
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase();
}

function isCompleted(status) {
  return normalizeStatus(status).startsWith("conclu");
}

function parseGates(raw) {
  const text = String(raw || "").toLowerCase();
  if (!text || text.includes("qa") && text.includes("tech")) return { qa: true, tech: true, none: false };
  if (text.includes("none")) return { qa: false, tech: false, none: true };
  if (text.includes("qa")) return { qa: true, tech: false, none: false };
  return { qa: true, tech: true, none: false };
}

function listTaskFiles(versionDir) {
  const tasksDir = path.join(versionDir, "tasks");
  if (!fs.existsSync(tasksDir)) return [];
  return fs
    .readdirSync(tasksDir)
    .filter((name) => name.endsWith(".md") && name.toLowerCase() !== "readme.md")
    .map((name) => path.join(tasksDir, name))
    .sort();
}

function taskId(markdown, file) {
  const fromField = field(markdown, "ID");
  if (fromField) return fromField.replace(/`/g, "").trim();
  const base = path.basename(file, ".md");
  const numbered = base.match(/^T(\d+)/i);
  if (numbered) return `T${numbered[1]}`;
  return base;
}

function logId(id) {
  const text = String(id || "").trim();
  if (/^T\d+$/i.test(text)) return text.toUpperCase().replace("T", "T");
  if (/^TC-/i.test(text)) return text;
  return text;
}

function hasLine(report, id, pattern) {
  const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const re = new RegExp(`\\[${escaped}\\]\\s+${pattern}`, "i");
  return re.test(report);
}

function isAgentName(value) {
  const text = String(value || "").trim();
  if (text === "__default__") return true;
  return /^[A-Za-z0-9][A-Za-z0-9._-]*$/.test(text);
}

function executorNameFromReport(report, id) {
  const lines = taskLines(report, id);
  for (const line of lines) {
    const match = line.match(/^executor(?:\s+invocado)?\s*:\s*(.+)$/i);
    if (match && isAgentName(match[1])) return match[1].trim();
  }
  return "";
}

function taskLines(report, id) {
  const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const re = new RegExp(`^\\[${escaped}\\]\\s+(.+)$`, "gim");
  return [...String(report || "").matchAll(re)].map((match) => match[1].trim());
}

function lastVerdict(lines, prefixes) {
  let verdict = "";
  for (const line of lines) {
    for (const prefix of prefixes) {
      const re = new RegExp(`^${prefix}\\s*:\\s*(.+)`, "i");
      const match = line.match(re);
      if (match) verdict = match[1].trim();
    }
  }
  return verdict;
}

function isApproved(verdict) {
  return /^aprovado/i.test(String(verdict || "").normalize("NFD").replace(/\p{M}/gu, ""));
}

function hasExecutorEvidence(report, id) {
  const lines = taskLines(report, id);
  const invoked = lines.filter((line) => /^executor(?:\s+invocado)?\s*:/i.test(line));
  if (invoked.length) return Boolean(executorNameFromReport(report, id));
  const runResolved = /\[run\]\s+executor resolvido:\s*\S+/i.test(report);
  const taskTouched = lines.some((line) =>
    /^(?:re-)?(?:QA|Tech Review|Gate [12]|executada sem gates|staged|— staged)/i.test(line),
  );
  return runResolved && taskTouched;
}

function hasGate1Evidence(report, id) {
  if (hasLine(report, id, "Gate 1: APROVADO")) return true;
  return isApproved(lastVerdict(taskLines(report, id), ["(?:re-)?QA", "Gate 1"]));
}

function hasGate2Evidence(report, id) {
  if (hasLine(report, id, "Gate 2: APROVADO")) return true;
  return isApproved(lastVerdict(taskLines(report, id), ["(?:re-)?Tech Review", "Gate 2"]));
}

function hasNoGatesEvidence(report, id) {
  if (hasLine(report, id, "executada sem gates")) return true;
  const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return new RegExp(`(?:^|\\n)${escaped}\\s+executada sem gates`, "i").test(report);
}

function sameTask(id, wanted) {
  if (!wanted) return true;
  return logId(id) === logId(wanted) || String(id).toLowerCase() === String(wanted).toLowerCase();
}

export function checkExecutionClose({ root, feature, version, requireComplete = false, task = "" }) {
  const errors = [];
  const versionDir = path.join(root, "docs/specs/features", feature, version);
  const reportPath = path.join(versionDir, "_run", "workflow-report.md");
  const wrongReport = path.join(versionDir, "_run", "workflow_report.md");
  const files = listTaskFiles(versionDir);

  if (!files.length) {
    errors.push(`Nenhuma task em ${path.join(versionDir, "tasks")}`);
    return { ok: false, errors, completed: 0, total: 0 };
  }

  if (fs.existsSync(wrongReport) && !fs.existsSync(reportPath)) {
    errors.push("Encontrado _run/workflow_report.md; o nome canônico é _run/workflow-report.md");
  }

  const report = read(reportPath);
  let completed = 0;
  let matched = 0;

  for (const file of files) {
    const markdown = read(file);
    const id = logId(taskId(markdown, file));
    const status = field(markdown, "Status");
    const gates = parseGates(field(markdown, "gates"));
    if (!sameTask(id, task)) {
      if (isCompleted(status)) completed += 1;
      continue;
    }
    matched += 1;
    if (!isCompleted(status)) {
      if (requireComplete) errors.push(`${id} ainda não está Concluído`);
      continue;
    }
    completed += 1;
    if (!report) {
      errors.push(`${id} está Concluído sem _run/workflow-report.md`);
      continue;
    }
    if (!hasExecutorEvidence(report, id)) {
      errors.push(`${id} está Concluído sem [${id}] executor invocado`);
    }
    if (gates.none) {
      if (!hasNoGatesEvidence(report, id)) {
        errors.push(`${id} tem gates: none e falta [${id}] executada sem gates`);
      }
      continue;
    }
    if (gates.qa && !hasGate1Evidence(report, id)) {
      errors.push(`${id} está Concluído sem [${id}] Gate 1: APROVADO`);
    }
    if (gates.tech && !hasGate2Evidence(report, id)) {
      errors.push(`${id} está Concluído sem [${id}] Gate 2: APROVADO`);
    }
  }

  if (task && matched === 0) {
    errors.push(`Task ${task} não encontrada em ${path.join(versionDir, "tasks")}`);
  }

  if (requireComplete && completed !== files.length) {
    errors.push(`Desenvolvimento incompleto: ${completed} / ${files.length} tasks Concluído`);
  }

  return { ok: errors.length === 0, errors, completed, total: files.length };
}

export function listInvalidCompleted({ root, feature, version }) {
  const versionDir = path.join(root, "docs/specs/features", feature, version);
  const invalid = [];
  for (const file of listTaskFiles(versionDir)) {
    const markdown = read(file);
    const id = logId(taskId(markdown, file));
    if (!isCompleted(field(markdown, "Status"))) continue;
    const result = checkExecutionClose({ root, feature, version, task: id });
    if (!result.ok) invalid.push(id);
  }
  return invalid;
}

function isCli() {
  const entry = process.argv[1];
  if (!entry) return false;
  return import.meta.url === pathToFileURL(path.resolve(entry)).href;
}

if (isCli()) {
  const root = path.resolve(arg("--root", process.cwd()));
  const feature = arg("--feature");
  const version = arg("--version", "v1");
  if (!feature) {
    console.error("Informe --feature");
    process.exit(1);
  }
  if (hasFlag("--list-invalid")) {
    const invalid = listInvalidCompleted({ root, feature, version });
    if (invalid.length) {
      console.error("Tasks Concluído sem evidência válida:");
      for (const id of invalid) console.error(`- ${id}`);
      process.exit(1);
    }
    console.log("Nenhuma task Concluído sem evidência de executor e gates");
    process.exit(0);
  }
  const result = checkExecutionClose({
    root,
    feature,
    version,
    requireComplete: hasFlag("--require-complete"),
    task: arg("--task", ""),
  });
  if (!result.ok) {
    console.error("Fechamento de execução recusado:");
    for (const error of result.errors) console.error(`- ${error}`);
    process.exit(1);
  }
  console.log(`Fechamento ok: ${result.completed} / ${result.total} tasks com evidência de executor e gates`);
}
