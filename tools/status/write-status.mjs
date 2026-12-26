#!/usr/bin/env node
/**
 * Regrava docs/specs/features/{feature}/{version}/status.md
 * Uso:
 *   node tools/status/write-status.mjs --root . --feature login --version v1 --done 3 --total 11 --interaction "aguardando início do run" --missing "Executar T1|Gate 1 da T1"
 *   node tools/status/write-status.mjs --root . --feature login --version v1 --done 11 --total 11 --interaction "versão concluída" --cycle-done 2 --cycle-total 3 --cycle-interaction "Executando T-02" --cycle-envs web --cycle-mode corrigir --cycle-next T-02 --cycle-missing "T-02|BUG-001"
 */
import fs from "node:fs";
import path from "node:path";

function arg(name, fallback = "") {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}

function hasFlag(name) {
  return process.argv.includes(name);
}

function splitList(value) {
  return value.split("|").map((s) => s.trim()).filter(Boolean);
}

function extractSection(markdown, heading) {
  const start = markdown.indexOf(heading);
  if (start < 0) return "";
  const rest = markdown.slice(start);
  const next = rest.slice(heading.length).search(/\n## /);
  return next < 0 ? rest.trimEnd() + "\n" : rest.slice(0, heading.length + next).trimEnd() + "\n";
}

const root = path.resolve(arg("--root", process.cwd()));
const feature = arg("--feature");
const version = arg("--version", "v1");
const done = Number(arg("--done", "0"));
const total = Number(arg("--total", "0"));
const interaction = arg("--interaction", "em andamento");
const missing = splitList(arg("--missing", ""));
const debts = arg("--debts", "");
const cycleRaw = arg("--cycle", "");
const cycleDone = arg("--cycle-done", "");
const cycleTotal = arg("--cycle-total", "");
const cycleInteraction = arg("--cycle-interaction", "");
const cycleEnvs = arg("--cycle-envs", "");
const cycleMode = arg("--cycle-mode", "");
const cycleNext = arg("--cycle-next", "");
const cycleLock = arg("--cycle-lock", "");
const cycleMissing = splitList(arg("--cycle-missing", ""));
const clearCycle = hasFlag("--clear-cycle");

if (!feature) {
  console.error("Informe --feature");
  process.exit(1);
}

const percent = total > 0 ? Math.round((100 * done) / total) : 0;
const now = new Date();
const stamp = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")} ${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
const dir = path.join(root, "docs/specs/features", feature, version);
fs.mkdirSync(dir, { recursive: true });
const dest = path.join(dir, "status.md");
const previous = fs.existsSync(dest) ? fs.readFileSync(dest, "utf8") : "";

let body = `# Status — ${feature} / ${version}

## Índice de acompanhamento

| Campo | Valor |
|---|---|
| Andamento | ${percent}% (${done} / ${total}) |
| Última atualização | ${stamp} |
| Interação | ${interaction} |
`;
if (debts) body += `| Débitos | ${debts} |\n`;

const structuredCycle = [cycleDone, cycleTotal, cycleInteraction, cycleEnvs, cycleMode, cycleNext, cycleLock]
  .some(Boolean) || cycleMissing.length > 0;

if (!clearCycle) {
  if (structuredCycle) {
    const cDone = Number(cycleDone || "0");
    const cTotal = Number(cycleTotal || "0");
    const cPercent = cTotal > 0 ? Math.round((100 * cDone) / cTotal) : 0;
    body += `
## Ciclo de testes

| Campo | Valor |
|---|---|
| Andamento do ciclo | ${cPercent}% (${cDone} / ${cTotal}) |
| Interação do ciclo | ${cycleInteraction || "em andamento"} |
| Ambientes desta execução | ${cycleEnvs || "não informado"} |
| Modo do bug | ${cycleMode || "não informado"} |
| Próximo item obrigatório | ${cycleNext || "—"} |
`;
    if (cycleLock) body += `| Trava ativa | ${cycleLock} |\n`;
    body += `\n## O que falta no ciclo\n\n`;
    body += cycleMissing.length
      ? cycleMissing.map((item) => `- [ ] ${item}`).join("\n") + "\n"
      : "- (nada pendente no ciclo)\n";
  } else if (cycleRaw) {
    body += `\n## Ciclo de testes\n\n${cycleRaw.trim()}\n`;
  } else if (previous.includes("## Ciclo de testes")) {
    body += `\n${extractSection(previous, "## Ciclo de testes")}`;
    if (previous.includes("## O que falta no ciclo")) {
      body += `\n${extractSection(previous, "## O que falta no ciclo")}`;
    }
  }
}

body += `\n## O que falta\n\n`;
body += missing.length ? missing.map((item) => `- [ ] ${item}`).join("\n") + "\n" : "- (nada pendente)\n";

fs.writeFileSync(dest, body);
console.log(dest);
