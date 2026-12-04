# Rivojlantirish rejasi

Har bir bosqich alohida Pull Request sifatida bajariladi.

## ✅ 1-bosqich: tuzilma va avtomatik tozalash

- Repo tuzilmasi yaratildi: `data/raw`, `data/processed`, `scripts`, `tests`, `reports`, `review`.
- Maqola kodi va maʼlumotlari `paper/dtai2024/` papkasiga joylandi.
- `scripts/clean.py` yozildi. U quyidagilarni bajaradi:
  - apostrofni rasmiy imloga keltiradi (`oʻ`, `gʻ`, `ʼ`) va yoniga ASCII ustunini qoʻshadi;
  - kirill harflarini, raqam-harf xatolarini va ortiqcha belgilarni tuzatadi;
  - takror yozuvlarni olib tashlaydi.
- Har bir oʻzgarish jurnalga yoziladi, shubhali yozuvlar ko'rib chiqish ro'yxatiga ajratiladi.
- Validator, testlar va GitHub Actions CI qoʻshildi.
- Asl shakli aniqlab boʻlmaydigan 7 ta yozuv muallif qarori bilan oʻchirildi.
- Litsenziya qoʻshildi: maʼlumotlar uchun CC BY 4.0, kod uchun MIT.

## ✅ 2-bosqich: lingvistik tuzatishlar

- `scripts/curate.py` yozildi. Natija: 66 099 lemma → 62 381 lemma. Qoidalar:
  - **R1.** 3 551 ta feʼl oʻzagi oʻchirildi (`terla`, `achin` …), chunki ularning `-moq` shakli bazada bor;
  - **R2.** 29 ta `-mok` xatosi oʻchirildi, toʻgʻri shakli bazada bor;
  - **R3.** 20 ta `-lar` koʻplik shakli oʻchirildi;
  - **R4.** 93 ta 1–2 harfli shovqin yozuv oʻchirildi;
  - **R5.** 5 483 ta lemmaning turkumi maqoladagi soʻzlar roʻyxati asosida tuzatildi: ortiqcha `ot` tegi olib tashlandi, yetishmayotgan teglar qoʻshildi (sifat 1 423 → 5 222). 3-bosqichda roʻyxatdagi "Modal soʻzlar" belgisi ham hisobga olindi.
- `data/curation/closed_classes.tsv` qoʻlda tuzildi: olmosh, son, bogʻlovchi, koʻmakchi, yuklama, undov va modal soʻzlar.
  - Yetishmagan soʻzlar qoʻshildi: `sen`, `qayer`, `qayoq`, `afsuski`.
  - Olmoshlarning kelishik shakllari (`menga`, `sening` …) oʻchirildi.
- `in_wordlist` ustuni qoʻshildi.
- Atoqli otlar bazada qoldi (muallif qarori). 8 046 ta nomzod `review/proper_noun_candidates.tsv` ga ajratildi.

**Ochiq qolgan ishlar** (tilshunos koʻrib chiqishi kerak, `review/curation_review.tsv`):
- `-li/-siz/-iy` bilan tugagan, lekin faqat `ot` deb belgilangan 951 ta soʻz: ehtimol sifat.
- `-lar` bilan tugagan 175 ta va `-moq` bilan tugagan, feʼl boʻlmagan 77 ta soʻz.
- `closed_classes.tsv` dagi qarorlarni tilshunos bilan tasdiqlash.

## ✅ 3-bosqich: format va moslik

- `scripts/enrich.py` yozildi. Yakuniy jadvalga yangi ustunlar qoʻshildi:
  - `lemma_cyrillic` — kirill shakli (62 014 lemma uchun; avtomatik transliteratsiya, testlar bilan tekshirilgan);
  - `upos` — UD UPOS tegi. Ergashtiruvchi bogʻlovchilar `SCONJ`; `kerak`, `lozim`, `yoʻq` … UD Uzbek qoʻllanmasiga koʻra `AUX` (`data/curation/upos_overrides.tsv`);
  - `is_proper` — 10 832 ta atoqli ot qoidalar asosida aniqlandi (yuqori aniqlik, toʻliq qamrov emas); ularning UPOS tegi `PROPN`;
  - `domain` — soʻzlar roʻyxatidagi soha belgilari (1 868 lemma).
- Teg nomlari rasmiy imloga keltirildi: `feʼl`, `koʻmakchi`, `bogʻlovchi`.
- Eksportlar qoʻshildi: `exports/lemmas.csv`, `exports/lemmas.jsonl`. Hugging Face uchun dataset card: `huggingface/README.md`.

**Ochiq qolgan ishlar:**
- `is_proper=0` boʻlgan, soʻzlar roʻyxatida yoʻq ~17 000 lemma orasida hali belgilanmagan atoqli otlar bor. Ularni nomlar roʻyxati yoki qoʻlda tekshiruv bilan belgilash kerak.
- Ruscha oʻzlashmalarning kirill shakli (`ц`, `ь`) uchun istisnolar roʻyxati kerak.

## ✅ 4-bosqich: modellar va baholash

- `experiments/paper_reproduction.py`: maqola tajribasi aynan takrorlandi (NB 59.71%, maqolada 59.67%).
  - Bazaviy model (har doim "Ot") 58.04% beradi.
  - Sababi: test soʻzlarining 88% i uchun soʻz darajasidagi `CountVectorizer` birorta ham belgi topmaydi.
  - Xuddi shu boʻlinishda harf n-gramm + Linear SVM **89.07%** beradi.
- `experiments/lexicon_models.py`: tozalangan baza ustida 5 karrali kross-validatsiya.
  - Eng yaxshi natija: harf n-gramm + Linear SVM **92.56%** (bazaviy model 73.33%).
  - Macro-F1 boʻyicha eng yaxshisi balanced Logistic Regression: 0.450.
  - Turkumlar boʻyicha hisobot va chalkashlik matritsasi tuzildi.
- `experiments/predict.py`: soʻzni avval bazadan qidiradi, topilmasa modeldan taxmin qiladi.

**Ochiq qolgan ishlar:**
- Modelning ot↔sifat boʻyicha bazaga zid taxminlaridan foydalanib, belgilashdagi xatolarni topish.
- Kontekstli (gap darajasidagi) POS-tegging uchun UzbekPOS / UD treebanklari bilan bogʻlash.

## ✅ 5-bosqich: hamjamiyat va reliz

- `CONTRIBUTING.md` yozildi: qaysi xato qaysi faylda tuzatiladi, ish tartibi va qoidalar.
- Issue shablonlari (soʻz turkumi xatosi, yetishmayotgan soʻz, imlo xatosi, dastur xatosi), PR shabloni va `data: …` yorliqlari qoʻshildi.
- `CITATION.cff` (rasmiy sxema boʻyicha tekshirilgan), `.zenodo.json`, `CHANGELOG.md` qoʻshildi.
- `scripts/make_dist.py` relizlar uchun maʼlumotlar arxivini va Hugging Face papkasini tayyorlaydi; yuklash tartibi `huggingface/UPLOAD.md` da.
- v1.0.0 relizi: Zenodo ulanganidan keyin chiqariladi, shunda DOI avtomatik beriladi.

## Keyingi gʻoyalar

- `review/` roʻyxatlarini tilshunos bilan koʻrib chiqish (v1.1).
- Qolgan atoqli otlarni belgilash; ruscha oʻzlashmalar uchun kirill istisnolari.
- Kontekstli POS-tegging: UzbekPOS / UD treebanklari bilan bogʻlash, lemmatizator.
- Qoʻshimchalar va soʻz yasalishi maʼlumotlarini qoʻshish.
