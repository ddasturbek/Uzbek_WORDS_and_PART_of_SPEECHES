# Maqola tajribasini takrorlash

`experiments/paper_reproduction.py` tomonidan avtomatik yaratilgan.

Maʼlumot: `paper/dtai2024/uzbek_words.csv`, so'z turkumi bor 62409 ta so'z. Train/test: 49927/12482 (train_test_split(test_size=0.2, random_state=40)).

Test to'plamidagi so'zlarning **88.17%** i uchun so'z darajasidagi `CountVectorizer(max_features=1500)` birorta ham belgi topmaydi.

## Maqoladagi sozlama (so'z darajasidagi CountVectorizer)

| Model | Maqolada (%) | Qayta hisoblangan aniqlik (%) | Macro-F1 | 'Ot' deb bashorat qilingan ulush |
|---|---:|---:|---:|---:|
| Majority baseline | — | 58.04 | 0.061 | 100% |
| Naive Bayes | 59.67 | 59.71 | 0.078 | 96.85% |
| KNN | 58.38 | 58.41 | 0.069 | 96.88% |
| SVM | 59.53 | 59.50 | 0.082 | 95.87% |
| Decision Tree | 59.53 | 59.46 | 0.095 | 95.57% |
| Random Forest | 59.45 | 59.45 | 0.086 | 95.52% |

## Xuddi shu bo'linish, harf n-grammlari (1–5, TF-IDF)

| Model | Aniqlik (%) | Macro-F1 | Weighted-F1 |
|---|---:|---:|---:|
| Char n-gram + Naive Bayes | 84.80 | 0.322 | 0.841 |
| Char n-gram + Logistic Regression | 88.82 | 0.447 | 0.881 |
| Char n-gram + Linear SVM | 89.07 | 0.429 | 0.881 |
| Char n-gram + Logistic Regression (balanced) | 86.36 | 0.483 | 0.871 |

## Turkumlar bo'yicha: Char n-gram + Logistic Regression (balanced)

| Turkum | Precision | Recall | F1 | Test so'zlari |
|---|---:|---:|---:|---:|
| Ot | 0.937 | 0.855 | 0.894 | 7244 |
| Fe’l | 0.949 | 0.967 | 0.958 | 3474 |
| Sifat | 0.562 | 0.715 | 0.630 | 1422 |
| Ravish | 0.348 | 0.574 | 0.433 | 155 |
| Taqlid | 0.455 | 0.754 | 0.568 | 61 |
| Olmosh | 0.638 | 0.726 | 0.679 | 51 |
| Son | 0.477 | 0.677 | 0.560 | 31 |
| Undov | 0.304 | 0.389 | 0.342 | 18 |
| Bog‘lovchi | 0.500 | 0.333 | 0.400 | 9 |
| Ko‘makchi | 0.111 | 0.222 | 0.148 | 9 |
| Modal | 0.133 | 0.286 | 0.182 | 7 |
| Yuklama | 0.000 | 0.000 | 0.000 | 1 |

Muhit: Python 3.13.18, scikit-learn 1.9.1, numpy 2.5.3.
