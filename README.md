# Oʻzbek tili lemmalari va soʻz turkumlari bazasi

*Uzbek lemmas and part-of-speech lexicon — English summary below.*

Bu repoda oʻzbek tilidagi **62 381 ta noyob lemma** va ularning soʻz turkumlari jamlangan. Bitta lemma bir nechta turkumga tegishli boʻlishi mumkin, shuning uchun bazada jami **64 074 ta (lemma, turkum) jufti** bor. Baza oʻzbek tili uchun NLP vositalari yaratishga moʻljallangan: POS-tegging, lemmatizatsiya, imlo tekshiruvi va boshqalar.

## Tuzilma

```
data/
  raw/lemmas_and_poses.tsv     asl baza (oʻzgartirilmaydi)
  interim/lemmas_clean.tsv     1-bosqich: imlo va belgilar tozalangan
  processed/lemmas.tsv         2-bosqich: yakuniy baza — shundan foydalaning
  manual_fixes.tsv             yozuvlar boʻyicha qoʻlda tuzatishlar (1-bosqich)
  curation/closed_classes.tsv  yopiq turkumlar roʻyxati (2-bosqich)
scripts/
  build.py                     hammasini qayta yaratish: clean -> curate -> validate
  clean.py                     raw -> interim
  curate.py                    interim -> processed (lingvistik qoidalar)
  validate.py                  yakuniy bazani tekshirish
reports/
  cleaning_summary.md, cleaning_log.tsv   1-bosqich statistikasi va jurnali
  curation_summary.md, curation_log.tsv   2-bosqich statistikasi va jurnali
review/
  needs_review.tsv, curation_review.tsv   tilshunos koʻrib chiqishi kerak boʻlgan yozuvlar
  proper_noun_candidates.tsv              atoqli ot nomzodlari
paper/dtai2024/                maqola kodi va asl maʼlumotlari (DTAI-2024)
tests/                         pytest testlari
```

## Format: `data/processed/lemmas.tsv`

UTF-8 kodlashdagi, tab bilan ajratilgan fayl. Qatorlar `lemma_ascii` boʻyicha saralangan.

| Ustun | Tavsif | Misol |
|---|---|---|
| `lemma` | Rasmiy imlo: `oʻ`, `gʻ` uchun U+02BB, tutuq belgisi uchun U+02BC | `soʻz`, `maʼno` |
| `lemma_ascii` | Barcha belgilar oddiy `'` bilan yozilgan shakl | `so'z`, `ma'no` |
| `pos` | Soʻz turkumi | `ot` |
| `in_wordlist` | `1` — soʻz maqoladagi soʻzlar roʻyxatida (`paper/dtai2024/uzbek_words.csv`) bor; `0` — yoʻq. `0` boʻlganlarning katta qismi atoqli otlar (ism, familiya, joy nomlari) | `1` |

Agar lemma bir nechta turkumga tegishli boʻlsa, har bir turkum alohida qatorda yoziladi:

```
bilan	bilan	komakchi	1
bilan	bilan	boglovchi	1
```

### Soʻz turkumlari

| Teg | Turkum | Soni |
|---|---|---:|
| `ot` | Ot | 48 787 |
| `fe'l` | Feʼl | 8 243 |
| `sifat` | Sifat | 5 222 |
| `ravish` | Ravish | 954 |
| `taqlid` | Taqlid soʻz | 266 |
| `olmosh` | Olmosh | 145 |
| `son` | Son | 120 |
| `undov` | Undov | 107 |
| `komakchi` | Koʻmakchi | 84 |
| `modal` | Modal soʻz | 56 |
| `boglovchi` | Bogʻlovchi | 52 |
| `yuklama` | Yuklama | 38 |

> **Diqqat.** Teg nomlari (`komakchi`, `boglovchi`) hozircha apostrofsiz yozilgan. Ular va UPOS moslamasi 3-bosqichda qoʻshiladi. Rejani [ROADMAP.md](ROADMAP.md) faylida koʻring.

## Foydalanish

```python
import csv
with open("data/processed/lemmas.tsv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
```

```python
import pandas as pd
df = pd.read_csv("data/processed/lemmas.tsv", sep="\t", quoting=3, keep_default_na=False)
```

Bazani qayta yaratish va tekshirish uchun:

```bash
python scripts/build.py      # faqat standart kutubxona kerak
python -m pytest -q tests
```

## Hissa qoʻshish

Asl fayl (`data/raw/`) va tozalangan fayl (`data/processed/`) qoʻlda tahrirlanmaydi. Tuzatish kiritish tartibi:

1. Tuzatishni kiriting:
   - yozuvning imlosi yoki belgilari xato boʻlsa — `data/manual_fixes.tsv` (`replace`, `review` yoki `drop`);
   - yordamchi soʻz turkumi xato boʻlsa — `data/curation/closed_classes.tsv` (`set` yoki `drop`);
   - umumiy qoida kerak boʻlsa — `scripts/clean.py` yoki `scripts/curate.py`.
2. `python scripts/build.py` ni ishga tushiring.
3. Barcha fayllarni commit qilib, Pull Request oching. CI bazani avtomatik tekshiradi.

`review/` papkasida tilshunos koʻrib chiqishi kerak boʻlgan yozuvlar turibdi.

## Iqtibos

Bu bazadan foydalansangiz, iltimos, quyidagi maqolaga havola bering:

```bibtex
@inproceedings{sharipov2024uzbekpos,
  title     = {Creating a database of {Uzbek} words and part-of-speeches using machine learning methods, and lemmatization},
  author    = {Sharipov, Maksud and Sobirov, Ogabek and Matsalayev, Azizbek},
  booktitle = {Digital Transformation and Artificial Intelligence: Problems, Innovations and Trends (DTAI-2024), 1st International Scientific-Practical Conference},
  pages     = {291--294},
  address   = {Tashkent, Uzbekistan},
  month     = sep,
  year      = {2024},
  url       = {https://www.researchgate.net/publication/393705981}
}
```

## Litsenziya

- Maʼlumotlar: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Batafsil: [LICENSE-DATA.md](LICENSE-DATA.md).
- Dastur kodi: [MIT](LICENSE).

---

## English summary

A lexicon of **62,381 unique Uzbek lemmas** with part-of-speech tags, stored as **64,074 (lemma, POS) pairs**; a lemma with several POS tags gets one row per tag. Use `data/processed/lemmas.tsv`, a UTF-8 TSV file with four columns:

- `lemma`: official orthography, with U+02BB for oʻ/gʻ and U+02BC for the apostrophe-like tutuq belgisi;
- `lemma_ascii`: the same form written with a plain ASCII `'`;
- `pos`: one of the 12 traditional Uzbek POS tags;
- `in_wordlist`: `1` if the lemma appears in the paper's word list (`paper/dtai2024/uzbek_words.csv`), otherwise `0`. Most `0` entries are proper nouns.

`python scripts/build.py` regenerates the lexicon from the untouched original in `data/raw/` in two steps. `scripts/clean.py` fixes orthography and character errors; `scripts/curate.py` applies linguistic rules: it removes verb stems and inflected forms, corrects POS tags against the word list, and applies a curated list of closed-class words. Every change is logged in `reports/`, and entries that need a linguist's decision are listed in `review/`. The code and data of the DTAI-2024 paper are in `paper/dtai2024/`. Planned work is in [ROADMAP.md](ROADMAP.md).

License: data under [CC BY 4.0](LICENSE-DATA.md), code under [MIT](LICENSE).
