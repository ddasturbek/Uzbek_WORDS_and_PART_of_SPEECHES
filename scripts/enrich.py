#!/usr/bin/env python3
"""Bazani boyitish va yakuniy formatga keltirish (3-bosqich).

Kirish:  data/interim/lemmas_curated.tsv    (2-bosqich natijasi, scripts/curate.py)
         paper/dtai2024/uzbek_words.csv     (soha belgilari uchun)
         data/curation/upos_overrides.tsv   (UPOS bo'yicha qo'lda tuzatishlar)
Chiqish: data/processed/lemmas.tsv          (yakuniy baza)
         exports/lemmas.csv                 (xuddi shu jadval, CSV)
         exports/lemmas.jsonl               (har bir lemma bitta JSON qatorida)
         reports/enrich_summary.md          (statistika)

Yakuniy ustunlar:
  lemma           rasmiy lotin imlosi (oʻ, gʻ: U+02BB; tutuq: U+02BC)
  lemma_ascii     oddiy ' bilan
  lemma_cyrillic  kirill yozuvi (avtomatik transliteratsiya)
  pos             an'anaviy o'zbek tili so'z turkumi (rasmiy imloda: feʼl, koʻmakchi, bogʻlovchi)
  upos            Universal Dependencies UPOS tegi
  is_proper       1 - atoqli ot deb avtomatik aniqlangan; 0 - aniqlanmagan
  in_wordlist     1 - maqoladagi so'zlar ro'yxatida bor
  domain          ro'yxatdagi soha belgilari (`|` bilan), masalan: botanika|tibbiyot
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean import FOREIGN_LETTERS, OKINA, TUTUQ, to_official  # noqa: E402
from curate import IGNORED_LABELS, WORDLIST_POS, norm_ascii  # noqa: E402

COLUMNS = ["lemma", "lemma_ascii", "lemma_cyrillic", "pos", "upos",
           "is_proper", "in_wordlist", "domain"]

# Bazadagi ichki teg -> rasmiy imlodagi teg
POS_OFFICIAL = {
    "ot": "ot", "fe'l": "fe" + TUTUQ + "l", "sifat": "sifat", "son": "son",
    "olmosh": "olmosh", "ravish": "ravish", "komakchi": "ko" + OKINA + "makchi",
    "boglovchi": "bog" + OKINA + "lovchi", "yuklama": "yuklama", "modal": "modal",
    "taqlid": "taqlid", "undov": "undov",
}
POS_ORDER = list(POS_OFFICIAL)

# An'anaviy turkum -> UPOS. Izohlar README'da.
UPOS = {
    "ot": "NOUN", "fe'l": "VERB", "sifat": "ADJ", "son": "NUM", "olmosh": "PRON",
    "ravish": "ADV", "komakchi": "ADP", "boglovchi": "CCONJ", "yuklama": "PART",
    "modal": "ADV", "taqlid": "ADV", "undov": "INTJ",
}

# --- Atoqli otlar -----------------------------------------------------------

PROPER_SUFFIXES = (
    "jon", "bek", "beka", "xon", "boy", "oy", "gul", "bibi", "bonu", "niso", "nisa", "qul",
    "xo'ja", "mirza", "ulla", "ullo", "ulloh", "iddin", "uddin", "ali", "nazar", "murod",
    "hoji", "sulton", "poshsha", "oyim", "berdi", "mamat", "quvvat", "botir", "mo'min", "shoh",
    "niyoz", "to'ra", "xol", "toy", "nur", "soat", "vafo", "qo'zi",
    "ovich", "evich", "yevich", "ovna", "evna", "ova", "eva", "yeva", "ov", "ev", "yev",
    "skiy", "skaya", "sky", "ski", "enko", "spor", "obod", "ston", "grad", "burg",
)
PROPER_PREFIXES = ("abdu", "abdul", "muhammad", "mir", "sayid", "said", "xo'ja", "mulla",
                   "nur", "gul", "bek")
_SUFFIX_RE = re.compile("(" + "|".join(sorted(map(re.escape, PROPER_SUFFIXES),
                                              key=len, reverse=True)) + ")$")


def proper_reason(w: str) -> str | None:
    """Atoqli ot belgisini qaytaradi (ASCII lemma uchun) yoki None."""
    if any(c in FOREIGN_LETTERS for c in w):
        return "foreign_letters"
    if "w" in w or re.search(r"c(?!h)", w):
        return "non_uzbek_letter"
    m = _SUFFIX_RE.search(w)
    if m and len(w) - len(m.group(1)) >= 2:
        return "suffix:" + m.group(1)
    for p in PROPER_PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 3:
            return "prefix:" + p
    return None


def is_proper(w: str, poses: set[str], in_wl: bool) -> bool:
    """Faqat so'zlar ro'yxatida yo'q, faqat `ot` deb belgilangan lemmalar tekshiriladi."""
    return not in_wl and poses == {"ot"} and proper_reason(w) is not None


