#!/usr/bin/env python3
"""So'z turkumini aniqlash: avval bazadan qidiradi, topilmasa modeldan taxmin qiladi.

Misol:
  python experiments/predict.py kitob chunki kompyuterlashtirmoq zangori
  python experiments/predict.py --top 3 yangiso'z

Model (harf n-gramm + Logistic Regression) har safar bazadan qayta o'qitiladi (~30 soniya).
"""
from __future__ import annotations

import argparse
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from common import load_lexicon


def normalize(w: str) -> str:
    return re.sub(r"[’‘ʻʼ`]", "'", w.strip().lower())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("words", nargs="+")
    ap.add_argument("--top", type=int, default=2, help="nechta taxmin ko'rsatilsin")
    a = ap.parse_args(argv)

    lex = load_lexicon(include_proper=True)
    words = [normalize(w) for w in a.words]
    unknown = [w for w in words if w not in lex]
    model = None
    if unknown:
        single = {w: p[0] for w, p in load_lexicon(include_proper=False).items() if len(p) == 1}
        X = np.array(list(single))
        y = np.array([single[w] for w in X])
        model = make_pipeline(
            TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 5), sublinear_tf=True, min_df=2),
            LogisticRegression(C=10, max_iter=3000)).fit(X, y)

    for w in words:
        if w in lex:
            print(f"{w}\tbazada: {', '.join(lex[w])}")
            continue
        proba = model.predict_proba([w])[0]
        order = np.argsort(proba)[::-1][:a.top]
        guess = ", ".join(f"{model.classes_[i]} ({proba[i]:.2f})" for i in order)
        print(f"{w}\ttaxmin: {guess}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
