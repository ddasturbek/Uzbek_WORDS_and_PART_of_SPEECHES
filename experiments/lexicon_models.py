#!/usr/bin/env python3
"""Tozalangan baza (data/processed/lemmas.tsv) ustida lemmaning so'z turkumini bashorat qilish.

Vazifa: lemma yozilishiga qarab uning so'z turkumini aniqlash (kontekstsiz, so'z darajasida).
Bu lug'atda yo'q yangi so'zlarga dastlabki teg berish uchun foydali.

Sozlama:
  * atoqli otlar (is_proper=1) chiqarib tashlanadi;
  * asosiy baholash: bitta turkumli lemmalar, 5 karrali stratifikatsiyalangan kross-validatsiya;
  * qo'shimcha baholash: bir nechta turkumli lemmalar. Bashorat ulardan biriga to'g'ri kelsa,
    to'g'ri deb hisoblanadi ("any-match").

Ishga tushirish:  python experiments/lexicon_models.py
Natija:           experiments/results/lexicon_models.json va .md
"""
from __future__ import annotations

import re
import time
from collections import Counter

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

from common import RESULTS, environment, load_lexicon, pct, per_class, save_json, scores

SEED = 42


class SuffixRules(BaseEstimator, ClassifierMixin):
    """Oddiy qoidalar: qo'shimchaga qarab turkum. Taqqoslash uchun bazaviy model."""

    RULES = [
        (r"(moq|mak)$", "feʼl"),
        (r"(li|siz|iy|viy|simon|dor|kor|chan|kash|parvar)$", "sifat"),
        (r"(larcha|ona|cha|lab|an)$", "ravish"),
        (r"(inchi|ta|tadan|ov|ovlon)$", "son"),
    ]

    def fit(self, X, y):
        self.classes_ = np.array(sorted(set(y)))
        return self

    def predict(self, X):
        out = []
        for w in X:
            for pat, tag in self.RULES:
                if re.search(pat, w):
                    out.append(tag)
                    break
            else:
                out.append("ot")
        return np.array(out)


def char_vectorizer():
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 5), sublinear_tf=True, min_df=2)


def models():
    return {
        "Majority baseline": DummyClassifier(strategy="most_frequent"),
        "Suffix rules": SuffixRules(),
        "Char n-gram + Naive Bayes": make_pipeline(char_vectorizer(), MultinomialNB(alpha=0.1)),
        "Char n-gram + Logistic Regression": make_pipeline(
            char_vectorizer(), LogisticRegression(C=10, max_iter=3000)),
        "Char n-gram + Logistic Regression (balanced)": make_pipeline(
            char_vectorizer(), LogisticRegression(C=10, max_iter=3000, class_weight="balanced")),
        "Char n-gram + Linear SVM": make_pipeline(char_vectorizer(), LinearSVC(C=0.5)),
    }


def main() -> int:
    lex = load_lexicon(include_proper=False)
    single = {w: p[0] for w, p in lex.items() if len(p) == 1}
    multi = {w: set(p) for w, p in lex.items() if len(p) > 1}
    X = np.array(list(single))
    y = np.array([single[w] for w in X])

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    folds = list(skf.split(X, y))
    results, oof = {}, {}
    for name, model in models().items():
        t = time.time()
        fold_scores = []
        pred = np.empty(len(y), dtype=object)
        for tr, te in folds:
            model.fit(X[tr], y[tr])
            pred[te] = model.predict(X[te])
            fold_scores.append(scores(y[te], pred[te]))
        agg = {m: {"mean": round(float(np.mean([f[m] for f in fold_scores])), 4),
                   "std": round(float(np.std([f[m] for f in fold_scores])), 4)}
               for m in fold_scores[0]}
        agg["seconds"] = round(time.time() - t, 1)
        results[name] = agg
        oof[name] = pred
        print(f"{name:45s} acc={pct(agg['accuracy']['mean'])}  macroF1={agg['macro_f1']['mean']:.3f}")

    best = max((n for n in results if n.startswith("Char")),
               key=lambda n: results[n]["macro_f1"]["mean"])
    labels = [l for l, _ in Counter(y).most_common()]
    cm = confusion_matrix(y, oof[best], labels=labels)

    # Bir nechta turkumli lemmalar: barcha bitta turkumli lemmalarda o'qitib, bashorat qilish
    final = models()[best].fit(X, y)
    mw = sorted(multi)
    mp = final.predict(np.array(mw)) if mw else []
    any_match = float(np.mean([p in multi[w] for w, p in zip(mw, mp)])) if mw else 0.0

    out = {
        "data": {
            "source": "data/processed/lemmas.tsv (is_proper=0)",
            "single_pos_lemmas": len(single), "multi_pos_lemmas": len(multi),
            "label_distribution": dict(Counter(y).most_common()),
            "cv": f"StratifiedKFold(n_splits=5, shuffle=True, random_state={SEED})",
        },
        "results": results,
        "best_model": best,
        "best_per_class": per_class(y, oof[best]),
        "confusion_matrix": {"labels": labels, "matrix": cm.tolist()},
        "multi_pos_any_match_accuracy": round(any_match, 4),
        "environment": environment(),
    }
    save_json(out, "lexicon_models.json")
    write_markdown(out)
    return 0


def write_markdown(o) -> None:
    d = o["data"]
    L = ["# Yangi baza ustida so'z turkumini bashorat qilish", "",
         "`experiments/lexicon_models.py` tomonidan avtomatik yaratilgan.", "",
         f"Maʼlumot: {d['source']}. Bitta turkumli lemmalar: {d['single_pos_lemmas']}, "
         f"bir nechta turkumli lemmalar: {d['multi_pos_lemmas']}. Baholash: {d['cv']}.", "",
         "## Natijalar (5 karrali kross-validatsiya, o'rtacha ± standart chetlanish)", "",
         "| Model | Aniqlik (%) | Macro-F1 | Weighted-F1 |", "|---|---:|---:|---:|"]
    for name, r in o["results"].items():
        a, m, w = r["accuracy"], r["macro_f1"], r["weighted_f1"]
        L.append(f"| {name} | {pct(a['mean'])} ± {pct(a['std'])} | {m['mean']:.3f} ± {m['std']:.3f} "
                 f"| {w['mean']:.3f} |")
    L += ["", f"Bir nechta turkumli lemmalarda eng yaxshi model ({o['best_model']}) bashorati "
          f"lemmaning turkumlaridan biriga **{pct(o['multi_pos_any_match_accuracy'])}%** hollarda to'g'ri keladi.",
          "", f"## Turkumlar bo'yicha: {o['best_model']}", "",
          "| Turkum | Precision | Recall | F1 | Lemmalar |", "|---|---:|---:|---:|---:|"]
    for k, v in sorted(o["best_per_class"].items(), key=lambda x: -x[1]["support"]):
        L.append(f"| {k} | {v['precision']:.3f} | {v['recall']:.3f} | {v['f1-score']:.3f} | {int(v['support'])} |")
    cm = o["confusion_matrix"]
    L += ["", "## Chalkashlik matritsasi (qator — haqiqiy, ustun — bashorat)", "",
          "| | " + " | ".join(cm["labels"]) + " |", "|---" * (len(cm["labels"]) + 1) + "|"]
    for lab, row in zip(cm["labels"], cm["matrix"]):
        L.append(f"| **{lab}** | " + " | ".join(str(x) for x in row) + " |")
    env = o["environment"]
    L += ["", f"Muhit: Python {env['python']}, scikit-learn {env['scikit-learn']}, numpy {env['numpy']}."]
    (RESULTS / "lexicon_models.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
