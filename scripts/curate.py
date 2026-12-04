#!/usr/bin/env python3
"""Lemma bazasini lingvistik tuzatish (2-bosqich).

Kirish:  data/interim/lemmas_clean.tsv      (1-bosqich natijasi, scripts/clean.py)
         paper/dtai2024/uzbek_words.csv     (maqoladagi so'zlar ro'yxati: so'z turkumlari va soha belgilari bilan)
         data/curation/closed_classes.tsv   (yopiq turkumlar: qo'lda tuzilgan, eng yuqori ustuvorlik)
Chiqish: data/interim/lemmas_curated.tsv    (3-bosqich scripts/enrich.py uchun kirish)
         reports/curation_log.tsv           (har bir o'zgarish: lemma, qoida, avvalgi va yangi turkumlar)
         reports/curation_summary.md        (umumiy statistika)
         review/curation_review.tsv         (tilshunos ko'rib chiqishi kerak bo'lgan yozuvlar)

Qoidalar quyidagi tartibda qo'llanadi (har biri jurnalga yoziladi):
  R1 verb_stem      - ro'yxatda yo'q va `X+moq` shakli feʼl sifatida bazada bor bo'lgan X o'chiriladi
                      (masalan `terla`, `achin`: bular feʼl o'zagi, lemma emas)
  R2 mok_typo       - `-mok` / `-maq` xatosi, to'g'ri `-moq` / `-mak` shakli bazada bor -> o'chiriladi
  R3 plural         - ro'yxatda yo'q `X+lar`, agar X shu turkum bilan bazada bo'lsa -> o'chiriladi
  R4 too_short      - ro'yxatda yo'q, 1-2 harfli yozuvlar (`bh`, `cm`, `dp` ...) -> o'chiriladi
  R5 wordlist_pos   - so'z ro'yxatda aniq turkum bilan berilgan bo'lsa:
                        * ro'yxatda `ot` bo'lmasa, ortiqcha `ot` tegi olib tashlanadi;
                        * ro'yxatdagi yetishmayotgan turkumlar qo'shiladi.
                      Moslik sharti: feʼl tegi faqat `-moq/-mak` bilan tugaydigan so'zga beriladi,
                      `-moq/-mak` bilan tugaydigan feʼlga boshqa teg qo'shilmaydi.
  R6 closed_class   - data/curation/closed_classes.tsv: `set` (turkumlarni aniq belgilash) yoki
                      `drop` (o'chirish). Bu qoida boshqalaridan keyin keladi va ulardan ustun turadi.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean import to_ascii, to_official  # noqa: E402

POS_TAGS = ["ot", "fe'l", "sifat", "son", "olmosh", "ravish",
            "komakchi", "boglovchi", "yuklama", "modal", "taqlid", "undov"]

# Maqoladagi ro'yxatda ishlatilgan teglar -> bazadagi teglar.
# "Yordamchi so'z" umumiy guruh (ko'makchi/bog'lovchi/yuklama), aniq turkum emas: e'tiborga olinmaydi.
WORDLIST_POS = {
    "Ot": "ot", "Fe’l": "fe'l", "Sifat": "sifat", "Ravish": "ravish", "Son": "son",
    "Olmosh": "olmosh", "Bog‘lovchi": "boglovchi", "Ko‘makchi": "komakchi",
    "Yuklama": "yuklama", "Modal": "modal", "Modal so‘z": "modal", "Taqlid": "taqlid",
    "Taqlid so‘z": "taqlid", "Undov": "undov", "Undov so‘z": "undov",
    "Modal so‘zlar": "modal",
}
IGNORED_LABELS = {"Yordamchi so‘z"}

VERB_END = ("moq", "mak")
# R3 uchun istisnolar: "-lar" qo'shimcha emas, o'zakning bir qismi.
PLURAL_EXCEPTIONS = {"dollar"}

# Atoqli ot nomzodlarini topish uchun qo'shimchalar (faqat ko'rib chiqish ro'yxati uchun).
PROPER_HINT = re.compile(
    r"(jon|bek|xon|boy|oy|gul|bibi|bonu|niso|nisa|qul|xo'ja|mirza|ulla|ullo|iddin|uddin|"
    r"ali|nazar|murod|hoji|sulton|poshsha|oyim|ovich|evich|ovna|evna|ova|eva|ov|ev|"
    r"skiy|skaya|spor|obod|ston)$")


def is_verb_form(w: str) -> bool:
    return w.endswith(VERB_END) and len(w) > 4


def norm_ascii(w: str) -> str:
    return re.sub(r"[’‘ʻʼ`]", "'", w.strip().lower())


def load_wordlist(path: Path) -> dict[str, set[str]]:
    """{lemma_ascii: {turkumlar}}; ro'yxatdagi har bir so'z kalit sifatida bo'ladi (turkumsiz ham)."""
    out: dict[str, set[str]] = defaultdict(set)
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        next(reader)
        for word, label in reader:
            key = norm_ascii(word)
            out[key]  # turkumsiz so'z ham ro'yxatda bor deb hisoblanadi
            for part in label.split("|"):
                for item in part.split("&"):
                    item = item.strip()
                    if item in WORDLIST_POS:
                        out[key].add(WORDLIST_POS[item])
    return dict(out)


