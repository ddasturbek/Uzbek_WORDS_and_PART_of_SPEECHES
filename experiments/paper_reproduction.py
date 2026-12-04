#!/usr/bin/env python3
"""DTAI-2024 maqolasidagi tajribani aniq takrorlash va uni harf n-gramm modellari bilan solishtirish.

Maʼlumot, filtrlash, train/test bo'linishi (random_state=40) va model parametrlari
paper/dtai2024/main.py bilan bir xil. Qo'shimcha ravishda quyidagilar hisoblanadi:
  * eng ko'p uchraydigan turkum bazaviy modeli (majority baseline);
  * macro-F1 va weighted-F1;
  * test so'zlarining qanchasi uchun CountVectorizer birorta ham belgi topmasligi;
  * xuddi shu bo'linishda harf n-grammlariga asoslangan modellar.

Ishga tushirish:  python experiments/paper_reproduction.py [--skip-svm]
Natija:           experiments/results/paper_reproduction.json va .md
"""
from __future__ import annotations

import argparse
import time
from collections import Counter

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC, LinearSVC
from sklearn.tree import DecisionTreeClassifier

from common import RESULTS, environment, load_paper_data, pct, per_class, save_json, scores

PAPER_REPORTED = {  # maqoladagi 2-jadval (%)
    "Naive Bayes": 59.67, "KNN": 58.38, "SVM": 59.53, "Decision Tree": 59.53, "Random Forest": 59.45,
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-svm", action="store_true", help="sekin ishlaydigan SVC(sigmoid) ni o'tkazib yuborish")
    a = ap.parse_args(argv)

    words, poses = load_paper_data()
    X_train, X_test, y_train, y_test = train_test_split(words, poses, test_size=0.2, random_state=40)

    cv = CountVectorizer(max_features=1500)
    cv.fit(X_train)
    Xtr, Xte = cv.transform(X_train), cv.transform(X_test)
    no_feature = float((Xte.getnnz(axis=1) == 0).mean())

    paper_models = {
        "Naive Bayes": MultinomialNB(alpha=0.5),
        "KNN": KNeighborsClassifier(n_neighbors=100),
        "SVM": SVC(kernel="sigmoid", gamma=1.0),
        "Decision Tree": DecisionTreeClassifier(min_samples_split=7, random_state=252),
        "Random Forest": RandomForestClassifier(n_estimators=37, random_state=252),
    }
    if a.skip_svm:
        paper_models.pop("SVM")

    results = {"paper_setup": {}, "char_ngram": {}}
    majority = DummyClassifier(strategy="most_frequent").fit(Xtr, y_train)
    y = majority.predict(Xte)
    results["paper_setup"]["Majority baseline"] = scores(y_test, y)

    for name, model in paper_models.items():
        t = time.time()
        model.fit(Xtr, y_train)
        y = model.predict(Xte)
        r = scores(y_test, y)
        r["predicted_as_majority"] = round(sum(p == "Ot" for p in y) / len(y), 4)
        r["paper_reported_accuracy"] = PAPER_REPORTED[name]
        r["seconds"] = round(time.time() - t, 1)
        results["paper_setup"][name] = r
        print(f"{name:16s} acc={pct(r['accuracy'])}  macroF1={r['macro_f1']:.3f}")

    # Xuddi shu bo'linish, lekin so'zning ichki tuzilishini (qo'shimchalarni) ko'radigan belgilar
    char = TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 5), sublinear_tf=True, min_df=2)
    Ctr, Cte = char.fit_transform(X_train), char.transform(X_test)
    char_models = {
        "Char n-gram + Naive Bayes": MultinomialNB(alpha=0.1),
        "Char n-gram + Logistic Regression": LogisticRegression(C=10, max_iter=3000),
        "Char n-gram + Linear SVM": LinearSVC(C=0.5),
        "Char n-gram + Logistic Regression (balanced)": LogisticRegression(
            C=10, max_iter=3000, class_weight="balanced"),
    }
    best = None
    for name, model in char_models.items():
        t = time.time()
        model.fit(Ctr, y_train)
        y = model.predict(Cte)
        r = scores(y_test, y)
        r["seconds"] = round(time.time() - t, 1)
        results["char_ngram"][name] = r
        if best is None or r["macro_f1"] > results["char_ngram"][best[0]]["macro_f1"]:
            best = (name, y)
        print(f"{name:45s} acc={pct(r['accuracy'])}  macroF1={r['macro_f1']:.3f}")

    out = {
        "data": {
            "source": "paper/dtai2024/uzbek_words.csv",
            "rows_with_pos": len(words), "train": len(X_train), "test": len(X_test),
            "split": "train_test_split(test_size=0.2, random_state=40)",
            "test_label_distribution": dict(Counter(y_test).most_common()),
            "test_words_without_any_countvectorizer_feature": round(no_feature, 4),
        },
        "results": results,
        "best_char_model_per_class": {"model": best[0], "report": per_class(y_test, best[1])},
        "environment": environment(),
    }
    save_json(out, "paper_reproduction.json")
    write_markdown(out)
    return 0


def write_markdown(o) -> None:
    d = o["data"]
    L = ["# Maqola tajribasini takrorlash", "",
         "`experiments/paper_reproduction.py` tomonidan avtomatik yaratilgan.", "",
         f"Maʼlumot: `{d['source']}`, so'z turkumi bor {d['rows_with_pos']} ta so'z. "
         f"Train/test: {d['train']}/{d['test']} ({d['split']}).", "",
         f"Test to'plamidagi so'zlarning **{pct(d['test_words_without_any_countvectorizer_feature'])}%** "
         "i uchun so'z darajasidagi `CountVectorizer(max_features=1500)` birorta ham belgi topmaydi.", "",
         "## Maqoladagi sozlama (so'z darajasidagi CountVectorizer)", "",
         "| Model | Maqolada (%) | Qayta hisoblangan aniqlik (%) | Macro-F1 | 'Ot' deb bashorat qilingan ulush |",
         "|---|---:|---:|---:|---:|"]
    for name, r in o["results"]["paper_setup"].items():
        rep = r.get("paper_reported_accuracy", "—")
        share = pct(r["predicted_as_majority"]) + "%" if "predicted_as_majority" in r else "100%"
        L.append(f"| {name} | {rep} | {pct(r['accuracy'])} | {r['macro_f1']:.3f} | {share} |")
    L += ["", "## Xuddi shu bo'linish, harf n-grammlari (1–5, TF-IDF)", "",
          "| Model | Aniqlik (%) | Macro-F1 | Weighted-F1 |", "|---|---:|---:|---:|"]
    for name, r in o["results"]["char_ngram"].items():
        L.append(f"| {name} | {pct(r['accuracy'])} | {r['macro_f1']:.3f} | {r['weighted_f1']:.3f} |")
    b = o["best_char_model_per_class"]
    L += ["", f"## Turkumlar bo'yicha: {b['model']}", "",
          "| Turkum | Precision | Recall | F1 | Test so'zlari |", "|---|---:|---:|---:|---:|"]
    for k, v in sorted(b["report"].items(), key=lambda x: -x[1]["support"]):
        L.append(f"| {k} | {v['precision']:.3f} | {v['recall']:.3f} | {v['f1-score']:.3f} | {int(v['support'])} |")
    env = o["environment"]
    L += ["", f"Muhit: Python {env['python']}, scikit-learn {env['scikit-learn']}, numpy {env['numpy']}."]
    (RESULTS / "paper_reproduction.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
