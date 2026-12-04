# Tajribalar: so'z turkumini lemma yozilishidan aniqlash

Bu papkada ikki tajriba bor.

1. **Maqola tajribasini takrorlash** (`paper_reproduction.py`). DTAI-2024 maqolasidagi tajriba aynan o'sha maʼlumot, bo'linish va parametrlar bilan qayta hisoblanadi. Keyin xuddi shu bo'linishda harf n-gramm modellari bilan solishtiriladi.
2. **Yangi baza ustida modellar** (`lexicon_models.py`). `data/processed/lemmas.tsv` dagi tozalangan baza ustida 5 karrali kross-validatsiya qilinadi.

Batafsil natijalar `results/` papkasida: `*.md` jadvallar va `*.json` raqamlar.

## Asosiy natijalar

### 1. Maqola sozlamasi (`results/paper_reproduction.md`)

| Model | Maqolada | Qayta hisoblangan | Macro-F1 |
|---|---:|---:|---:|
| Har doim "Ot" deydigan bazaviy model | — | 58.04% | 0.061 |
| Naive Bayes (maqoladagi eng yaxshi) | 59.67% | 59.71% | 0.078 |
| **Harf n-gramm + Linear SVM** (xuddi shu bo'linish) | — | **89.07%** | 0.429 |
| Harf n-gramm + Logistic Regression (balanced) | — | 86.36% | **0.483** |

Maqoladagi barcha besh model 0.1 punktgacha aniqlik bilan takrorlandi; farq scikit-learn versiyasidan kelib chiqqan bo'lishi mumkin.

Natijalar nima uchun past bo'lgani ham aniqlandi:
- so'z darajasidagi `CountVectorizer` har bir so'zni bitta yaxlit belgi sifatida ko'radi;
- shuning uchun test so'zlarining **88%** i uchun birorta ham tanish belgi topilmaydi;
- natijada modellar so'zlarning 95–97% ini "Ot" deb belgilaydi, aniqlik esa eng oddiy bazaviy modeldan atigi 1–2 punkt yuqori.

So'z ichidagi harf ketma-ketliklari (`-moq`, `-li`, `-lik`, `-chi` …) belgi sifatida olinganda, xuddi shu maʼlumot va bo'linishda aniqlik **59.7% dan 89.1% gacha** oshadi.

### 2. Tozalangan baza (`results/lexicon_models.md`)

Atoqli otlar chiqarib tashlandi. Bitta turkumli 49 875 lemma ustida 5 karrali kross-validatsiya o'tkazildi:

| Model | Aniqlik | Macro-F1 |
|---|---:|---:|
| Har doim "ot" deydigan bazaviy model | 73.33% | 0.070 |
| Qo'shimchalarga asoslangan oddiy qoidalar | 87.36% | 0.224 |
| Harf n-gramm + Naive Bayes | 89.49% | 0.240 |
| Harf n-gramm + Logistic Regression | 92.37% | 0.377 |
| Harf n-gramm + Logistic Regression (balanced) | 89.54% | **0.450** |
| **Harf n-gramm + Linear SVM** | **92.56%** | 0.349 |

Kuzatuvlar:
- **Feʼl** deyarli xatosiz aniqlanadi (F1 = 0.997), chunki lemmalar `-moq` bilan tugaydi.
- **Ot ↔ sifat** eng ko'p chalkashtiriladigan juftlik. Buning bir sababi bazaning o'zida. `review/curation_review.tsv` da so'zlar ro'yxatida yo'q, `-li`, `-siz`, `-iy` bilan tugaydigan, lekin `ot` deb belgilangan 951 ta so'z bor; ulardan 341 tasi atoqli ot emas. Ular chiqarib tashlanib o'qitilgan model shu 341 tadan 191 tasini "sifat" deb taxmin qildi. Demak, model bazadagi ehtimoliy xatolarni topish uchun ham ishlatilishi mumkin.
- **Yordamchi so'zlar** (ko'makchi, bog'lovchi, yuklama, modal) yozilishidan aniqlanmaydi (F1 0.1–0.2). Bu kutilgan natija: ular yopiq turkumlar, ularni bazadan qidirish kerak, model bilan taxmin qilish emas.

## Ishga tushirish

```bash
pip install -r experiments/requirements.txt
cd experiments
python paper_reproduction.py      # ~5 daqiqa (SVC sigmoid sekin); --skip-svm bilan ~1.5 daqiqa
python lexicon_models.py          # ~4 daqiqa
```

## So'z turkumini aniqlash vositasi

`predict.py` avval so'zni bazadan qidiradi. Topilmasa, harf n-gramm modeli bilan taxmin qiladi:

```bash
$ python predict.py kitob chunki zangorisimon bloglashmoq tezkorona smartfon
kitob         bazada: ot
chunki        bazada: bogʻlovchi
zangorisimon  taxmin: sifat (0.96), ot (0.04)
bloglashmoq   taxmin: feʼl (1.00), ot (0.00)
tezkorona     taxmin: ravish (0.52), ot (0.30)
smartfon      taxmin: ot (0.99), sifat (0.01)
```

## Cheklovlar

- Vazifa kontekstsiz: lemma alohida olinadi. Gapdagi so'zning turkumini aniqlash uchun kontekstli modellar kerak.
- Bir xil o'zakdan yasalgan so'zlar (`kitob`, `kitobchi`) train va test to'plamlariga tushib qolishi mumkin. Bu natijalarni biroz oshirib ko'rsatadi.
