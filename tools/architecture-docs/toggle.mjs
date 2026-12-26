#!/usr/bin/env node
/**
 * Liga, desliga ou mostra a documentação de arquitetura do projeto hospedeiro.
 * Uso: node tools/architecture-docs/toggle.mjs --root <projeto> [on|off]
 */
import fs from "node:fs";
import path from "node:path";

function arg(name, fallback = null) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}

function exists(p) {
  try { fs.accessSync(p); return true; } catch { return false; }
}

const root = path.resolve(arg("--root", process.cwd()));
const action = (process.argv.slice(2).find((item) => item === "on" || item === "off") || "").toLowerCase();
const manifestPath = path.join(root, ".agent-spec/install.json");

if (!exists(manifestPath)) {
  console.error("Manifesto .agent-spec/install.json não encontrado.");
  process.exit(1);
}

const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
manifest.architectureDocs = manifest.architectureDocs || {
  enabled: false,
  outputPath: "docs/doc-architecture-technical/",
  archifyVersion: null,
};

if (action === "on" || action === "off") {
  const enabled = action === "on";
  manifest.architectureDocs.enabled = enabled;
  manifest.architectureDocs.outputPath = "docs/doc-architecture-technical/";
  if (enabled && !manifest.architectureDocs.archifyVersion) {
    manifest.architectureDocs.archifyVersion = "3.4.0";
  }
  fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");

  const label = enabled ? "habilitada" : "desabilitada";
  for (const file of ["AGENTS.md", "CLAUDE.md", "GEMINI.md"]) {
    const abs = path.join(root, file);
    if (!exists(abs)) continue;
    const current = fs.readFileSync(abs, "utf8");
    if (!/Documentação de arquitetura:/.test(current)) continue;
    fs.writeFileSync(abs, current.replace(/Documentação de arquitetura: .*/g, `Documentação de arquitetura: ${label}`));
  }
}

const enabled = manifest.architectureDocs.enabled === true;
const last = path.join(root, "docs/doc-architecture-technical/last-update.md");
console.log(`estado: ${enabled ? "habilitada" : "desabilitada"}`);
console.log(`path: ${manifest.architectureDocs.outputPath || "docs/doc-architecture-technical/"}`);
console.log(`última atualização: ${exists(last) ? last : "ainda não gerada"}`);
