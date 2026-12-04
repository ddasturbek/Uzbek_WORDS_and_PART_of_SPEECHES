import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import clean  # noqa: E402
import validate  # noqa: E402


@pytest.mark.parametrize("raw,expected", [
    ("so’z", "soʻz"),
    ("moʻ'jiza", "moʻjiza"),
    ("mo''jiza", "moʻjiza"),
    ("ma'no", "maʼno"),
    ("g'o'za", "gʻoʻza"),
    ("tеmur", "temur"),          # kirill "е"
    ("umыvalnik", "umivalnik"),
    ("xavf*", "xavf"),
    ("bedorlanmoq.", "bedorlanmoq"),
    (" jodilamoq", "jodilamoq"),
    ("jo'Valamoq", "joʻvalamoq"),
    ("gsyi̇h", "gsyih"),
])
def test_auto_rules(raw, expected):
    e = clean.Entry(line=0, raw=raw, pos="ot", lemma=raw)
    for _, fn in clean.AUTO_RULES:
        e.apply("x", fn(e.lemma))
    assert clean.to_official(e.lemma) == expected


def test_ascii_roundtrip():
    for w in ["soʻz", "maʼno", "gʻoʻza", "kitob"]:
        assert clean.to_official(clean.to_ascii(w)) == w


def test_manual_fix_split_and_review():
    fixes = {
        "a va b": ("replace", "kelmoq|ketmoq", ""),
        "x1": ("review", "", "aniq emas"),
        "y2": ("drop", "", "o'chirish"),
    }
    rows = [(2, "a va b", "fe'l"), (3, "x1", "ot"), (4, "kelmoq", "fe'l"), (5, "y2", "ot")]
    unique, dups, review, dropped = clean.clean(rows, fixes)
    assert [(e.lemma, e.pos) for e in unique] == [("kelmoq", "fe'l"), ("ketmoq", "fe'l")]
    assert len(dups) == 1
    assert any(r["status"] == "excluded" and r["raw"] == "x1" for r in review)
    assert [e.raw for e in dropped] == ["y2"]
    assert not any(r["raw"] == "y2" for r in review)


def test_duplicates_after_normalisation():
    rows = [(2, "so'z", "ot"), (3, "so’z", "ot"), (4, "so'z", "sifat")]
    unique, dups, _, _ = clean.clean(rows, {})
    assert [(e.lemma, e.pos) for e in unique] == [("soʻz", "ot"), ("soʻz", "sifat")]
    assert len(dups) == 1


def test_interim_file_is_up_to_date(tmp_path):
    """data/interim fayli clean.py ning hozirgi natijasiga teng bo'lishi kerak."""
    assert clean.main(["--out", str(tmp_path)]) == 0
    for rel in ["data/interim/lemmas_clean.tsv", "reports/cleaning_log.tsv",
                "reports/cleaning_summary.md", "review/needs_review.tsv"]:
        assert (tmp_path / rel).read_bytes() == (ROOT / rel).read_bytes(), (
            f"{rel} eskirgan: `python scripts/clean.py` ni qayta ishga tushiring")


def test_validator_catches_errors(tmp_path):
    p = tmp_path / "bad.tsv"
    head = "\t".join(validate.HEADER)
    p.write_text(head + "\n"
                 "so'z\tso'z\tсўз\tot\tNOUN\t0\t1\t\n"
                 "kitob\tkitob\tкитоб\tnoma\tNOUN\t0\t1\t\n"
                 "kitob\tkitob\tкитоб\tnoma\tXX\t0\t2\t\n"
                 "ali\tali\tali\tot\tPROPN\t0\t0\t|\n",
                 encoding="utf-8")
    errs = validate.validate(p)
    for needle in ["ASCII apostrof", "noma'lum so'z turkumi", "takror", "in_wordlist",
                   "UPOS", "PROPN", "kirill", "domain"]:
        assert any(needle in e for e in errs), needle
