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
  - **R5.** 5 456 ta lemmaning turkumi maqoladagi soʻzlar roʻyxati asosida tuzatildi: ortiqcha `ot` tegi olib tashlandi, yetishmayotgan teglar qoʻshildi (sifat 1 423 → 5 222).
- `data/curation/closed_classes.tsv` qoʻlda tuzildi: olmosh, son, bogʻlovchi, koʻmakchi, yuklama, undov va modal soʻzlar.
  - Yetishmagan soʻzlar qoʻshildi: `sen`, `qayer`, `qayoq`, `afsuski`.
  - Olmoshlarning kelishik shakllari (`menga`, `sening` …) oʻchirildi.
- `in_wordlist` ustuni qoʻshildi.
- Atoqli otlar bazada qoldi (muallif qarori). 8 046 ta nomzod `review/proper_noun_candidates.tsv` ga ajratildi.

**Ochiq qolgan ishlar** (tilshunos koʻrib chiqishi kerak, `review/curation_review.tsv`):
- `-li/-siz/-iy` bilan tugagan, lekin faqat `ot` deb belgilangan 951 ta soʻz: ehtimol sifat.
- `-lar` bilan tugagan 175 ta va `-moq` bilan tugagan, feʼl boʻlmagan 77 ta soʻz.
- `closed_classes.tsv` dagi qarorlarni tilshunos bilan tasdiqlash.

## 3-bosqich: format va moslik

- Atoqli otlarni belgilash uchun `is_proper` ustuni qoʻshiladi (nomzodlar roʻyxati va qoʻlda tekshiruv asosida).
- Maqoladagi soʻzlar roʻyxatidagi soha belgilari qoʻshiladi (botanika, tibbiyot …).
- Universal Dependencies UPOS ustuni (`NOUN`, `VERB`, `ADJ` …) qoʻshiladi.
- Teg nomlari imloga keltiriladi: `koʻmakchi`, `bogʻlovchi`.
- Kirill yozuvidagi shakl qoʻshiladi (avtomatik transliteratsiya va tekshiruv).
- CSV va JSON eksportlari, Hugging Face Datasets uchun dataset card.

## 4-bosqich: modellar va baholash

- Maqola tajribasini aniq takrorlash. Bazaviy koʻrsatkich (eng koʻp uchraydigan turkum) ham hisobotga kiritiladi.
- Belgi n-grammlari va qoʻshimchalarga asoslangan modellar.
- Stratifikatsiyalangan boʻlinish, macro-F1 va har bir turkum boʻyicha hisobot.

## 5-bosqich: hamjamiyat va reliz

- `CONTRIBUTING.md`, issue shablonlari, `CITATION.cff`.
- v1.0 relizi va Zenodo orqali DOI olish.