# --- Kirill transliteratsiyasi --------------------------------------------

LAT2CYR = {
    "a": "а", "b": "б", "d": "д", "e": "е", "f": "ф", "g": "г", "h": "ҳ", "i": "и",
    "j": "ж", "k": "к", "l": "л", "m": "м", "n": "н", "o": "о", "p": "п", "q": "қ",
    "r": "р", "s": "с", "t": "т", "u": "у", "v": "в", "x": "х", "y": "й", "z": "з",
    "-": "-", " ": " ",
}
VOWELS = set("aeiou" + "ў")
UZ_CYR_OK = re.compile(r"^[a-zʻʼ\- ]+$")


def to_cyrillic(lemma: str) -> str:
    """Rasmiy lotin imlosidagi lemmani kirillga o'tkazadi.

    O'zbek alifbosidan tashqari harflari bor so'zlar uchun bo'sh satr qaytaradi.
    Ruscha o'zlashmalardagi ц, ь, ъ kabi harflar har doim ham tiklanmaydi.
    """
    if not UZ_CYR_OK.match(lemma) or "w" in lemma or re.search(r"c(?!h)", lemma):
        return ""
    s = lemma
    out = []
    i = 0
    n = len(s)
    while i < n:
        prev = s[i - 1] if i > 0 else ""
        prev_is_vowel = prev in "aeiou" or (prev == OKINA and s[i - 2:i - 1] == "o")
        at_start = i == 0 or prev in " -"
        two, three = s[i:i + 2], s[i:i + 3]
        if three == "yo" + OKINA:
            out.append("йў"); i += 3; continue
        if two == "o" + OKINA:
            out.append("ў"); i += 2; continue
        if two == "g" + OKINA:
            out.append("ғ"); i += 2; continue
        if s[i:i + 3] == "s" + TUTUQ + "h":
            out.append("сҳ"); i += 3; continue
        if two == "sh":
            out.append("ш"); i += 2; continue
        if two == "ch":
            out.append("ч"); i += 2; continue
        if two == "ye":
            # obyekt -> объект; boshqa hollarda е
            out.append("ъе" if prev and not prev_is_vowel and not at_start and prev != TUTUQ else "е")
            i += 2; continue
        if two in ("yo", "yu", "ya"):
            out.append({"yo": "ё", "yu": "ю", "ya": "я"}[two]); i += 2; continue
        if two == "ts" and prev_is_vowel and re.match(r"i[yo]", s[i + 2:i + 4]):
            out.append("ц"); i += 2; continue  # operatsiya -> операция
        c = s[i]
        if c == TUTUQ:
            out.append("ъ")
        elif c == "e":
            out.append("э" if at_start or prev_is_vowel else "е")
        else:
            out.append(LAT2CYR[c])
        i += 1
    return "".join(out)


# --- Ma'lumotlarni yuklash --------------------------------------------------

def load_domains(path: Path) -> dict[str, list[str]]:
    fix = {"dengizchilikvadengizshunoslik": "dengizchilik va dengizshunoslik"}
    out: dict[str, set[str]] = defaultdict(set)
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        next(reader)
        for word, label in reader:
            for part in label.split("|"):
                for item in part.split("&"):
                    item = item.strip()
                    if not item or item in WORDLIST_POS or item in IGNORED_LABELS:
                        continue
                    item = fix.get(item, item)
                    out[norm_ascii(word)].add(to_official(norm_ascii(item)))
    return {w: sorted(d) for w, d in out.items()}


def load_curated(path: Path):
    lex: dict[str, set[str]] = defaultdict(set)
    in_wl: dict[str, bool] = {}
    with path.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
            lex[r["lemma_ascii"]].add(r["pos"])
            in_wl[r["lemma_ascii"]] = r["in_wordlist"] == "1"
    return dict(lex), in_wl


def load_upos_overrides(path: Path) -> dict[tuple[str, str], str]:
    with path.open(encoding="utf-8", newline="") as fh:
        return {(r["lemma"], r["pos"]): r["upos"]
                for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)}


# --- Asosiy jarayon --------------------------------------------------------

