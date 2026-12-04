import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import enrich  # noqa: E402
import validate  # noqa: E402
from clean import to_official  # noqa: E402


@pytest.mark.parametrize("latin,cyr", [
    ("o'zbek", "ўзбек"), ("g'isht", "ғишт"), ("yo'l", "йўл"), ("yoz", "ёз"),
    ("is'hoq", "исҳоқ"), ("ma'no", "маъно"), ("e'lon", "эълон"), ("poeziya", "поэзия"),
    ("operatsiya", "операция"), ("obyekt", "объект"), ("poyezd", "поезд"),
    ("qo'shiq", "қўшиқ"), ("shahar", "шаҳар"), ("yulduz", "юлдуз"), ("ming", "минг"),
    ("o'qituvchi", "ўқитувчи"), ("eshik", "эшик"), ("ko'ylak", "кўйлак"),
    ("egri-bugri", "эгри-бугри"),
])
def test_cyrillic(latin, cyr):
    assert enrich.to_cyrillic(to_official(latin)) == cyr


def test_cyrillic_skips_foreign():
    assert enrich.to_cyrillic("château") == ""
    assert enrich.to_cyrillic("barcelona") == ""


@pytest.mark.parametrize("w,expected", [
    ("anvarjon", True), ("abdukarim", True), ("popov", True), ("alimova", True),
    ("miskovich", True), ("boshqirdiston", True), ("málaga", True),
    ("kitob", False), ("dard", False),
])
def test_proper_heuristic(w, expected):
    assert (enrich.proper_reason(w) is not None) == expected


def test_proper_only_outside_wordlist():
    assert enrich.is_proper("anvarjon", {"ot"}, in_wl=False)
    assert not enrich.is_proper("palov", {"ot"}, in_wl=True)
    assert not enrich.is_proper("anvarjon", {"ot", "sifat"}, in_wl=False)


def test_upos_rows():
    rows = enrich.build_rows({"va": {"boglovchi"}, "chunki": {"boglovchi"}, "anvarjon": {"ot"}},
                             {"va": True, "chunki": True, "anvarjon": False}, {},
                             {("chunki", "boglovchi"): "SCONJ"})
    got = {r["lemma_ascii"]: (r["pos"], r["upos"], r["is_proper"]) for r in rows}
    assert got["va"] == ("bogʻlovchi", "CCONJ", "0")
    assert got["chunki"][1] == "SCONJ"
    assert got["anvarjon"] == ("ot", "PROPN", "1")


def test_upos_overrides_match_lexicon():
    lex, _ = enrich.load_curated(ROOT / "data/interim/lemmas_curated.tsv")
    for (w, p) in enrich.load_upos_overrides(ROOT / "data/curation/upos_overrides.tsv"):
        assert p in lex.get(w, set()), (w, p)


def test_processed_file_is_valid():
    assert validate.validate(ROOT / "data/processed/lemmas.tsv") == []


def test_jsonl_matches_tsv():
    lines = (ROOT / "exports/lemmas.jsonl").read_text(encoding="utf-8").splitlines()
    tsv = (ROOT / "data/processed/lemmas.tsv").read_text(encoding="utf-8").splitlines()[1:]
    assert sum(len(json.loads(x)["pos"]) for x in lines) == len(tsv)


def test_outputs_are_up_to_date(tmp_path):
    assert enrich.main(["--out", str(tmp_path)]) == 0
    for rel in ["data/processed/lemmas.tsv", "exports/lemmas.csv", "exports/lemmas.jsonl",
                "reports/enrich_summary.md"]:
        assert (tmp_path / rel).read_bytes() == (ROOT / rel).read_bytes(), (
            f"{rel} eskirgan: `python scripts/build.py` ni qayta ishga tushiring")
