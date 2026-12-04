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

## 2-bosqich: lingvistik tuzatishlar

- Yopiq turkumlarni grammatika manbalari asosida qayta koʻrib chiqish va toʻldirish:
  - olmosh: `men`, `sen`, `u`, `biz`, `siz`, `ular`, `bu`, `shu` va boshqalar; `menga`, `sening` kabi qoʻshimchali shakllar oʻrniga lemmalar;
  - son: `bir`, `ikki`, `uch` va boshqalar;
  - bogʻlovchi (`va`), koʻmakchi, yuklama.
- `review/needs_review.tsv` dagi belgilangan yozuvlarni koʻrib chiqish:
  - `possible_plural`: `-lar` bilan tugagan otlar;
  - `verb_suffix_not_verb`: `-moq` bilan tugagan, lekin feʼl deb belgilanmagan soʻzlar;
  - `very_short`: juda qisqa yozuvlar;
  - `foreign_letters`, `non_uzbek_letter`: chet el harflari bor soʻzlar.
- Atoqli otlar (ism, familiya, joy nomlari) bazada qoladi (muallif qarori). Ular alohida ustun bilan belgilanadi (`is_proper` yoki `atoqli_ot` teg).

## 3-bosqich: format va moslik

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
