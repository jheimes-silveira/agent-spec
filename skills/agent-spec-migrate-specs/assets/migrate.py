#!/usr/bin/env python3
"""agent-spec — migração de specs existentes para o NOVO PROCESSO.

Migra cada `docs/specs/features/{feature}/{version}/` para:
  (1) layout `_run/` — artefatos gerados pelo pipeline saem do topo;
  (2) glossário de status PT (APROVADO/PARCIAL/REJEITADO + CRITICO/ALTO/MEDIO/BAIXO)
      DENTRO dos artefatos gerados;
  (3) refs de path antigas atualizadas (inclusive em specs autoradas).

Seguro por padrão: --dry-run (relatório, não escreve). --apply executa.
Idempotente: pula o que já está em `_run/`. Usa `git mv` (fallback os.rename).

Regras canônicas documentadas em ../references/migration-rules.md.
"""
import argparse
import os
import re
import subprocess
import sys
from datetime import datetime

# ---------------------------------------------------------------- relocações
# (path relativo antigo dentro de {version}) -> (novo, dentro de _run/)
FILE_RELOCATIONS = [
    ("qa-observations.md", "_run/run-report.md"),
    (".workflow-report.md", "_run/workflow-report.md"),
    ("rule-candidates.md", "_run/rule-candidates.md"),
    ("test-cases.json", "_run/test-cases.json"),
    (".qa_context.md", "_run/qa_context.md"),
    ("sdd_state.yaml", "_run/sdd_state.yaml"),
    ("minispec_state.yaml", "_run/minispec_state.yaml"),
]
DIR_RELOCATIONS = [("tasks/.tmp", "_run/tmp")]

# arquivos GERADOS (recebem glossário + H1 + path-refs); o resto = spec
# autorada (recebe SÓ path-refs).
GENERATED_BASENAMES = {"run-report.md", "workflow-report.md", "rule-candidates.md"}

# ----------------------------------------------------------------- glossário
VEREDITO = [
    ("approved_with_observations", "APROVADO_COM_OBSERVACOES"),
    ("skipped_qa_rejected", "PULADO_QA_REJEITOU"),
    ("approved", "APROVADO"),
    ("rejected", "REJEITADO"),
    ("partial", "PARCIAL"),
]
SEV = {"critical": "CRITICO", "high": "ALTO", "medium": "MEDIO", "low": "BAIXO"}

# refs de path antigas -> novas (lookbehind evita re-prefixar o que já migrou)
PATHREF = [
    (r"(?<!_run/)tasks/\.tmp", "_run/tmp"),
    (r"(?<!_run/)\.workflow-report\.md", "_run/workflow-report.md"),
    (r"(?<!_run/)\.qa_context\.md", "_run/qa_context.md"),
    (r"(?<!_run/)qa-observations\.md", "_run/run-report.md"),
    (r"(?<!_run/)rule-candidates\.md", "_run/rule-candidates.md"),
    (r"(?<!_run/)test-cases\.json", "_run/test-cases.json"),
    (r"(?<!_run/)sdd_state\.yaml", "_run/sdd_state.yaml"),
    (r"(?<!_run/)minispec_state\.yaml", "_run/minispec_state.yaml"),
]


def rewrite_glossary(text):
    """EN->PT — aplicado SÓ a artefatos GERADOS (run-report/workflow-report/
    rule-candidates), onde `status:` é sempre veredito de gate. Specs autoradas
    (com `status:` de ciclo de vida) NÃO recebem glossário, então não há o que
    proteger aqui. Risco/reasoning_effort não casam (severidade é delimitada/
    ancorada, nunca palavra solta)."""
    # veredito: word-boundary (cobre `status: rejected` de gate, célula `✅ approved`)
    for en, pt in VEREDITO:
        text = re.sub(r"\b" + re.escape(en) + r"\b", pt, text)
    # severidade delimitada: `x`, "x", **x**
    for en, pt in SEV.items():
        for a, b in ((f"`{en}`", f"`{pt}`"), (f'"{en}"', f'"{pt}"'), (f"**{en}**", f"**{pt}**")):
            text = text.replace(a, b)
    # severidade em bloco de débito do run-report: `### D1 · low · ...`
    text = re.sub(
        r"·\s*(critical|high|medium|low)\s*·",
        lambda m: f"· {SEV[m.group(1)]} ·", text)
    # severidade ancorada à palavra severity/last_severity (logs do workflow-report)
    text = re.sub(
        r"\b(severity|last_severity|severity_trigger)(\s*(?:==|=|:)?\s*)(critical|high|medium|low)\b",
        lambda m: m.group(1) + m.group(2) + SEV[m.group(3)], text)
    # enum pipe-separado
    text = text.replace("critical | high | medium | low", "CRITICO | ALTO | MEDIO | BAIXO")
    return text


