# DTAI-2024 maqolasi: kod va maʼlumotlar

Maqola: Sharipov M., Sobirov O., Matsalayev A. *Creating a database of Uzbek words and part-of-speeches using machine learning methods, and lemmatization*. DTAI-2024, Toshkent, 11-sentabr 2024, 291–294-betlar. [ResearchGate](https://www.researchgate.net/publication/393705981)

Bu papkadagi fayllar maqolada ishlatilgan holatida, oʻzgartirilmasdan saqlangan:

| Fayl | Tavsif |
|---|---|
| `main.py` | Tajriba kodi: NB, KNN, SVM, Decision Tree, Random Forest |
| `uzbek_words.csv` | Asl maʼlumot: 83 200 qator, `words,poses` ustunlari |
| `figures/fig1.png`–`fig3.png` | Maqoladagi 1–3-rasmlar |

Ishga tushirish:

```bash
cd paper/dtai2024
pip install -r requirements.txt
python main.py   # model bloklari izohga olingan, keraklisini oching
```

> **Eslatma.** `uzbek_words.csv` asosiy bazadagi `data/processed/lemmas.tsv` bilan bir xil emas. Bu fayl maqoladagi tajriba uchun ishlatilgan oldingi versiyadir.

## Natijalarni qayta tekshirish

Kod sklearn 1.9 bilan qayta ishga tushirildi. Natija: Naive Bayes aniqligi **59.71%** (maqolada 59.67%, farq kutubxona versiyasi bilan bogʻliq boʻlishi mumkin).

Lekin bitta muhim kuzatuv bor:

- Test toʻplamida `Ot` turkumining ulushi **58.04%**. Demak, har qanday soʻzga "ot" deb javob beradigan eng oddiy bazaviy model ham deyarli shunday natija beradi.
- So'z darajasidagi `CountVectorizer` har bir soʻzni bitta belgi sifatida qabul qiladi. Shu sababli test soʻzlarining **88.2%** i uchun birorta ham maʼlum belgi topilmaydi.
- Natijada model 12 482 ta test soʻzidan 12 089 tasini `Ot` deb bashorat qiladi.

Toʻliq takrorlash `experiments/paper_reproduction.py` da: [natijalar](../../experiments/results/paper_reproduction.md). Xuddi shu boʻlinishda soʻzning ichki tuzilishini (qoʻshimchalarni) hisobga oladigan harf n-gramm modeli **89.07%** aniqlik beradi. Batafsil: [experiments/README.md](../../experiments/README.md).
