---
language:
- uz
license: cc-by-4.0
pretty_name: Uzbek Lemma and Part-of-Speech Lexicon
size_categories:
- 10K<n<100K
task_categories:
- token-classification
tags:
- uzbek
- lexicon
- part-of-speech
- lemmatization
- low-resource
configs:
- config_name: default
  data_files:
  - split: train
    path: lemmas.csv
---

# Uzbek Lemma and Part-of-Speech Lexicon

A lexicon of **62,381 Uzbek lemmas** with **64,077 (lemma, POS) rows**. Each row gives:

- the lemma in the official Latin orthography, in ASCII and in Cyrillic;
- its traditional Uzbek part of speech and the matching Universal Dependencies UPOS tag;
- whether it was detected as a proper noun;
- whether it appears in the reference word list;
- subject-domain labels, where available.

Version: **1.0.0**. Source repository and full changelog: https://github.com/ddasturbek/uzbek-lemma-pos-lexicon

Files: `lemmas.csv` (default config), `lemmas.tsv` (same table, tab-separated), `lemmas.jsonl` (one object per lemma).

## Fields

| Field | Description |
|---|---|
| `lemma` | Official Latin orthography: U+02BB in `oʻ` and `gʻ`, U+02BC for the apostrophe-like *tutuq belgisi* |
| `lemma_ascii` | The same form written with a plain ASCII `'` |
| `lemma_cyrillic` | Automatic transliteration into Uzbek Cyrillic; empty for words with non-Uzbek letters |
| `pos` | Traditional Uzbek POS: `ot`, `feʼl`, `sifat`, `son`, `olmosh`, `ravish`, `koʻmakchi`, `bogʻlovchi`, `yuklama`, `modal`, `taqlid`, `undov` |
| `upos` | Universal Dependencies UPOS |
| `is_proper` | `1` if the lemma was detected as a proper noun by rules (high precision, incomplete recall) |
| `in_wordlist` | `1` if the lemma appears in the reference word list of the source paper |
| `domain` | Subject-domain labels separated by `\|`, e.g. `botanika\|tibbiyot` |

Some lemmas belong to more than one part of speech; such a lemma has one row per POS. `lemmas.jsonl` groups the rows into one object per lemma.

## Usage

```python
from datasets import load_dataset
ds = load_dataset("<hf-username>/uzbek-lemma-pos-lexicon", split="train")
verbs = ds.filter(lambda r: r["upos"] == "VERB")
```

## Limitations

- **Proper nouns.** Detection is rule-based (name suffixes such as `-jon`, `-bek`, `-ova`, `-ovich`, plus foreign letters). Many proper nouns still have `is_proper = 0`.
- **Cyrillic.** The transliteration is automatic. Russian loanwords that need `ц`, `ь` or `ъ` may come out wrong.
- **UPOS.** The traditional-to-UPOS mapping is approximate: `modal` and `taqlid` map to `ADV`.

## Citation

```bibtex
@inproceedings{sharipov2024uzbekpos,
  title     = {Creating a database of {Uzbek} words and part-of-speeches using machine learning methods, and lemmatization},
  author    = {Sharipov, Maksud and Sobirov, Ogabek and Matsalayev, Azizbek},
  booktitle = {Digital Transformation and Artificial Intelligence: Problems, Innovations and Trends (DTAI-2024)},
  pages     = {291--294},
  address   = {Tashkent, Uzbekistan},
  year      = {2024}
}
```