def rewrite_pathrefs(text):
    for pat, rep in PATHREF:
        text = re.sub(pat, rep, text)
    return text


def rewrite_h1(text):
    return text.replace("# QA & Tech Review — ", "# Relatório do Run — ")


# ------------------------------------------------------------------ git move
def _git_ok(cwd):
    r = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"],
                       cwd=cwd, capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == "true"


def move(src, dst, apply, git, root):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not apply:
        return "move"
    moved = False
    if git:
        # git mv rodado da RAIZ do repo, com paths absolutos (preserva histórico)
        r = subprocess.run(["git", "mv", os.path.abspath(src), os.path.abspath(dst)],
                           cwd=root, capture_output=True, text=True)
        moved = r.returncode == 0
    if not moved:
        os.rename(src, dst)
    return "move"


# ------------------------------------------------------------------ por feature
def discover(root):
    feats = []
    base = os.path.join(root, "docs", "specs", "features")
    if not os.path.isdir(base):
        return feats
    for feature in sorted(os.listdir(base)):
        fdir = os.path.join(base, feature)
        if not os.path.isdir(fdir):
            continue
        for version in sorted(os.listdir(fdir)):
            vdir = os.path.join(fdir, version)
            if os.path.isdir(vdir):
                feats.append(vdir)
    return feats


def has_old_layout(vdir):
    for old, _ in FILE_RELOCATIONS:
        if os.path.exists(os.path.join(vdir, old)):
            return True
    for old, _ in DIR_RELOCATIONS:
        if os.path.isdir(os.path.join(vdir, old)):
            return True
    return False


def _target_relpath(vdir, abs_path):
    """Identidade PÓS-migração de um arquivo (para decidir glossário/H1 de forma
    idêntica em dry-run e apply). Mapeia relocações de arquivo e de diretório."""
    rel = os.path.relpath(abs_path, vdir).replace(os.sep, "/")
    for old, new in FILE_RELOCATIONS:
        if rel == old:
            return new
    for old, new in DIR_RELOCATIONS:
        if rel.startswith(old + "/"):
            return new + rel[len(old):]
    return rel


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def _field(markdown, label):
    match = re.search(rf"\*\*{re.escape(label)}\*\*:\s*(.+)", markdown or "", re.I)
    return match.group(1).strip() if match else ""


def _norm(value):
    return (value or "").strip().lower()


def _is_done(status):
    text = _norm(status)
    return text.startswith("conclu")


def _is_doing(status):
    text = _norm(status)
    return "progresso" in text or text.startswith("em andamento")


def _task_processes(markdown):
    gates = _norm(_field(markdown, "gates"))
    if "none" in gates:
        return 1
    if "qa" in gates and "tech" not in gates:
        return 2
    return 3


def _task_id(markdown, filename):
    raw = _field(markdown, "ID").replace("`", "").strip()
    if raw:
        return raw
    base = os.path.splitext(filename)[0]
    numbered = re.match(r"^T(\d+)", base, re.I)
    return f"T{numbered.group(1)}" if numbered else base


def _close_evidence_ok(vdir, task_files):
    """100% da migração só vale com executor e gates no workflow-report."""
    report = _read(os.path.join(vdir, "_run", "workflow-report.md"))
    if not report or not task_files:
        return False
    for fn in task_files:
        markdown = _read(os.path.join(vdir, "tasks", fn))
        if not _is_done(_field(markdown, "Status")):
            return False
        task_id = _task_id(markdown, fn)
        gates = _norm(_field(markdown, "gates"))
        token = re.escape(task_id)
        if not re.search(rf"\[{token}\]\s+executor(?:\s+invocado)?\s*:", report, re.I):
            if not (
                re.search(r"\[run\]\s+executor resolvido:", report, re.I)
                and re.search(rf"\[{token}\]", report, re.I)
            ):
                return False
        if "none" in gates:
            if not re.search(rf"(?:\[{token}\]|{token})\s+executada sem gates", report, re.I):
                return False
            continue
        if not re.search(rf"\[{token}\]\s+(?:Gate 1|(?:re-)?QA)\s*:\s*aprovado", report, re.I):
            return False
        if "qa" in gates and "tech" not in gates:
            continue
        if not re.search(rf"\[{token}\]\s+(?:Gate 2|(?:re-)?Tech Review)\s*:\s*aprovado", report, re.I):
            return False
    return True


