#!/usr/bin/env python3
"""data/processed/lemmas.tsv faylini tekshirish.

Xatolar topilsa, skript 1 kodi bilan tugaydi (CI shu orqali PR'ni to'xtatadi).
Ishga tushirish:  python scripts/validate.py [fayl]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / "data/processed/lemmas.tsv"

HEADER = ["lemma", "lemma_ascii", "lemma_cyrillic", "pos", "upos",
          "is_proper", "in_wordlist", "domain"]
ALLOWED_POS = {
    "ot", "fe\u02bcl", "sifat", "ravish", "son", "olmosh",
    "ko\u02bbmakchi", "bog\u02bblovchi", "yuklama", "modal", "taqlid", "undov",
}
ALLOWED_UPOS = {"NOUN", "PROPN", "VERB", "ADJ", "ADV", "NUM", "PRON", "ADP",
                "CCONJ", "SCONJ", "PART", "INTJ", "AUX"}
CYR_RE = re.compile(r"^[абвгдеёжзийклмнопрстуфхцчшъэюяўқғҳ\- ]*$")
POS_ORDER = ["ot", "fe\u02bcl", "sifat", "son", "olmosh", "ravish",
             "ko\u02bbmakchi", "bog\u02bblovchi", "yuklama", "modal", "taqlid", "undov"]
FOREIGN = "ğéôîâáëûíóúçşöüñàèäı"
LEMMA_RE = re.compile(r"^[a-z" + FOREIGN + r"ʻʼ](?:[a-z" + FOREIGN + r"ʻʼ\- ]*[a-z" + FOREIGN + r"ʻʼ])?$")


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    else:
        errors.append("fayl yangi qator belgisi bilan tugamagan")
    if not lines or lines[0].split("\t") != HEADER:
        return errors + [f"sarlavha {HEADER} bo'lishi kerak"]

    seen = set()
    prev_key = None
    for n, line in enumerate(lines[1:], start=2):
        cols = line.split("\t")
        if len(cols) != len(HEADER):
            errors.append(f"{n}: ustunlar soni {len(cols)} ({len(HEADER)} bo'lishi kerak)")
            continue
        lemma, ascii_, cyr, pos, upos, proper, in_wl, domain = cols
        for name, val in (("in_wordlist", in_wl), ("is_proper", proper)):
            if val not in {"0", "1"}:
                errors.append(f"{n}: {name} 0 yoki 1 bo'lishi kerak: {val!r}")
        if upos not in ALLOWED_UPOS:
            errors.append(f"{n}: noma'lum UPOS: {upos!r}")
        if upos == "PROPN" and proper != "1":
            errors.append(f"{n}: PROPN faqat is_proper=1 bo'lganda")
        if not CYR_RE.match(cyr):
            errors.append(f"{n}: kirill ustunida ruxsat etilmagan belgi: {cyr!r}")
        if domain and (domain.startswith("|") or domain.endswith("|") or "||" in domain):
            errors.append(f"{n}: domain formati noto'g'ri: {domain!r}")
        if not LEMMA_RE.match(lemma):
            errors.append(f"{n}: ruxsat etilmagan belgi yoki chekka belgi: {lemma!r}")
        if "'" in lemma:
            errors.append(f"{n}: lemma ustunida ASCII apostrof bo'lmasligi kerak: {lemma!r}")
        if re.search(r"[og]ʼ", lemma):
            errors.append(f"{n}: o/g dan keyin ʻ (U+02BB) bo'lishi kerak: {lemma!r}")
        if lemma.replace("ʻ", "'").replace("ʼ", "'") != ascii_:
            errors.append(f"{n}: lemma_ascii mos emas: {lemma!r} / {ascii_!r}")
        if pos not in ALLOWED_POS:
            errors.append(f"{n}: noma'lum so'z turkumi: {pos!r}")
        key = (lemma, pos)
        if key in seen:
            errors.append(f"{n}: takror yozuv: {lemma}\t{pos}")
        seen.add(key)
        sort_key = (ascii_, POS_ORDER.index(pos) if pos in POS_ORDER else 99)
        if prev_key is not None and sort_key < prev_key:
            errors.append(f"{n}: tartib buzilgan (lemma_ascii bo'yicha saralangan bo'lishi kerak)")
        prev_key = sort_key
    return errors


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else DEFAULT
    errors = validate(path)
    for e in errors[:200]:
        print(e)
    if errors:
        print(f"\n{len(errors)} ta xato topildi.")
        return 1
    print(f"{path.name}: xato topilmadi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
