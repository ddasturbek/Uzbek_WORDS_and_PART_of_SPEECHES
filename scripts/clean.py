#!/usr/bin/env python3
"""Lemma bazasini tozalash (1-bosqich).

Kirish:  data/raw/lemmas_and_poses.tsv   (asl fayl, o'zgartirilmaydi)
         data/manual_fixes.tsv           (qo'lda tasdiqlangan tuzatishlar)
Chiqish: data/interim/lemmas_clean.tsv   (tozalangan baza; 2-bosqich scripts/curate.py uchun kirish)
         reports/cleaning_log.tsv        (har bir o'zgarish: qator, qoida, avval, keyin)
         reports/cleaning_summary.md     (umumiy statistika)
         review/needs_review.tsv         (ko'rib chiqish uchun belgilangan yozuvlar)

manual_fixes.tsv dagi amallar:
  replace  - lemmani `value` ga almashtirish (`a|b` - ikki qatorga ajratish)
  review   - bazaga kiritmaslik, review/needs_review.tsv ga yozish
  drop     - butunlay o'chirish (faqat cleaning_log.tsv ga yoziladi)

Skript deterministik: bir xil kirishdan har doim bir xil chiqish olinadi.
Ishga tushirish:  python scripts/clean.py
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- Belgilar -------------------------------------------------------------

# Rasmiy imlo: oʻ, gʻ uchun U+02BB, tutuq belgisi uchun U+02BC.
OKINA = "ʻ"  # ʻ  MODIFIER LETTER TURNED COMMA
TUTUQ = "ʼ"  # ʼ  MODIFIER LETTER APOSTROPHE

# Barcha apostrofga o'xshash belgilar avval oddiy ' ga keltiriladi.
APOSTROPHE_VARIANTS = {
    "’": "'",  # ’
    "‘": "'",  # ‘
    "ʻ": "'",  # ʻ
    "ʼ": "'",  # ʼ
    "`": "'",  # `
    "´": "'",  # ´
    "ʹ": "'",  # ʹ
}

# Lotin harfiga ko'rinishi bir xil bo'lgan kirill harflari.
CYRILLIC_HOMOGLYPHS = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y",
    "к": "k", "м": "m", "т": "t", "н": "n", "в": "v", "і": "i",
}
# O'zbek lotin imlosidagi odatiy transliteratsiya (rus tilidan o'zlashgan so'zlar).
CYRILLIC_TRANSLIT = {"щ": "sh", "ы": "i"}

UZBEK_ALLOWED = re.compile(r"^[a-z'\- ]+$")
# Chet el (turk, fransuz va b.) joy nomlarida uchraydigan harflar: saqlanadi, belgilanadi.
FOREIGN_LETTERS = set("ğéôîâáëûíóúçşöüñàèäı")
FOREIGN_ALLOWED = re.compile(r"^[a-z'\- " + "".join(sorted(FOREIGN_LETTERS)) + r"]+$")


@dataclass
class Entry:
    line: int
    raw: str
    pos: str
    lemma: str
    changes: list = field(default_factory=list)  # (rule, before, after)

    def apply(self, rule: str, new: str) -> None:
        if new != self.lemma:
            self.changes.append((rule, self.lemma, new))
            self.lemma = new


# --- Avtomatik qoidalar ----------------------------------------------------

def r_strip(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def r_combining(s: str) -> str:
    """Birlashtiruvchi diakritik belgilarni (masalan, U+0307) olib tashlash."""
    s = unicodedata.normalize("NFC", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def r_lower(s: str) -> str:
    return s.lower()


def r_cyrillic(s: str) -> str:
    s = "".join(CYRILLIC_HOMOGLYPHS.get(c, c) for c in s)
    for k, v in CYRILLIC_TRANSLIT.items():
        s = s.replace(k, v)
    return s


def r_apostrophe(s: str) -> str:
    s = "".join(APOSTROPHE_VARIANTS.get(c, c) for c in s)
    return re.sub(r"'{2,}", "'", s)


def r_trailing_junk(s: str) -> str:
    """So'z oxiridagi '.' va '*' belgilarini olib tashlash."""
    return re.sub(r"[.*]+$", "", s)


AUTO_RULES = [
    ("strip_whitespace", r_strip),
    ("remove_combining_marks", r_combining),
    ("lowercase", r_lower),
    ("cyrillic_to_latin", r_cyrillic),
    ("unify_apostrophe", r_apostrophe),
    ("strip_trailing_junk", r_trailing_junk),
]


def to_official(ascii_lemma: str) -> str:
    """ASCII shaklni rasmiy imloga o'tkazish: o' g' -> oʻ gʻ, qolgan ' -> ʼ."""
    s = re.sub(r"([og])'", lambda m: m.group(1) + OKINA, ascii_lemma)
    return s.replace("'", TUTUQ)


def to_ascii(lemma: str) -> str:
    return lemma.replace(OKINA, "'").replace(TUTUQ, "'")


# --- Belgilash (o'chirilmaydi, faqat ko'rib chiqish uchun) ----------------

