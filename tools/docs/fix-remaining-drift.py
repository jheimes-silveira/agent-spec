#!/usr/bin/env python3
"""Corrige drift residual após a primeira passagem da proposta 1.2."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "doc"

REPLACEMENTS = [
    ("observability/_run/run-report.md", "observability/qa-observations.md"),
    ("Médios/baixos", "Médios"),
    ("médios e baixos não rejeitam", "só baixos não rejeitam"),
    ("Só há `medios` e/ou `baixos` (sem críticos nem altos)", "Só há `baixos` (sem críticos, altos nem médios)"),
    ("(`medios` e `baixos`)", "(`baixos`)"),
    ("Cada `medio`/`baixo`", "Cada `baixo`"),
    ("(`medium` e `low`)", "(`low`)"),
    ("Cada `medium`/`low`", "Cada `low`"),
    ("cada `medium`/`low`", "cada `low`"),
    ("cada `medio`/`baixo`", "cada `baixo`"),
    ("Não há re-loop por `medium`/`low`", "Não há re-loop por `low`"),
    ("só medium/low", "só low"),
    ("bloqueantes = críticos+altos", "bloqueantes = críticos+altos+médios"),
    ("bloqueantes = critical/high", "bloqueantes = critical/high/medium"),
    ("problemas `MEDIO` e `BAIXO`", "problemas `BAIXO` (e `MEDIO` legado)"),
    ("apenas `medio`/`baixo`", "apenas `baixo`"),
    ("críticos/altos rejeitam e disparam loop; baixos", "críticos, altos e médios rejeitam e disparam loop; só baixos"),
    ("críticos/altos rejeitam (loop), baixos", "críticos, altos e médios rejeitam (loop); só baixos"),
    ("Críticos/altos sempre bloqueiam. Médios viram débito anotado", "Críticos, altos e médios sempre bloqueiam. Só baixos viram débito anotado"),
    ("Críticos/altos sempre rejeitam (loop de correção até 3 tentativas com auto-escalação sonnet→opus). Médios em categorias", "Críticos, altos e médios sempre rejeitam (loop de correção até 3 tentativas com auto-escalação sonnet→opus). Só baixos em categorias"),
    ("críticos/altos detectados pelos gates disparam correção (até 3 tentativas com auto-escalação sonnet→opus). Médios em categorias", "críticos, altos e médios detectados pelos gates disparam correção (até 3 tentativas com auto-escalação sonnet→opus). Só baixos em categorias"),
    ("Médios **não entram no cálculo**", "Médios **bloqueiam e entram no loop**. Só baixos não entram no cálculo"),
]


def rewrite(path: Path) -> bool:
    original = path.read_text(encoding="utf-8")
    text = original
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    if text != original:
        path.write_text(text, encoding="utf-8", newline="\n")
        return True
    return False


def main() -> None:
    changed = 0
    for path in [ROOT / "README.md", *DOC.rglob("*.md")]:
        if rewrite(path):
            changed += 1
            print(path.relative_to(ROOT))
    print(f"arquivos atualizados: {changed}")


if __name__ == "__main__":
    main()