def build_rows(lex, in_wl, domains, overrides):
    rows = []
    for w in sorted(lex):
        poses = lex[w]
        proper = is_proper(w, poses, in_wl[w])
        official = to_official(w)
        cyr = to_cyrillic(official)
        dom = "|".join(domains.get(w, [])) if in_wl[w] else ""
        for p in sorted(poses, key=POS_ORDER.index):
            upos = overrides.get((w, p)) or ("PROPN" if proper and p == "ot" else UPOS[p])
            rows.append({
                "lemma": official, "lemma_ascii": w, "lemma_cyrillic": cyr,
                "pos": POS_OFFICIAL[p], "upos": upos, "is_proper": "1" if proper else "0",
                "in_wordlist": "1" if in_wl[w] else "0", "domain": dom,
            })
    return rows


def write_outputs(rows, out_root: Path) -> dict:
    for d in ("data/processed", "exports", "reports"):
        (out_root / d).mkdir(parents=True, exist_ok=True)

    with (out_root / "data/processed/lemmas.tsv").open("w", encoding="utf-8", newline="") as fh:
        fh.write("\t".join(COLUMNS) + "\n")
        for r in rows:
            fh.write("\t".join(r[c] for c in COLUMNS) + "\n")

    with (out_root / "exports/lemmas.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    grouped: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        grouped[r["lemma_ascii"]].append(r)
    with (out_root / "exports/lemmas.jsonl").open("w", encoding="utf-8", newline="") as fh:
        for key in sorted(grouped):
            rs = grouped[key]
            first = rs[0]
            obj = {
                "lemma": first["lemma"], "lemma_ascii": first["lemma_ascii"],
                "lemma_cyrillic": first["lemma_cyrillic"],
                "pos": [r["pos"] for r in rs], "upos": [r["upos"] for r in rs],
                "is_proper": first["is_proper"] == "1",
                "in_wordlist": first["in_wordlist"] == "1",
                "domain": first["domain"].split("|") if first["domain"] else [],
            }
            fh.write(json.dumps(obj, ensure_ascii=False) + "\n")

    lemmas = {r["lemma_ascii"]: r for r in rows}
    stats = dict(
        rows=len(rows), lemmas=len(lemmas),
        pos=Counter(r["pos"] for r in rows), upos=Counter(r["upos"] for r in rows),
        proper=sum(1 for r in lemmas.values() if r["is_proper"] == "1"),
        cyr=sum(1 for r in lemmas.values() if r["lemma_cyrillic"]),
        domain=sum(1 for r in lemmas.values() if r["domain"]),
        domains=Counter(d for r in lemmas.values() for d in r["domain"].split("|") if d),
    )
    write_summary(stats, out_root / "reports/enrich_summary.md")
    return stats


def write_summary(s, path: Path) -> None:
    L = ["# Boyitish hisoboti (3-bosqich)", "",
         "Bu fayl `scripts/enrich.py` tomonidan avtomatik yaratiladi.", "",
         "| Ko'rsatkich | Soni |", "|---|---:|",
         f"| Lemmalar | {s['lemmas']} |",
         f"| (lemma, turkum) qatorlari | {s['rows']} |",
         f"| Atoqli ot deb aniqlangan (`is_proper=1`) | {s['proper']} |",
         f"| Kirill shakli bor | {s['cyr']} |",
         f"| Soha belgisi bor | {s['domain']} |",
         "", "## UPOS", "", "| UPOS | Qatorlar |", "|---|---:|"]
    for k, v in s["upos"].most_common():
        L.append(f"| {k} | {v} |")
    L += ["", "## So'z turkumlari", "", "| Turkum | Qatorlar |", "|---|---:|"]
    for k, v in s["pos"].most_common():
        L.append(f"| {k} | {v} |")
    L += ["", "## Sohalar", "", "| Soha | Lemmalar |", "|---|---:|"]
    for k, v in s["domains"].most_common():
        L.append(f"| {k} | {v} |")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args(argv)
    out = a.out or a.root
    lex, in_wl = load_curated(a.root / "data/interim/lemmas_curated.tsv")
    domains = load_domains(a.root / "paper/dtai2024/uzbek_words.csv")
    overrides = load_upos_overrides(a.root / "data/curation/upos_overrides.tsv")
    missing = [k for k in overrides if k[0] not in lex or k[1] not in lex[k[0]]]
    if missing:
        print(f"Ogohlantirish: upos_overrides.tsv dagi {len(missing)} ta yozuv bazada yo'q: {missing}")
    rows = build_rows(lex, in_wl, domains, overrides)
    s = write_outputs(rows, out)
    print(f"{s['lemmas']} lemma, {s['rows']} qator, {s['proper']} atoqli ot, "
          f"{s['cyr']} kirill shakli")
    return 0


if __name__ == "__main__":
    sys.exit(main())
