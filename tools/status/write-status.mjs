#!/usr/bin/env node
/**
 * Regrava o índice humano da feature/versão.
 * Specs (padrão): docs/specs/features/{feature}/{version}/status.md
 * Ciclo de testes: docs/plan-tests/features/{feature}/{version}/status.md
 *
 * Uso:
 *   node tools/status/write-status.mjs --root . --feature login --version v1 --done 3 --total 11 --interaction "aguardando início do run" --missing "Executar T1|Gate 1 da T1"
 *   node tools/status/write-status.mjs --root . --feature login --version v1 --scope tests --done 2 --total 3 --interaction "Executando T-02" --envs web --mode corrigir --next T-02 --missing "T-02|BUG-001"
 */
import fs from "node:fs";
import path from "node:path";

function arg(name, fallback = "") {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}

function splitList(value) {
  return value.split("|").map((s) => s.trim()).filter(Boolean);
}

function stampNow() {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")} ${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
}

const root = path.resolve(arg("--root", process.cwd()));
const feature = arg("--feature");
const version = arg("--version", "v1");
const scope = (arg("--scope", "specs") || "specs").toLowerCase();
const done = Number(arg("--done", arg("--cycle-done", "0")));
const total = Number(arg("--total", arg("--cycle-total", "0")));
const interaction = arg("--interaction", arg("--cycle-interaction", "em andamento"));
const missing = splitList(arg("--missing", arg("--cycle-missing", "")));
const debts = arg("--debts", "");
const envs = arg("--envs", arg("--cycle-envs", ""));
const mode = arg("--mode", arg("--cycle-mode", ""));
const next = arg("--next", arg("--cycle-next", ""));
const lock = arg("--lock", arg("--cycle-lock", ""));

if (!feature) {
  console.error("Informe --feature");
  process.exit(1);
}

if (scope !== "specs" && scope !== "tests") {
  console.error("Use --scope specs ou --scope tests");
  process.exit(1);
}

const percent = total > 0 ? Math.round((100 * done) / total) : 0;
const stamp = stampNow();

if (scope === "tests") {
  const dir = path.join(root, "docs/plan-tests/features", feature, version);
  fs.mkdirSync(dir, { recursive: true });
  const dest = path.join(dir, "status.md");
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
  body += `\n## O que falta\n\n`;
  body += missing.length ? missing.map((item) => `- [ ] ${item}`).join("\n") + "\n" : "- (nada pendente)\n";
  fs.writeFileSync(dest, body);
  console.log(dest);
  process.exit(0);
}

const dir = path.join(root, "docs/specs/features", feature, version);
fs.mkdirSync(dir, { recursive: true });
const dest = path.join(dir, "status.md");

let body = `# Status — ${feature} / ${version}

## Índice de acompanhamento

| Campo | Valor |
|---|---|
| Andamento | ${percent}% (${done} / ${total}) |
| Última atualização | ${stamp} |
| Interação | ${interaction} |
`;
if (debts) body += `| Débitos | ${debts} |\n`;
body += `\n## O que falta\n\n`;
body += missing.length ? missing.map((item) => `- [ ] ${item}`).join("\n") + "\n" : "- (nada pendente)\n";

fs.writeFileSync(dest, body);
console.log(dest);
