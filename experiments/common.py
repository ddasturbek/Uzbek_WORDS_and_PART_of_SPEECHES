"""Tajribalar uchun umumiy yordamchi funksiyalar."""
from __future__ import annotations

import csv
import json
import platform
from pathlib import Path

import numpy as np
import sklearn
from sklearn.metrics import accuracy_score, classification_report, f1_score

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "experiments" / "results"

# Maqoladagi main.py bilan bir xil 12 ta teg
PAPER_POSES = ['Ot', 'Fe’l', 'Sifat', 'Ravish', 'Son', 'Olmosh', 'Bog‘lovchi', 'Ko‘makchi',
               'Yuklama', 'Modal', 'Taqlid', 'Undov']


def load_paper_data():
    """paper/dtai2024/uzbek_words.csv ni main.py dagi kabi filtrlaydi.

    Turkumi yo'q yoki 12 ta turkumdan tashqari yozuvlar chiqarib tashlanadi;
    bir nechta turkumli so'zlarda birinchisi olinadi (maqoladagi kabi).
    """
    words, poses = [], []
    with (ROOT / "paper/dtai2024/uzbek_words.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        next(reader)
        for word, label in reader:
            if not label:
                continue
            first = label.split(" ")[0]
            if first in PAPER_POSES:
                words.append(word)
                poses.append(first)
    return words, poses


def load_lexicon(include_proper: bool = False):
    """data/processed/lemmas.tsv: {lemma_ascii: [turkumlar]}."""
    lex: dict[str, list[str]] = {}
    with (ROOT / "data/processed/lemmas.tsv").open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["is_proper"] == "1" and not include_proper:
                continue
            lex.setdefault(r["lemma_ascii"], []).append(r["pos"])
    return lex


def scores(y_true, y_pred) -> dict:
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "weighted_f1": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
    }


def per_class(y_true, y_pred) -> dict:
    rep = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    return {k: {m: round(float(v[m]), 4) for m in ("precision", "recall", "f1-score", "support")}
            for k, v in rep.items() if isinstance(v, dict) and k not in
            ("macro avg", "weighted avg")}


def environment() -> dict:
    return {"python": platform.python_version(), "scikit-learn": sklearn.__version__,
            "numpy": np.__version__}


def save_json(obj, name: str) -> Path:
    RESULTS.mkdir(parents=True, exist_ok=True)
    p = RESULTS / name
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def pct(x: float) -> str:
    return f"{100 * x:.2f}"
