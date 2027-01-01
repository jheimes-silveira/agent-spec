#!/usr/bin/env python3
"""Alinha doc/ à política canônica das skills (proposta 1.2)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "doc"

REPLACEMENTS = [
    (
        "críticos/altos bloqueiam, médios/baixos passam como débito anotado",
        "críticos, altos e médios bloqueiam; só baixos viram débito anotado",
    ),
    (
        "críticos/altos rejeitam; médios/baixos anotam",
        "críticos, altos e médios bloqueiam; só baixos anotam",
    ),
    (
        "críticos/altos rejeitam; médios/baixos viram débito anotado",
        "críticos, altos e médios bloqueiam; só baixos viram débito anotado",
    ),
    (
        "críticos/altos rejeitam (loop); médios/baixos viram débito anotado",
        "críticos, altos e médios bloqueiam (loop); só baixos viram débito anotado",
    ),
    (
        "críticos/altos bloqueiam e disparam loop, médios/baixos viram débito anotado",
        "críticos, altos e médios bloqueiam e disparam loop; só baixos viram débito anotado",
    ),
    (
        "críticos/altos sempre rejeitam (loop de correção); médios/baixos passam",
        "críticos, altos e médios sempre bloqueiam (loop de correção); só baixos passam",
    ),
    (
        "críticos/altos sempre disparam correção; médios/baixos viram débito anotado",
        "críticos, altos e médios sempre disparam correção; só baixos viram débito anotado",
    ),
    (
        "crítico/alto reprova, médio/baixo vira dívida anotada",
        "crítico, alto e médio reprovam; só baixo vira dívida anotada",
    ),
    (
        "crítico/alto reprova; médio/baixo vira dívida anotada",
        "crítico, alto e médio reprovam; só baixo vira dívida anotada",
    ),
    (
        "Bloquear risco real (crítico/alto); anotar dívida de manutenibilidade (médio/baixo).",
        "Bloquear risco real (crítico, alto e médio); anotar só o débito baixo de manutenibilidade.",
    ),
    ("médios/baixos", "baixos"),
    ("medios/baixos", "baixos"),
    ("médio/baixo", "baixo"),
    ("medio/baixo", "baixo"),
    ("débitos médio/baixo", "débitos baixos"),
    ("débitos médios/baixos", "débitos baixos"),
    ("qa-observations.md", "_run/run-report.md"),
    ("shared.qa_observations.path", "shared.run_report.path"),
    (
        "/docs/specs/features/{feature}/{version}/sdd_state.yaml",
        "/docs/specs/features/{feature}/{version}/_run/sdd_state.yaml",
    ),
    (
        "/docs/specs/features/{feature}/{version}/minispec_state.yaml",
        "/docs/specs/features/{feature}/{version}/_run/minispec_state.yaml",
    ),
    (
        "docs/specs/features/{feature}/{version}/sdd_state.yaml",
        "docs/specs/features/{feature}/{version}/_run/sdd_state.yaml",
    ),
    (
        "docs/specs/features/{feature}/{version}/minispec_state.yaml",
        "docs/specs/features/{feature}/{version}/_run/minispec_state.yaml",
    ),
    ("`sdd_state.yaml`", "`_run/sdd_state.yaml`"),
    ("`minispec_state.yaml`", "`_run/minispec_state.yaml`"),
    ("docs/site/docs/", "doc/"),
    ("docs/site/docs", "doc"),
    ("30 skills", "39 skills"),
]


def rewrite(path: Path) -> bool:
    original = path.read_text(encoding="utf-8")
    text = original
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    # Evita duplicar o prefixo _run/ se a substituição de sdd_state já ocorreu
    text = text.replace("_run/_run/", "_run/")
    if text != original:
        path.write_text(text, encoding="utf-8", newline="\n")
        return True
    return False


def main() -> None:
    changed = []
    for path in [ROOT / "README.md", *DOC.rglob("*.md")]:
        if rewrite(path):
            changed.append(str(path.relative_to(ROOT)))
    print(f"arquivos atualizados: {len(changed)}")
    for item in changed:
        print(item)


if __name__ == "__main__":
    main()
