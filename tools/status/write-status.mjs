#!/usr/bin/env node
/**
 * Regrava o índice humano da feature/versão.
 * Specs (padrão): docs/specs/features/{feature}/{version}/status.md
 * Ciclo de testes: docs/plan-tests/features/{feature}/{version}/status.md
 *
 * Uso:
 *   node tools/status/write-status.mjs --root . --feature login --version v1 --init --cycle sdd --done 0 --total 3 --interaction "aguardando aprovação do PRD" --missing "Aprovar PRD"
 *   node tools/status/write-status.mjs --root . --feature login --version v1 --cycle sdd --done 3 --total 12 --interaction "aguardando início do run" --parts "T1:0:3:pendente|T2:0:3:pendente" --missing "Executar T1"
 *   node tools/status/write-status.mjs --root . --feature login --version v1 --scope tests --init --cycle tests --done 0 --total 3 --interaction "ciclo iniciado" --envs web --mode corrigir --next T-01 --parts "T-01:0:1:pendente|T-02:0:1:pendente|T-03:0:1:pendente" --missing "T-01|T-02|T-03"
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
  return String(value || "")
    .split("|")
    .map((s) => s.trim())
    .filter(Boolean);
}

function stampNow() {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")} ${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
}

function percentOf(done, total) {
  return total > 0 ? Math.round((100 * done) / total) : 0;
}

function parseStages(value) {
  return splitList(value).map((item) => {
    const [name, state = "pendente", percent = "0"] = item.split(":");
    return {
      name: name.trim(),
      state: state.trim() || "pendente",
      percent: Number(percent) || 0,
    };
  });
}

function parseParts(value) {
  return splitList(value).map((item) => {
    const bits = item.split(":");
    const id = (bits[0] || "").trim();
    const done = Number(bits[1] || 0);
    const total = Number(bits[2] || 0);
    const current = bits.slice(3).join(":").trim() || "pendente";
    return { id, done, total, current };
  });
}

function defaultStages(cycle, mode) {
  if (cycle === "sdd") return parseStages("PRD:pendente:0|Tech spec:pendente:0|Plano de tasks:pendente:0|Desenvolvimento:pendente:0");
  if (cycle === "minispec") return parseStages("Intent:pendente:0|Scope:pendente:0|Plano de tasks:pendente:0|Desenvolvimento:pendente:0");
  if (cycle === "taskcard") return parseStages("TaskCard:pendente:0|Desenvolvimento:pendente:0");
  if (cycle === "tests") {
    const stages = ["Plano de testes:pendente:0", "Execução:pendente:0"];
    if (mode === "corrigir") stages.push("Correção:pendente:0", "Reteste:pendente:0");
    stages.push("Conclusão:pendente:0");
    return parseStages(stages.join("|"));
  }
  return [];
}

function defaultParts(scope) {
  if (scope === "tests") {
    return [{ id: "aguardando o recorte", done: 0, total: 0, current: "as partes nascem com o plano de testes" }];
  }
  return [{ id: "aguardando o plano", done: 0, total: 0, current: "as partes nascem com o plano" }];
}

function extractTableRows(markdown, header) {
  const lines = String(markdown || "").split(/\r?\n/);
  const start = lines.findIndex((line) => line.trim() === header);
  if (start < 0) return [];
  const rows = [];
  for (let i = start + 2; i < lines.length; i += 1) {
    const line = lines[i].trim();
    if (!line.startsWith("|")) break;
    const cells = line
      .split("|")
      .slice(1, -1)
      .map((cell) => cell.trim());
    if (cells.length) rows.push(cells);
  }
  return rows;
}

function readPrevious(dest) {
  if (!fs.existsSync(dest)) return { stages: [], parts: [] };
  const markdown = fs.readFileSync(dest, "utf8");
  const stages = extractTableRows(markdown, "| Etapa | Estado | Andamento |").map((cells) => ({
    name: cells[0] || "",
    state: cells[1] || "pendente",
    percent: Number(String(cells[2] || "0").replace("%", "")) || 0,
  }));
  const parts = extractTableRows(markdown, "| Parte | Andamento | Etapa corrente |")
    .filter((cells) => cells[0] && cells[0] !== "Total")
    .map((cells) => {
      const match = String(cells[1] || "").match(/\((\d+)\s*\/\s*(\d+)\)/);
      return {
        id: cells[0],
        done: match ? Number(match[1]) : 0,
        total: match ? Number(match[2]) : 0,
        current: cells[2] || "pendente",
      };
    });
  return { stages, parts };
}

function renderStages(stages) {
  const rows = stages.length
    ? stages
    : [{ name: "ciclo", state: "em andamento", percent: 0 }];
  return [
    "| Etapa | Estado | Andamento |",
    "|---|---|---|",
    ...rows.map((stage) => `| ${stage.name} | ${stage.state} | ${stage.percent}% |`),
  ].join("\n");
}

function renderParts(parts, scope) {
  const rows = parts.length ? parts : defaultParts(scope);
  const done = rows.reduce((sum, part) => sum + part.done, 0);
  const total = rows.reduce((sum, part) => sum + part.total, 0);
  const current = rows.find((part) => part.done < part.total)?.current || rows[rows.length - 1]?.current || "pendente";
  const body = rows.map(
    (part) => `| ${part.id} | ${percentOf(part.done, part.total)}% (${part.done} / ${part.total}) | ${part.current} |`,
  );
  body.push(`| Total | ${percentOf(done, total)}% (${done} / ${total}) | ${current} |`);
  return ["| Parte | Andamento | Etapa corrente |", "|---|---|---|", ...body].join("\n");
}

function applyDevelopmentPercent(stages, parts) {
  const done = parts.reduce((sum, part) => sum + part.done, 0);
  const total = parts.reduce((sum, part) => sum + part.total, 0);
  return stages.map((stage) => {
    if (stage.name !== "Desenvolvimento" && stage.name !== "Execução") return stage;
    const percent = percentOf(done, total);
    const state = total === 0 ? stage.state : percent === 100 ? "concluído" : percent > 0 || parts.some((part) => part.current !== "pendente") ? "em andamento" : stage.state;
    return { ...stage, percent: total === 0 ? stage.percent : percent, state };
  });
}

const root = path.resolve(arg("--root", process.cwd()));
const feature = arg("--feature");
const version = arg("--version", "v1");
const scope = (arg("--scope", "specs") || "specs").toLowerCase();
const cycle = (arg("--cycle", scope === "tests" ? "tests" : "") || "").toLowerCase();
const done = Number(arg("--done", arg("--cycle-done", "0")));
const total = Number(arg("--total", arg("--cycle-total", "0")));
const interaction = arg("--interaction", arg("--cycle-interaction", "em andamento"));
const missing = splitList(arg("--missing", arg("--cycle-missing", "")));
const debts = arg("--debts", "");
const envs = arg("--envs", arg("--cycle-envs", ""));
const mode = arg("--mode", arg("--cycle-mode", ""));
const next = arg("--next", arg("--cycle-next", ""));
const lock = arg("--lock", arg("--cycle-lock", ""));
const init = hasFlag("--init");

if (!feature) {
  console.error("Informe --feature");
  process.exit(1);
}

if (scope !== "specs" && scope !== "tests") {
  console.error("Use --scope specs ou --scope tests");
  process.exit(1);
}

const percent = percentOf(done, total);
const stamp = stampNow();
const destDir =
  scope === "tests"
    ? path.join(root, "docs/plan-tests/features", feature, version)
    : path.join(root, "docs/specs/features", feature, version);
fs.mkdirSync(destDir, { recursive: true });
const dest = path.join(destDir, "status.md");
const previous = init ? { stages: [], parts: [] } : readPrevious(dest);

const stagesArg = arg("--stages", "");
const partsArg = arg("--parts", "");
let stages = stagesArg ? parseStages(stagesArg) : previous.stages;
if (!stages.length) stages = defaultStages(cycle, mode);
if (init && stages.length && stages[0].state === "pendente") {
  stages[0] = { ...stages[0], state: "em andamento" };
}
let parts = partsArg ? parseParts(partsArg) : previous.parts;
if (!parts.length) parts = defaultParts(scope);
stages = applyDevelopmentPercent(stages, parts);

if (scope === "tests") {
  let body = `# Status do ciclo de testes — ${feature} / ${version}

## Índice de acompanhamento

| Campo | Valor |
|---|---|
| Andamento | ${percent}% (${done} / ${total}) |
| Última atualização | ${stamp} |
| Interação | ${interaction} |
| Ambientes desta execução | ${envs || "não informado"} |
| Modo do bug | ${mode || "não informado"} |
| Próximo item obrigatório | ${next || "—"} |
`;
  if (lock) body += `| Trava ativa | ${lock} |\n`;
  body += `\n${renderStages(stages)}\n`;
  body += `\n## Índice de Desenvolvimento\n\n${renderParts(parts, scope)}\n`;
  body += `\n## O que falta\n\n`;
  body += missing.length ? missing.map((item) => `- [ ] ${item}`).join("\n") + "\n" : "- (nada pendente)\n";
  fs.writeFileSync(dest, body);
  console.log(dest);
  process.exit(0);
}

let body = `# Status — ${feature} / ${version}

## Índice de acompanhamento

| Campo | Valor |
|---|---|
| Andamento | ${percent}% (${done} / ${total}) |
| Última atualização | ${stamp} |
| Interação | ${interaction} |
`;
if (debts) body += `| Débitos | ${debts} |\n`;
body += `\n${renderStages(stages)}\n`;
body += `\n## Índice de Desenvolvimento\n\n${renderParts(parts, scope)}\n`;
body += `\n## O que falta\n\n`;
body += missing.length ? missing.map((item) => `- [ ] ${item}`).join("\n") + "\n" : "- (nada pendente)\n";

fs.writeFileSync(dest, body);
console.log(dest);
