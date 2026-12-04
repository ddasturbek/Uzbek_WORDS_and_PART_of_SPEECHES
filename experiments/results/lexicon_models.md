# Yangi baza ustida so'z turkumini bashorat qilish

`experiments/lexicon_models.py` tomonidan avtomatik yaratilgan.

Maʼlumot: data/processed/lemmas.tsv (is_proper=0). Bitta turkumli lemmalar: 49875, bir nechta turkumli lemmalar: 1674. Baholash: StratifiedKFold(n_splits=5, shuffle=True, random_state=42).

## Natijalar (5 karrali kross-validatsiya, o'rtacha ± standart chetlanish)

| Model | Aniqlik (%) | Macro-F1 | Weighted-F1 |
|---|---:|---:|---:|
| Majority baseline | 73.33 ± 0.00 | 0.070 ± 0.000 | 0.621 |
| Suffix rules | 87.36 ± 0.21 | 0.224 ± 0.004 | 0.878 |
| Char n-gram + Naive Bayes | 89.49 ± 0.06 | 0.240 ± 0.015 | 0.877 |
| Char n-gram + Logistic Regression | 92.37 ± 0.16 | 0.377 ± 0.018 | 0.914 |
| Char n-gram + Logistic Regression (balanced) | 89.54 ± 0.37 | 0.450 ± 0.034 | 0.903 |
| Char n-gram + Linear SVM | 92.56 ± 0.12 | 0.349 ± 0.008 | 0.914 |

Bir nechta turkumli lemmalarda eng yaxshi model (Char n-gram + Logistic Regression (balanced)) bashorati lemmaning turkumlaridan biriga **86.62%** hollarda to'g'ri keladi.

## Turkumlar bo'yicha: Char n-gram + Logistic Regression (balanced)

| Turkum | Precision | Recall | F1 | Lemmalar |
|---|---:|---:|---:|---:|
| ot | 0.957 | 0.906 | 0.931 | 36576 |
| feʼl | 0.994 | 0.999 | 0.997 | 8230 |
| sifat | 0.518 | 0.684 | 0.590 | 3993 |
| ravish | 0.324 | 0.528 | 0.402 | 489 |
| taqlid | 0.488 | 0.709 | 0.578 | 199 |
| olmosh | 0.404 | 0.606 | 0.485 | 94 |
| son | 0.340 | 0.621 | 0.439 | 87 |
| undov | 0.261 | 0.397 | 0.315 | 73 |
| koʻmakchi | 0.084 | 0.163 | 0.111 | 43 |
| bogʻlovchi | 0.123 | 0.179 | 0.146 | 39 |
| modal | 0.183 | 0.289 | 0.225 | 38 |
| yuklama | 0.158 | 0.214 | 0.182 | 14 |

## Chalkashlik matritsasi (qator — haqiqiy, ustun — bashorat)

| | ot | feʼl | sifat | ravish | taqlid | olmosh | son | undov | koʻmakchi | bogʻlovchi | modal | yuklama |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **ot** | 33138 | 43 | 2452 | 429 | 112 | 72 | 97 | 75 | 66 | 37 | 40 | 15 |
| **feʼl** | 5 | 8225 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **sifat** | 1134 | 8 | 2731 | 81 | 16 | 2 | 3 | 4 | 4 | 4 | 5 | 1 |
| **ravish** | 141 | 0 | 57 | 258 | 13 | 6 | 4 | 0 | 2 | 4 | 4 | 0 |
| **taqlid** | 40 | 1 | 8 | 7 | 141 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| **olmosh** | 23 | 0 | 4 | 4 | 0 | 57 | 1 | 0 | 2 | 3 | 0 | 0 |
| **son** | 26 | 0 | 1 | 5 | 0 | 1 | 54 | 0 | 0 | 0 | 0 | 0 |
| **undov** | 30 | 0 | 5 | 2 | 7 | 0 | 0 | 29 | 0 | 0 | 0 | 0 |
| **koʻmakchi** | 24 | 0 | 4 | 6 | 0 | 1 | 0 | 0 | 7 | 1 | 0 | 0 |
| **bogʻlovchi** | 24 | 0 | 1 | 2 | 0 | 2 | 0 | 1 | 2 | 7 | 0 | 0 |
| **modal** | 20 | 0 | 5 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| **yuklama** | 9 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 3 |

Muhit: Python 3.13.18, scikit-learn 1.9.1, numpy 2.5.3.
