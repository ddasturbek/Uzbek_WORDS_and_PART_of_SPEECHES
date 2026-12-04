#!/usr/bin/env python3
"""Reliz paketini va Hugging Face papkasini tayyorlash.

Chiqish (git'ga kirmaydi, .gitignore'da):
  dist/uzbek-lemma-pos-lexicon-v<versiya>.zip   GitHub relizi uchun ma'lumotlar arxivi
  dist/huggingface/                             Hugging Face dataset repozitoriysiga yuklanadigan papka

Versiya CITATION.cff dan olinadi. Ishga tushirish:  python scripts/make_dist.py
"""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

DATA_FILES = [
    "data/processed/lemmas.tsv",
    "exports/lemmas.csv",
    "exports/lemmas.jsonl",
    "README.md",
    "CHANGELOG.md",
    "CITATION.cff",
    "LICENSE-DATA.md",
]


def version() -> str:
    m = re.search(r"^version:\s*([\w.\-]+)", (ROOT / "CITATION.cff").read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit("CITATION.cff da version topilmadi")
    return m.group(1)


def check_versions(v: str) -> None:
    zen = (ROOT / ".zenodo.json").read_text(encoding="utf-8")
    log = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    problems = []
    if f'"version": "{v}"' not in zen:
        problems.append(".zenodo.json")
    if f"## [{v}]" not in log:
        problems.append("CHANGELOG.md")
    if problems:
        raise SystemExit(f"Versiya {v} quyidagi fayllarda yo'q: {', '.join(problems)}")


def main() -> int:
    v = version()
    check_versions(v)
    DIST.mkdir(exist_ok=True)

    name = f"uzbek-lemma-pos-lexicon-v{v}"
    zpath = DIST / f"{name}.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for rel in DATA_FILES:
            z.write(ROOT / rel, f"{name}/{rel}")
    print(f"{zpath.relative_to(ROOT)}  ({zpath.stat().st_size / 1e6:.1f} MB)")

    hf = DIST / "huggingface"
    if hf.exists():
        shutil.rmtree(hf)
    hf.mkdir()
    card = (ROOT / "huggingface/README.md").read_text(encoding="utf-8")
    (hf / "README.md").write_text(card, encoding="utf-8")
    shutil.copy(ROOT / "exports/lemmas.csv", hf / "lemmas.csv")
    shutil.copy(ROOT / "exports/lemmas.jsonl", hf / "lemmas.jsonl")
    shutil.copy(ROOT / "data/processed/lemmas.tsv", hf / "lemmas.tsv")
    print(f"{hf.relative_to(ROOT)}/  ({', '.join(sorted(p.name for p in hf.iterdir()))})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
