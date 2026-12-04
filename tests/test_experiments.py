import sys
from pathlib import Path

import pytest

pytest.importorskip("sklearn")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))

import common  # noqa: E402
from lexicon_models import SuffixRules  # noqa: E402


def test_paper_data_matches_paper():
    words, poses = common.load_paper_data()
    assert len(words) == 62409  # maqolada: 62 409 ta turkumi bor so'z
    assert poses.count("Ot") == 36142


def test_lexicon_loader_excludes_proper():
    lex = common.load_lexicon()
    full = common.load_lexicon(include_proper=True)
    assert len(full) > len(lex)
    assert "anvarjon" in full and "anvarjon" not in lex


def test_suffix_rules():
    m = SuffixRules().fit(["a"], ["ot"])
    assert list(m.predict(["kelmoq", "aqlli", "kitob"])) == ["feʼl", "sifat", "ot"]