def _task_sort_key(filename):
    numbered = re.match(r"^T(\d+)", filename, re.I)
    if numbered:
        return (0, int(numbered.group(1)), filename.lower())
    return (1, 0, filename.lower())


def _yaml_step_status(text, key):
    if not text:
        return ""
    nested = re.search(
        rf"(?ms)^  {re.escape(key)}:\n(?:    .*\n)*?    status:\s*([^\n#]+)",
        text,
    )
    if nested:
        return nested.group(1).strip().strip("\"'")
    flat = re.search(
        rf"(?ms)^{re.escape(key)}:\n(?:[ \t]+.+\n)*?[ \t]+status:\s*([^\n#]+)",
        text,
    )
    return flat.group(1).strip().strip("\"'") if flat else ""


def _artifact_done(path, yaml_status=""):
    yaml_n = _norm(yaml_status)
    if yaml_n in {"completed", "approved", "aprovado", "concluido", "concluído", "skipped"}:
        return True
    if yaml_n in {"draft", "pending", "rascunho", "in_progress", "em_andamento"}:
        return False
    if not os.path.exists(path):
        return False
    status = _norm(_field(_read(path), "Status"))
    if not status:
        return True
    if any(token in status for token in ("draft", "rascunho", "pendente", "rejeit")):
        return False
    return True