def flags_for(lemma: str, pos: str) -> list[str]:
    f = []
    if any(c in FOREIGN_LETTERS for c in lemma):
        f.append("foreign_letters")
    if "w" in lemma or re.search(r"c(?!h)", lemma):
        f.append("non_uzbek_letter")
    if len(lemma) <= 2:
        f.append("very_short")
    if " " in lemma:
        f.append("multiword")
    if lemma.startswith(("-", "'")) or lemma.endswith("-"):
        f.append("edge_punctuation")
    if pos == "ot" and lemma.endswith("lar") and len(lemma) > 5:
        f.append("possible_plural")
    if pos != "fe'l" and lemma.endswith(("moq", "mak")) and len(lemma) > 5:
        f.append("verb_suffix_not_verb")
    if pos == "fe'l" and not lemma.endswith(("moq", "mak")):
        f.append("verb_without_moq")
    return f


# --- Asosiy jarayon --------------------------------------------------------

def load_manual_fixes(path: Path) -> dict[str, tuple[str, str, str]]:
    fixes = {}
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
            if row["action"] not in {"replace", "review", "drop"}:
                raise ValueError(f"Noma'lum action: {row}")
            fixes[row["raw_lemma"]] = (row["action"], row["value"] or "", row["note"] or "")
    return fixes


def read_raw(path: Path) -> list[tuple[int, str, str]]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n")
        if header != "Lemma\tPOS":
            raise ValueError(f"Kutilmagan sarlavha: {header!r}")
        for i, line in enumerate(fh, start=2):
            line = line.rstrip("\n")
            if not line:
                continue
            lemma, pos = line.split("\t")
            rows.append((i, lemma, pos))
    return rows


def clean(rows, fixes):
    kept: list[Entry] = []
    review: list[dict] = []
    dropped: list[Entry] = []
    for line, raw, pos in rows:
        pos = pos.strip()
        targets = [raw]
        manual = None
        if raw in fixes:
            action, value, note = fixes[raw]
            if action == "drop":
                e = Entry(line=line, raw=raw, pos=pos, lemma=raw)
                e.changes.append(("manual_drop", raw, ""))
                dropped.append(e)
                continue
            if action == "review":
                review.append(dict(line=line, raw=raw, lemma="", pos=pos,
                                   status="excluded", reason="manual_review", note=note))
                continue
            targets = value.split("|")
            manual = note
        for t in targets:
            e = Entry(line=line, raw=raw, pos=pos, lemma=raw)
            if manual is not None:
                e.apply("manual_fix", t)
            for name, fn in AUTO_RULES:
                e.apply(name, fn(e.lemma))
            if not FOREIGN_ALLOWED.match(e.lemma):
                review.append(dict(line=line, raw=raw, lemma=e.lemma, pos=pos,
                                   status="excluded", reason="invalid_characters",
                                   note="ruxsat etilmagan belgi qoldi"))
                continue
            e.apply("official_orthography", to_official(e.lemma))
            kept.append(e)

    # Takrorlarni olib tashlash (lemma, pos) bo'yicha; birinchisi qoladi.
    seen: OrderedDict[tuple[str, str], Entry] = OrderedDict()
    dups: list[tuple[Entry, Entry]] = []
    for e in kept:
        key = (e.lemma, e.pos)
        if key in seen:
            dups.append((e, seen[key]))
        else:
            seen[key] = e
    unique = list(seen.values())

    for e in unique:
        for fl in flags_for(to_ascii(e.lemma), e.pos):
            review.append(dict(line=e.line, raw=e.raw, lemma=e.lemma, pos=e.pos,
                               status="kept", reason=fl, note=""))
    return unique, dups, review, dropped


