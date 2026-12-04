import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import curate  # noqa: E402
import validate  # noqa: E402


def run(lex, wl=None, closed=None):
    out, log = curate.curate({k: set(v) for k, v in lex.items()}, wl or {}, closed or [])
    return out, {(w, r) for w, r, *_ in log}


def test_verb_stem_removed_unless_in_wordlist():
    out, log = run({"terla": {"ot"}, "terlamoq": {"fe'l"}, "yoz": {"ot"}, "yozmoq": {"fe'l"}},
                   wl={"yoz": {"ot"}})
    assert "terla" not in out and ("terla", "R1_verb_stem") in log
    assert out["yoz"] == {"ot"}  # ro'yxatdagi so'z saqlanadi


def test_mok_typo():
    out, _ = run({"kiyinishmok": {"ot"}, "kiyinishmoq": {"fe'l"}, "irmok": {"ot"}})
    assert "kiyinishmok" not in out
    assert "irmok" in out  # to'g'ri shakli yo'q: faqat ko'rib chiqish ro'yxatiga


def test_plural_and_exception():
    out, _ = run({"gullar": {"ot"}, "gul": {"ot"}, "dollar": {"ot"}, "dol": {"ot"}})
    assert "gullar" not in out and "dollar" in out


def test_short_entries():
    out, _ = run({"bh": {"ot"}, "uy": {"ot"}}, wl={"uy": {"ot"}})
    assert "bh" not in out and "uy" in out


def test_wordlist_removes_spurious_ot_and_adds_pos():
    out, _ = run({"adolatli": {"ot", "sifat"}, "abstrakt": {"ot"}, "aborigen": {"ot"}},
                 wl={"adolatli": {"sifat"}, "abstrakt": {"sifat"}, "aborigen": {"ot", "sifat"}})
    assert out["adolatli"] == {"sifat"}
    assert out["abstrakt"] == {"sifat"}
    assert out["aborigen"] == {"ot", "sifat"}


def test_wordlist_verb_consistency():
    # -ish bilan tugagan so'zga feʼl tegi berilmaydi; -moq feʼlga ot tegi qo'shilmaydi
    out, _ = run({"achinish": {"ot"}, "adiplamoq": {"fe'l"}},
                 wl={"achinish": {"fe'l"}, "adiplamoq": {"fe'l", "ot"}})
    assert out["achinish"] == {"ot"}
    assert out["adiplamoq"] == {"fe'l"}


def test_closed_class_overrides():
    closed = [("va", "set", {"boglovchi"}, ""), ("sen", "set", {"olmosh"}, ""),
              ("menga", "drop", set(), "")]
    out, _ = run({"va": {"ot"}, "menga": {"olmosh"}}, wl={"va": {"ot"}}, closed=closed)
    assert out["va"] == {"boglovchi"}
    assert out["sen"] == {"olmosh"}
    assert "menga" not in out


def test_closed_classes_file_loads():
    rows = curate.load_closed_classes(ROOT / "data/curation/closed_classes.tsv")
    assert len({w for w, *_ in rows}) == len(rows), "takror lemma"


def test_processed_file_is_valid():
    assert validate.validate(ROOT / "data/processed/lemmas.tsv") == []


def test_processed_file_is_up_to_date(tmp_path):
    assert curate.main(["--out", str(tmp_path)]) == 0
    for rel in ["data/processed/lemmas.tsv", "reports/curation_log.tsv",
                "reports/curation_summary.md", "review/curation_review.tsv",
                "review/proper_noun_candidates.tsv"]:
        assert (tmp_path / rel).read_bytes() == (ROOT / rel).read_bytes(), (
            f"{rel} eskirgan: `python scripts/build.py` ni qayta ishga tushiring")