def _legacy_status_body(vdir, feature, version, root="."):
    """Monta um status.md inicial a partir do que já existe na versão."""
    tasks_dir = os.path.join(vdir, "tasks")
    task_files = []
    if os.path.isdir(tasks_dir):
        task_files = sorted(
            (
                fn for fn in os.listdir(tasks_dir)
                if fn.endswith(".md")
                and fn.lower() != "readme.md"
                and os.path.isfile(os.path.join(tasks_dir, fn))
            ),
            key=_task_sort_key,
        )

    sdd_yaml = _read(os.path.join(vdir, "_run", "sdd_state.yaml"))
    mini_yaml = _read(os.path.join(vdir, "_run", "minispec_state.yaml"))
    prd_path = os.path.join(vdir, "prd.md")
    if not os.path.exists(prd_path):
        prd_path = os.path.join(root, "docs", "prds", "features", feature, version, "prd.md")
    tech_path = os.path.join(vdir, "tech_spec.md")
    intent_path = os.path.join(vdir, "intent.md")
    scope_path = os.path.join(vdir, "scope.md")
    plan_path = os.path.join(vdir, "task_plan.md")

    is_sdd = bool(sdd_yaml) or os.path.exists(prd_path) or os.path.exists(tech_path)
    is_mini = (not is_sdd) and (bool(mini_yaml) or os.path.exists(intent_path))

    done = 0
    total = 0
    missing = []
    stages = []

    def add_stage(label, path, yaml_status, missing_label):
        nonlocal done, total
        total += 1
        if _artifact_done(path, yaml_status):
            done += 1
            stages.append((label, "concluído", 100))
        else:
            stages.append((label, "pendente" if not os.path.exists(path) else "em andamento", 0))
            missing.append(missing_label)

    if is_sdd:
        add_stage("PRD", prd_path, _yaml_step_status(sdd_yaml, "prd"), "Aprovar PRD")
        add_stage("Tech spec", tech_path, _yaml_step_status(sdd_yaml, "tech_spec"), "Aprovar tech spec")
    elif is_mini:
        add_stage("Intent", intent_path, _yaml_step_status(mini_yaml, "intent"), "Aprovar intent")
        add_stage("Scope", scope_path, _yaml_step_status(mini_yaml, "scope"), "Aprovar scope")
    elif task_files:
        total += 1
        done += 1
        stages.append(("TaskCard", "concluído", 100))

    parts = []
    part_done = 0
    part_total = 0
    doing_label = "pendente"
    if os.path.exists(plan_path) or task_files:
        plan_yaml = _yaml_step_status(sdd_yaml, "task_plan") or _yaml_step_status(mini_yaml, "task_plan") or _yaml_step_status(mini_yaml, "tasks")
        add_stage("Plano de tasks", plan_path, plan_yaml, "Gerar plano de tasks")
        for fn in task_files:
            markdown = _read(os.path.join(tasks_dir, fn))
            task_id = _task_id(markdown, fn)
            processes = _task_processes(markdown)
            status = _field(markdown, "Status")
            total += processes
            part_total += processes
            if _is_done(status):
                done += processes
                part_done += processes
                parts.append((task_id, processes, processes, "concluído"))
            elif _is_doing(status):
                parts.append((task_id, 1 if processes else 0, processes, "em progresso"))
                part_done += 1 if processes else 0
                done += 1 if processes else 0
                missing.append(f"Concluir {task_id}")
                doing_label = f"em progresso {task_id}"
            else:
                parts.append((task_id, 0, processes, "pendente"))
                missing.append(f"Executar {task_id}")

    if total == 0:
        total = 1
        missing.append("Recalcular andamento no próximo avanço da feature")

    disk_complete = bool(task_files and part_total and part_done == part_total)
    evidence_ok = disk_complete and _close_evidence_ok(vdir, task_files)
    if disk_complete and not evidence_ok:
        missing.append("Conferir evidência de executor e gates em _run/workflow-report.md")

    percent = round(100 * done / total)
    if disk_complete and not evidence_ok and percent >= 100:
        percent = 99
    dev_percent = round(100 * part_done / part_total) if part_total else 0
    if not task_files:
        stages.append(("Desenvolvimento", "pendente", 0))
    elif evidence_ok:
        stages.append(("Desenvolvimento", "concluído", 100))
    elif disk_complete or part_done or any(p[3] != "pendente" for p in parts):
        stages.append(("Desenvolvimento", "em andamento", 99 if disk_complete and not evidence_ok else dev_percent))
    else:
        stages.append(("Desenvolvimento", "pendente", 0))

    missing_block = "\n".join(f"- [ ] {item}" for item in missing) if missing else "- (nada pendente)"
    stage_rows = "\n".join(f"| {name} | {state} | {pct}% |" for name, state, pct in stages)
    if parts:
        part_rows = []
        for task_id, p_done, p_total, current in parts:
            pct = round(100 * p_done / p_total) if p_total else 0
            part_rows.append(f"| {task_id} | {pct}% ({p_done} / {p_total}) | {current} |")
        current = doing_label if doing_label != "pendente" else (
            "concluído" if evidence_ok else ("em andamento" if disk_complete else "pendente")
        )
        part_rows.append(
            f"| Total | {dev_percent}% ({part_done} / {part_total}) | {current} |"
        )
        parts_block = "\n".join(part_rows)
    else:
        parts_block = (
            "| aguardando o plano | 0% (0 / 0) | as partes nascem com o plano |\n"
            "| Total | 0% (0 / 0) | as partes nascem com o plano |"
        )

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    interaction = (
        "versão concluída"
        if evidence_ok
        else (
            "versão concluída no disco; conferir evidência de executor e gates antes de oferecer o teste real"
            if disk_complete
            else "status criado na migração a partir das tasks em disco"
        )
    )

    return (
        f"# Status — {feature} / {version}\n\n"
        "## Índice de acompanhamento\n\n"
        "| Campo | Valor |\n|---|---|\n"
        f"| Andamento | {percent}% ({done} / {total}) |\n"
        f"| Última atualização | {stamp} |\n"
        f"| Interação | {interaction} |\n\n"
        "| Etapa | Estado | Andamento |\n|---|---|---|\n"
        f"{stage_rows}\n\n"
        "## Índice de Desenvolvimento\n\n"
        "| Parte | Andamento | Etapa corrente |\n|---|---|---|\n"
        f"{parts_block}\n\n"
        f"## O que falta\n\n{missing_block}\n"
    )


