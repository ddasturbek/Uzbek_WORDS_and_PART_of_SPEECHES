# Oʻzbek tili lemmalari va soʻz turkumlari bazasi

[![validate](https://github.com/ddasturbek/uzbek-lemma-pos-lexicon/actions/workflows/validate.yml/badge.svg)](https://github.com/ddasturbek/uzbek-lemma-pos-lexicon/actions/workflows/validate.yml)
[![version](https://img.shields.io/badge/version-1.0.0-blue)](CHANGELOG.md)
[![data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey)](LICENSE-DATA.md)
[![code: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE)

*Uzbek lemma and part-of-speech lexicon — English summary below.*

Bu repoda oʻzbek tilidagi **62 381 ta lemma** va ularning soʻz turkumlari jamlangan. Bitta lemma bir nechta turkumga tegishli boʻlishi mumkin, shuning uchun bazada jami **64 077 ta qator** bor.

Har bir lemma uchun quyidagilar berilgan:
- lotin (rasmiy imlo va ASCII) hamda kirill yozuvidagi shakli;
- anʼanaviy soʻz turkumi va Universal Dependencies (UPOS) tegi;
- atoqli ot belgisi;
- soha belgisi (botanika, tibbiyot …).

Baza oʻzbek tili uchun NLP vositalari yaratishga moʻljallangan: POS-tegging, lemmatizatsiya, imlo tekshiruvi va boshqalar.

## Format: `data/processed/lemmas.tsv`

UTF-8 kodlashdagi, tab bilan ajratilgan fayl. Qatorlar `lemma_ascii` boʻyicha saralangan.

| Ustun | Tavsif | Misol |
|---|---|---|
| `lemma` | Rasmiy imlo: `oʻ`, `gʻ` uchun U+02BB, tutuq belgisi uchun U+02BC | `qoʻshiq` |
| `lemma_ascii` | Barcha belgilar oddiy `'` bilan yozilgan shakl | `qo'shiq` |
| `lemma_cyrillic` | Kirill yozuvi (avtomatik). Oʻzbek alifbosida yoʻq harfli soʻzlar uchun boʻsh | `қўшиқ` |
| `pos` | Anʼanaviy soʻz turkumi | `ot` |
| `upos` | Universal Dependencies UPOS tegi | `NOUN` |
| `is_proper` | `1` — atoqli ot deb avtomatik aniqlangan; `0` — aniqlanmagan | `0` |
| `in_wordlist` | `1` — maqoladagi soʻzlar roʻyxatida (`paper/dtai2024/uzbek_words.csv`) bor | `1` |
| `domain` | Soha belgilari, `\|` bilan ajratilgan | `botanika` |

Misol:

```
lemma     lemma_ascii  lemma_cyrillic  pos         upos   is_proper  in_wordlist  domain
anvarjon  anvarjon     анваржон        ot          PROPN  1          0
chunki    chunki       чунки           bogʻlovchi  SCONJ  0          1
yaxshi    yaxshi       яхши            sifat       ADJ    0          1
yaxshi    yaxshi       яхши            modal       ADV    0          1
```

Shu maʼlumotlar boshqa formatlarda ham bor:
- `exports/lemmas.csv` — xuddi shu jadval CSV formatida;
- `exports/lemmas.jsonl` — har bir lemma bitta JSON obyektida, turkumlari roʻyxat koʻrinishida.

### Soʻz turkumlari va UPOS

| `pos` | Turkum | `upos` | Qatorlar |
|---|---|---|---:|
| `ot` | Ot | `NOUN`; atoqli otlar uchun `PROPN` | 48 763 |
| `feʼl` | Feʼl | `VERB` | 8 243 |
| `sifat` | Sifat | `ADJ` | 5 222 |
| `ravish` | Ravish | `ADV` | 954 |
| `taqlid` | Taqlid soʻz | `ADV` | 266 |
| `olmosh` | Olmosh | `PRON` | 145 |
| `son` | Son | `NUM` | 120 |
| `undov` | Undov | `INTJ` | 107 |
| `koʻmakchi` | Koʻmakchi | `ADP` | 84 |
| `modal` | Modal soʻz | `ADV`; `kerak`, `lozim`, `yoʻq` … uchun `AUX` | 83 |
| `bogʻlovchi` | Bogʻlovchi | `CCONJ`; ergashtiruvchilar uchun `SCONJ` | 52 |
| `yuklama` | Yuklama | `PART` | 38 |

### Cheklovlar

- **Atoqli otlar.** `is_proper` qoidalar asosida aniqlanadi: `-jon`, `-bek`, `-ova`, `-ovich` kabi qoʻshimchalar va chet el harflari boʻyicha. Bunday qoida faqat soʻzlar roʻyxatida yoʻq va faqat `ot` deb belgilangan soʻzlarga qoʻllanadi. Tanlanma tekshiruvida aniqlangan nomlarning deyarli hammasi haqiqatan atoqli ot chiqdi. Lekin bu qoidalar barcha nomlarni topmaydi: `is_proper=0` boʻlgan soʻzlar orasida ham atoqli otlar bor.
- **Kirill yozuvi.** Avtomatik transliteratsiya qilinadi. Ruscha oʻzlashmalarda `ц`, `ь`, `ъ` kabi harflar notoʻgʻri chiqishi mumkin (masalan, `sirk` → `сирк`).
- **UPOS.** Moslik taxminiy. UD qoʻllanmasida modal soʻz va taqlid soʻz uchun alohida teg yoʻq, shuning uchun ular `ADV` deb belgilangan.

## Foydalanish

```python
import pandas as pd
df = pd.read_csv("data/processed/lemmas.tsv", sep="\t", quoting=3,
                 keep_default_na=False, dtype=str)
verbs = df[df.pos == "feʼl"]
```

```python
import json
with open("exports/lemmas.jsonl", encoding="utf-8") as f:
    lexicon = {d["lemma"]: d for d in map(json.loads, f)}
```

## Tuzilma va qayta yaratish

```
data/raw/lemmas_and_poses.tsv        asl baza (oʻzgartirilmaydi)
  │  scripts/clean.py      1-bosqich: imlo, belgilar, takrorlar   (data/manual_fixes.tsv)
data/interim/lemmas_clean.tsv
  │  scripts/curate.py     2-bosqich: lingvistik qoidalar          (data/curation/closed_classes.tsv)
data/interim/lemmas_curated.tsv
  │  scripts/enrich.py     3-bosqich: UPOS, kirill, atoqli ot, soha (data/curation/upos_overrides.tsv)
data/processed/lemmas.tsv  +  exports/lemmas.csv, exports/lemmas.jsonl
```

Boshqa papkalar:
- `reports/` — har bir bosqich statistikasi (`*_summary.md`) va oʻzgarishlar jurnali (`*_log.tsv`);
- `review/` — tilshunos koʻrib chiqishi kerak boʻlgan yozuvlar;
- `paper/dtai2024/` — maqola kodi va asl maʼlumotlari;
- `experiments/` — soʻz turkumini lemma yozilishidan aniqlash tajribalari va `predict.py` vositasi ([natijalar](experiments/README.md));
- `huggingface/README.md` — Hugging Face Datasets uchun dataset card.

Bazani qayta yaratish va tekshirish:

```bash
python scripts/build.py      # faqat Python standart kutubxonasi kerak
python -m pytest -q tests
```

## Hissa qoʻshish

Xato topsangiz yoki soʻz yetishmasa, [Issue oching](../../issues/new/choose) (tayyor shablonlar bor) yoki Pull Request yuboring. Qoidalar va ish tartibi [CONTRIBUTING.md](CONTRIBUTING.md) da. Tilshunoslar uchun eng foydali ish `review/` papkasidagi roʻyxatlarni koʻrib chiqish.

## Relizlar va yuklab olish

- Har bir versiya [Releases](../../releases) sahifasida maʼlumotlar arxivi bilan chiqariladi (`python scripts/make_dist.py`). Oʻzgarishlar tarixi: [CHANGELOG.md](CHANGELOG.md).
- Hugging Face'ga yuklash tartibi [huggingface/UPLOAD.md](huggingface/UPLOAD.md) da.

## Iqtibos

Bu bazadan foydalansangiz, iltimos, quyidagi maqolaga havola bering. Iqtibos maʼlumotlari [CITATION.cff](CITATION.cff) faylida ham bor; GitHub'dagi **"Cite this repository"** tugmasi ularni APA va BibTeX formatida chiqarib beradi.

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

A lexicon of **62,381 Uzbek lemmas** in **64,077 (lemma, POS) rows**. A lemma with several parts of speech has one row per POS. Use `data/processed/lemmas.tsv` (UTF-8 TSV), or `exports/lemmas.csv` / `exports/lemmas.jsonl`.

Each row contains:
- `lemma`: official Latin orthography (U+02BB in oʻ/gʻ, U+02BC for the apostrophe-like tutuq belgisi);
- `lemma_ascii`: the same form with a plain ASCII `'`;
- `lemma_cyrillic`: Cyrillic, transliterated automatically;
- `pos`: one of the 12 traditional Uzbek POS tags;
- `upos`: the Universal Dependencies UPOS tag;
- `is_proper`: `1` if a rule detected a proper noun (high precision, incomplete recall);
- `in_wordlist`: `1` if the lemma appears in the source paper's word list;
- `domain`: subject-domain labels.

`python scripts/build.py` regenerates everything from the untouched original in `data/raw/`. The pipeline has three logged stages: cleaning, linguistic curation and enrichment. Entries that need a linguist's decision are listed in `review/`. A Hugging Face dataset card is in `huggingface/README.md`.

Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Citation metadata is in [CITATION.cff](CITATION.cff). Licenses: data under [CC BY 4.0](LICENSE-DATA.md), code under [MIT](LICENSE). The code and data of the DTAI-2024 paper are in `paper/dtai2024/`. `experiments/` reproduces the paper's experiment and adds character n-gram models: 59.7% → 89.1% accuracy on the paper's split, and 92.6% in 5-fold cross-validation on the curated lexicon. Planned work is in [ROADMAP.md](ROADMAP.md).