def write_outputs(unique, dups, review, dropped, rows, out_root: Path) -> dict:
    (out_root / "data/interim").mkdir(parents=True, exist_ok=True)
    (out_root / "reports").mkdir(parents=True, exist_ok=True)
    (out_root / "review").mkdir(parents=True, exist_ok=True)

    ordered = sorted(unique, key=lambda e: (to_ascii(e.lemma), e.lemma, e.pos))
    with (out_root / "data/interim/lemmas_clean.tsv").open("w", encoding="utf-8", newline="") as fh:
        fh.write("lemma\tlemma_ascii\tpos\n")
        for e in ordered:
            fh.write(f"{e.lemma}\t{to_ascii(e.lemma)}\t{e.pos}\n")

    rule_counts = Counter()
    with (out_root / "reports/cleaning_log.tsv").open("w", encoding="utf-8", newline="") as fh:
        fh.write("raw_line\traw_lemma\tpos\trule\tbefore\tafter\n")
        for e in sorted(unique + [d for d, _ in dups] + dropped, key=lambda e: (e.line, e.lemma)):
            for rule, before, after in e.changes:
                if rule == "official_orthography":
                    rule_counts[rule] += 1
                    continue  # juda ko'p (10 mingdan ortiq), alohida yozilmaydi
                rule_counts[rule] += 1
                fh.write(f"{e.line}\t{e.raw}\t{e.pos}\t{rule}\t{before}\t{after}\n")
        for d, first in dups:
            fh.write(f"{d.line}\t{d.raw}\t{d.pos}\tremove_duplicate\t{d.lemma}\t"
                     f"(={first.line}-qator)\n")

    with (out_root / "review/needs_review.tsv").open("w", encoding="utf-8", newline="") as fh:
        fh.write("raw_line\traw_lemma\tlemma\tpos\tstatus\treason\tnote\n")
        for r in sorted(review, key=lambda r: (r["status"] != "excluded", r["reason"], r["line"])):
            fh.write("\t".join(str(r[k]) for k in
                               ("line", "raw", "lemma", "pos", "status", "reason", "note")) + "\n")

    stats = dict(
        raw_rows=len(rows),
        kept=len(unique),
        duplicates=len(dups),
        dropped=len(dropped),
        excluded=sum(r["status"] == "excluded" for r in review),
        changed_rows=sum(1 for e in unique if any(c[0] != "official_orthography" for c in e.changes)),
        rules=rule_counts,
        flags=Counter(r["reason"] for r in review if r["status"] == "kept"),
        excluded_reasons=Counter(r["reason"] for r in review if r["status"] == "excluded"),
        pos=Counter(e.pos for e in unique),
        unique_lemmas=len({e.lemma for e in unique}),
    )
    write_summary(stats, out_root / "reports/cleaning_summary.md")
    return stats


RULE_DESC = {
    "manual_fix": "Qo'lda tuzatish (`data/manual_fixes.tsv`)",
    "manual_drop": "Qo'lda o'chirish (`data/manual_fixes.tsv`, `drop`)",
    "strip_whitespace": "Ortiqcha bo'sh joylarni olib tashlash",
    "remove_combining_marks": "Birlashtiruvchi diakritik belgilarni olib tashlash",
    "lowercase": "Kichik harfga o'tkazish",
    "cyrillic_to_latin": "Kirill harflarini lotinga almashtirish",
    "unify_apostrophe": "Apostrof variantlarini birxillashtirish",
    "strip_trailing_junk": "Oxiridagi `.` va `*` belgilarini olib tashlash",
    "official_orthography": "Rasmiy imlo: `o'`, `g'` → `oʻ`, `gʻ`; tutuq → `ʼ`",
}


def write_summary(s: dict, path: Path) -> None:
    lines = [
        "# Tozalash hisoboti (1-bosqich)",
        "",
        "Bu fayl `scripts/clean.py` tomonidan avtomatik yaratiladi.",
        "",
        "| Ko'rsatkich | Soni |",
        "|---|---:|",
        f"| Asl fayldagi qatorlar | {s['raw_rows']} |",
        f"| Tozalangan bazadagi qatorlar | {s['kept']} |",
        f"| Noyob lemmalar | {s['unique_lemmas']} |",
        f"| Olib tashlangan takrorlar | {s['duplicates']} |",
        f"| Qo'lda o'chirilgan (`drop`) | {s['dropped']} |",
        f"| Ko'rib chiqish uchun chiqarib tashlangan (`review`) | {s['excluded']} |",
        f"| Imlodan tashqari tuzatilgan qatorlar | {s['changed_rows']} |",
        "",
        "## Qo'llangan qoidalar",
        "",
        "| Qoida | Tavsif | Qo'llanishlar |",
        "|---|---|---:|",
    ]
    for rule, desc in RULE_DESC.items():
        lines.append(f"| `{rule}` | {desc} | {s['rules'].get(rule, 0)} |")
    if s["excluded_reasons"]:
        lines += ["", "## Ko'rib chiqish uchun chiqarib tashlangan yozuvlar", "",
                  "| Sabab | Soni |", "|---|---:|"]
        for k, v in sorted(s["excluded_reasons"].items()):
            lines.append(f"| `{k}` | {v} |")
    lines += ["", "## Ko'rib chiqish uchun belgilangan (bazada qoldi)", "",
              "| Belgi | Soni |", "|---|---:|"]
    for k, v in sorted(s["flags"].items(), key=lambda x: -x[1]):
        lines.append(f"| `{k}` | {v} |")
    lines += ["", "## So'z turkumlari (tozalangandan keyin)", "", "| Turkum | Soni |", "|---|---:|"]
    for k, v in s["pos"].most_common():
        lines.append(f"| {k} | {v} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, default=ROOT / "data/raw/lemmas_and_poses.tsv")
    ap.add_argument("--fixes", type=Path, default=ROOT / "data/manual_fixes.tsv")
    ap.add_argument("--out", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    rows = read_raw(a.raw)
    unique, dups, review, dropped = clean(rows, load_manual_fixes(a.fixes))
    s = write_outputs(unique, dups, review, dropped, rows, a.out)
    print(f"{s['raw_rows']} qator -> {s['kept']} qator "
          f"({s['duplicates']} takror, {s['dropped']} o'chirildi, "
          f"{s['excluded']} ko'rib chiqishga ajratildi)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