def migrate_feature(vdir, apply, git, log, root):
    rel = vdir
    actions = {"moved": [], "rewritten": [], "skipped": []}

    # 1) reescrita de conteúdo PRIMEIRO (decidida pela identidade-alvo), depois
    #    a relocação move o arquivo já corrigido. dry-run e apply: mesma lógica.
    for dirpath, dirnames, filenames in os.walk(vdir):
        if "_run" in dirpath.split(os.sep) and "tmp" in dirpath.split(os.sep):
            pass  # tmp efêmero ainda recebe pathrefs; sem tratamento especial
        for fn in filenames:
            if not fn.endswith((".md", ".json", ".yaml")):
                continue
            p = os.path.join(dirpath, fn)
            target = _target_relpath(vdir, p)
            target_base = target.rsplit("/", 1)[-1]
            with open(p, encoding="utf-8") as f:
                orig = f.read()
            new = rewrite_pathrefs(orig)
            if target.startswith("_run/") and target_base in GENERATED_BASENAMES:
                new = rewrite_glossary(new)
                if target_base == "run-report.md":
                    new = rewrite_h1(new)
            if new != orig:
                actions["rewritten"].append(os.path.relpath(p, vdir) + f"  (→ {target})")
                if apply:
                    with open(p, "w", encoding="utf-8") as f:
                        f.write(new)

    # 2) relocações de arquivo (git mv do arquivo já reescrito)
    for old, new in FILE_RELOCATIONS:
        src, dst = os.path.join(vdir, old), os.path.join(vdir, new)
        if not os.path.exists(src):
            continue
        if os.path.exists(dst):
            actions["skipped"].append(f"{old} (destino já existe)")
            continue
        move(src, dst, apply, git, root)
        actions["moved"].append(f"{old} → {new}")

    # 3) relocação de diretório (.tmp)
    for old, new in DIR_RELOCATIONS:
        src, dst = os.path.join(vdir, old), os.path.join(vdir, new)
        if not os.path.isdir(src):
            continue
        if os.path.exists(dst):
            actions["skipped"].append(f"{old}/ (destino já existe)")
            continue
        move(src, dst, apply, git, root)
        actions["moved"].append(f"{old}/ → {new}/")

    status_path = os.path.join(vdir, "status.md")
    if not os.path.exists(status_path):
        feature = os.path.basename(os.path.dirname(vdir))
        version = os.path.basename(vdir)
        body = _legacy_status_body(vdir, feature, version, root)
        if apply:
            with open(status_path, "w", encoding="utf-8") as fh:
                fh.write(body)
        actions["rewritten"].append("status.md (criar índice humano)")

    # relatório por feature
    if actions["moved"] or actions["rewritten"] or actions["skipped"]:
        log.append(f"\n### {rel}")
        for m in actions["moved"]:
            log.append(f"    mv   {m}")
        for r in actions["rewritten"]:
            log.append(f"    edit {r}")
        for s in actions["skipped"]:
            log.append(f"    skip {s}")
    return actions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="raiz do projeto host")
    ap.add_argument("--apply", action="store_true", help="executa (padrão: dry-run)")
    ap.add_argument("--feature", default=None, help="migrar só um {version} dir específico")
    args = ap.parse_args()

    apply = args.apply
    git = _git_ok(args.root)
    mode = "APPLY" if apply else "DRY-RUN (nada escrito)"
    print(f"=== agent-spec migrate-specs — {mode} | git mv: {git} ===")

    if args.feature:
        feats = [args.feature]
    else:
        feats = discover(args.root)

    if not feats:
        print("Nenhuma feature em docs/specs/features/**. Nada a migrar.")
        return 0

    log, total_mv, total_ed, pending = [], 0, 0, 0
    for vdir in feats:
        if not has_old_layout(vdir) and not args.feature:
            # já migrado (ou nunca rodou) — checa se ainda há refs/glossário a corrigir
            pass
        a = migrate_feature(vdir, apply, git, log, args.root)
        total_mv += len(a["moved"])
        total_ed += len(a["rewritten"])
        if a["moved"] or a["rewritten"]:
            pending += 1

    print("\n".join(log) if log else "  Tudo já no novo processo. Nada a fazer.")
    print(f"\n=== {pending} feature(s) | {total_mv} relocação(ões) | {total_ed} arquivo(s) reescrito(s) ===")
    if not apply and (total_mv or total_ed):
        print("Revise acima e rode com --apply para executar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
