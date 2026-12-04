import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import make_dist  # noqa: E402


def test_versions_consistent():
    v = make_dist.version()
    make_dist.check_versions(v)  # .zenodo.json va CHANGELOG.md
    assert f"**{v}**" in (ROOT / "huggingface/README.md").read_text(encoding="utf-8")
    assert f"version-{v}-" in (ROOT / "README.md").read_text(encoding="utf-8")


def test_zenodo_json():
    z = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
    assert z["license"] == "cc-by-4.0" and z["upload_type"] == "dataset" and z["creators"]


def test_readme_counts_match_data():
    rows = (ROOT / "data/processed/lemmas.tsv").read_text(encoding="utf-8").splitlines()[1:]
    lemmas = {r.split("\t")[1] for r in rows}
    fmt = lambda n: f"{n:,}".replace(",", " ")  # noqa: E731
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert fmt(len(lemmas)) in readme and fmt(len(rows)) in readme
