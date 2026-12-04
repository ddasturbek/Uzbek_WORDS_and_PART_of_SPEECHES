# O'zgarishlar tarixi / Changelog

Versiyalar [Semantic Versioning](https://semver.org/) tamoyiliga amal qiladi:
- **MAJOR** — format o'zgarsa (ustunlar, teglar);
- **MINOR** — yangi ma'lumot yoki ustun qo'shilsa;
- **PATCH** — yozuvlar tuzatilsa.

## [1.0.0] — 2026-12-04

Birinchi rasmiy reliz.

### Ma'lumotlar
- 62 381 lemma, 64 077 ta (lemma, turkum) qatori (`data/processed/lemmas.tsv`).
- Ustunlar: `lemma`, `lemma_ascii`, `lemma_cyrillic`, `pos`, `upos`, `is_proper`, `in_wordlist`, `domain`.
- Eksportlar: `exports/lemmas.csv`, `exports/lemmas.jsonl`.

### 1-bosqich: tozalash (`scripts/clean.py`)
- Apostrof rasmiy imloga keltirildi (`oʻ`, `gʻ`, `ʼ`).
- Kirill harflari, raqam-harf xatolari va ortiqcha belgilar tuzatildi.
- 326 ta takror yozuv olib tashlandi; asl shakli aniqlab bo'lmaydigan 7 ta yozuv o'chirildi.

### 2-bosqich: lingvistik tuzatish (`scripts/curate.py`)
- 3 551 ta feʼl o'zagi, `-mok` xatolari, ko'plik shakllari va shovqin yozuvlar o'chirildi.
- Turkumlar maqoladagi so'zlar ro'yxati asosida tuzatildi: ortiqcha `ot` tegi olib tashlandi, sifatlar soni 1 423 tadan 5 222 taga oshdi.
- Yopiq turkumlar qo'lda tuzildi (`data/curation/closed_classes.tsv`).

### 3-bosqich: boyitish (`scripts/enrich.py`)
- UPOS teglari, kirill shakli, atoqli ot belgisi (10 832 lemma) va soha belgilari qo'shildi.
- Teg nomlari rasmiy imloda yozildi: `feʼl`, `koʻmakchi`, `bogʻlovchi`.

### 4-bosqich: tajribalar (`experiments/`)
- Maqola tajribasi takrorlandi (NB 59.71%; bazaviy model 58.04%).
- Harf n-gramm modellari: maqoladagi bo'linishda 89.07%, tozalangan bazada 5-fold CV bo'yicha 92.56%.
- `experiments/predict.py` vositasi qo'shildi.

### Infratuzilma
- Validator, 64 ta test, GitHub Actions CI.
- Litsenziya: ma'lumotlar uchun CC BY 4.0, kod uchun MIT.
- `CITATION.cff`, `.zenodo.json`, `CONTRIBUTING.md`, issue va PR shablonlari.

[1.0.0]: https://github.com/ddasturbek/uzbek-lemma-pos-lexicon/releases/tag/v1.0.0