def load_lexicon(path: Path) -> dict[str, set[str]]:
    lex: dict[str, set[str]] = defaultdict(set)
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
            lex[row["lemma_ascii"]].add(row["pos"])
    return dict(lex)


def load_closed_classes(path: Path) -> list[tuple[str, str, set[str], str]]:
    rows = []
    with path.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
            pos = {p for p in (r["pos"] or "").split("|") if p}
            if r["action"] not in {"set", "drop"}:
                raise ValueError(f"Noma'lum action: {r}")
            if r["action"] == "set" and (not pos or pos - set(POS_TAGS)):
                raise ValueError(f"Noto'g'ri turkum: {r}")
            rows.append((r["lemma"], r["action"], pos, r["note"] or ""))
    return rows


def consistent(word: str, poses: set[str], current: set[str]) -> set[str]:
    """Feʼl tegini faqat -moq/-mak so'zlarga qoldirish; -moq feʼlga boshqa teg qo'shmaslik."""
    if is_verb_form(word):
        if "fe'l" in poses | current:
            return poses & {"fe'l"}
        return poses
    return poses - {"fe'l"}


def curate(lex: dict[str, set[str]], wl: dict[str, set[str]], closed):
    lex = {w: set(p) for w, p in lex.items()}
    log: list[tuple[str, str, str, str, str]] = []  # lemma, rule, before, after, note
    closed_words = {w for w, *_ in closed}

    def fmt(p):
        return "|".join(sorted(p, key=POS_TAGS.index)) if p else ""

    def change(w, rule, new, note=""):
        old = lex.get(w, set())
        if new == old:
            return
        log.append((w, rule, fmt(old), fmt(new), note))
        if new:
            lex[w] = set(new)
        else:
            lex.pop(w, None)

    verbs = {w for w, p in lex.items() if "fe'l" in p}

    # R1: feʼl o'zaklari
    for w in sorted(lex):
        if w in wl or w in closed_words or is_verb_form(w):
            continue
        for end in VERB_END:
            if w + end in verbs:
                change(w, "R1_verb_stem", set(), f"lemma: {w + end}")
                break

    # R2: -mok / -maq xatolari
    for w in sorted(lex):
        if w in wl:
            continue
        fixed = None
        if w.endswith("mok"):
            fixed = w[:-3] + "moq"
        elif w.endswith("maq"):
            fixed = w[:-3] + "moq" if w[:-3] + "moq" in verbs else w[:-3] + "mak"
        if fixed and fixed in verbs:
            change(w, "R2_mok_typo", set(), f"to'g'ri shakli: {fixed}")

    # R3: ko'plik shakllari
    for w in sorted(lex):
        if w in wl or not w.endswith("lar") or len(w) < 6 or w in PLURAL_EXCEPTIONS:
            continue
        base = w[:-3]
        if base in lex and lex[w] & lex[base]:
            change(w, "R3_plural", lex[w] - lex[base], f"birlik shakli: {base}")

    # R4: juda qisqa, ro'yxatda yo'q yozuvlar
    for w in sorted(lex):
        if len(w) <= 2 and w not in wl and w not in closed_words:
            change(w, "R4_too_short", set())

    # R5: so'zlar ro'yxatidagi turkumlar
    for w in sorted(lex):
        if w in closed_words or w not in wl or not wl[w]:
            continue
        ref = wl[w]
        cur = lex[w]
        new = set(cur)
        if "ot" not in ref and "ot" in cur:
            candidate = (cur - {"ot"}) | consistent(w, ref, cur)
            if candidate:
                new = candidate
        new |= consistent(w, ref - new, new)
        change(w, "R5_wordlist_pos", new, "manba: paper/dtai2024/uzbek_words.csv")

    # R6: yopiq turkumlar (qo'lda tuzilgan ro'yxat)
    for w, action, pos, note in closed:
        if action == "drop":
            if w in lex:
                change(w, "R6_closed_class", set(), note)
        else:
            change(w, "R6_closed_class", pos, note)

    return lex, log


REVIEW_FLAGS = {
    "possible_plural": "-lar bilan tugagan, birlik shakli bazada yo'q yoki turkumi boshqa",
    "verb_suffix_not_verb": "-moq/-mak bilan tugagan, lekin feʼl emas",
    "verb_without_moq": "feʼl, lekin -moq/-mak bilan tugamagan",
    "adjective_suffix_as_noun": "-li/-siz/-iy bilan tugagan, faqat ot; ehtimol sifat",
    "mok_typo_unresolved": "-mok/-maq xatosi, to'g'ri shakli bazada yo'q",
}


def review_flags(w: str, pos: set[str], in_wl: bool) -> list[str]:
    f = []
    if pos == {"ot"} and w.endswith("lar") and len(w) > 5:
        f.append("possible_plural")
    if "fe'l" not in pos and is_verb_form(w):
        f.append("verb_suffix_not_verb")
    if "fe'l" in pos and not is_verb_form(w):
        f.append("verb_without_moq")
    if not in_wl and pos == {"ot"} and re.search(r"(li|siz|iy)$", w) and len(w) > 5:
        f.append("adjective_suffix_as_noun")
    if not in_wl and re.search(r"(mok|maq)$", w):
        f.append("mok_typo_unresolved")
    return f


def write_outputs(lex, before, wl, log, out_root: Path) -> dict:
    for d in ("data/interim", "reports", "review"):
        (out_root / d).mkdir(parents=True, exist_ok=True)

    rows = []
    for w, poses in lex.items():
        official = to_official(w)
        for p in poses:
            rows.append((official, w, p, "1" if w in wl else "0"))
    rows.sort(key=lambda r: (r[1], r[0], r[2]))
    with (out_root / "data/interim/lemmas_curated.tsv").open("w", encoding="utf-8", newline="") as fh:
        fh.write("lemma\tlemma_ascii\tpos\tin_wordlist\n")
        for r in rows:
            fh.write("\t".join(r) + "\n")

    with (out_root / "reports/curation_log.tsv").open("w", encoding="utf-8", newline="") as fh:
        fh.write("lemma\trule\tpos_before\tpos_after\tnote\n")
        for w, rule, a, b, note in log:
            fh.write(f"{to_official(w)}\t{rule}\t{a}\t{b}\t{note}\n")

    review = []
    for w in sorted(lex):
        for fl in review_flags(w, lex[w], w in wl):
            review.append((to_official(w), "|".join(sorted(lex[w])), fl, REVIEW_FLAGS[fl]))
    with (out_root / "review/curation_review.tsv").open("w", encoding="utf-8", newline="") as fh:
        fh.write("lemma\tpos\tflag\tnote\n")
        for r in sorted(review, key=lambda r: (r[2], to_ascii(r[0]))):
            fh.write("\t".join(r) + "\n")

    proper = [w for w in sorted(lex)
              if w not in wl and lex[w] == {"ot"} and PROPER_HINT.search(w)]
    with (out_root / "review/proper_noun_candidates.tsv").open("w", encoding="utf-8", newline="") as fh:
        fh.write("lemma\tlemma_ascii\thint\n")
        for w in proper:
            fh.write(f"{to_official(w)}\t{w}\t{PROPER_HINT.search(w).group(1)}\n")

    def pos_counter(lx):
        return Counter(p for ps in lx.values() for p in ps)

    stats = dict(
        lemmas_before=len(before), lemmas_after=len(lex),
        pairs_before=sum(len(p) for p in before.values()), pairs_after=len(rows),
        rules=Counter(r[1] for r in log),
        removed_lemmas=Counter(r[1] for r in log if r[3] == ""),
        pos_before=pos_counter(before), pos_after=pos_counter(lex),
        in_wl=sum(1 for w in lex if w in wl),
        flags=Counter(r[2] for r in review),
        proper=len(proper),
    )
    write_summary(stats, out_root / "reports/curation_summary.md")
    return stats


RULE_DESC = {
    "R1_verb_stem": "Feʼl o'zagi (`terla` → `terlamoq` bor) — o'chirildi",
    "R2_mok_typo": "`-mok`/`-maq` xatosi, to'g'ri shakli bor — o'chirildi",
    "R3_plural": "`-lar` ko'plik shakli, birlik shakli bor — o'chirildi",
    "R4_too_short": "1–2 harfli, so'zlar ro'yxatida yo'q — o'chirildi",
    "R5_wordlist_pos": "Turkumlar so'zlar ro'yxati asosida tuzatildi",
    "R6_closed_class": "Yopiq turkumlar (`data/curation/closed_classes.tsv`)",
}


def write_summary(s: dict, path: Path) -> None:
    L = [
        "# Lingvistik tuzatish hisoboti (2-bosqich)",
        "",
        "Bu fayl `scripts/curate.py` tomonidan avtomatik yaratiladi.",
        "",
        "| Ko'rsatkich | Avval | Keyin |",
        "|---|---:|---:|",
        f"| Noyob lemmalar | {s['lemmas_before']} | {s['lemmas_after']} |",
        f"| (lemma, turkum) juftlari | {s['pairs_before']} | {s['pairs_after']} |",
        f"| So'zlar ro'yxatida bor lemmalar (`in_wordlist=1`) | | {s['in_wl']} |",
        "",
        "## Qoidalar",
        "",
        "| Qoida | Tavsif | O'zgargan lemmalar | Shundan o'chirilgan |",
        "|---|---|---:|---:|",
    ]
    for r, d in RULE_DESC.items():
        L.append(f"| `{r}` | {d} | {s['rules'].get(r, 0)} | {s['removed_lemmas'].get(r, 0)} |")
    L += ["", "## So'z turkumlari", "", "| Turkum | Avval | Keyin |", "|---|---:|---:|"]
    for p in POS_TAGS:
        L.append(f"| {p} | {s['pos_before'].get(p, 0)} | {s['pos_after'].get(p, 0)} |")
    L += ["", "## Ko'rib chiqish uchun (`review/curation_review.tsv`)", "",
          "| Belgi | Tavsif | Soni |", "|---|---|---:|"]
    for k, d in REVIEW_FLAGS.items():
        L.append(f"| `{k}` | {d} | {s['flags'].get(k, 0)} |")
    L += ["", f"Atoqli ot nomzodlari (`review/proper_noun_candidates.tsv`): {s['proper']} ta. "
          "Ular bazada qoladi; bu ro'yxat 3-bosqichda atoqli otlarni belgilash uchun ishlatiladi."]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT, help="kirish fayllari joylashgan papka")
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args(argv)
    out = a.out or a.root
    before = load_lexicon(a.root / "data/interim/lemmas_clean.tsv")
    wl = load_wordlist(a.root / "paper/dtai2024/uzbek_words.csv")
    closed = load_closed_classes(a.root / "data/curation/closed_classes.tsv")
    lex, log = curate(before, wl, closed)
    s = write_outputs(lex, before, wl, log, out)
    print(f"{s['lemmas_before']} lemma -> {s['lemmas_after']} lemma, "
          f"{s['pairs_before']} juft -> {s['pairs_after']} juft, {len(log)} o'zgarish")
    return 0


if __name__ == "__main__":
    sys.exit(main())
