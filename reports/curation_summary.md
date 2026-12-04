# Lingvistik tuzatish hisoboti (2-bosqich)

Bu fayl `scripts/curate.py` tomonidan avtomatik yaratiladi.

| Ko'rsatkich | Avval | Keyin |
|---|---:|---:|
| Noyob lemmalar | 66099 | 62381 |
| (lemma, turkum) juftlari | 67913 | 64077 |
| So'zlar ro'yxatida bor lemmalar (`in_wordlist=1`) | | 33185 |

## Qoidalar

| Qoida | Tavsif | O'zgargan lemmalar | Shundan o'chirilgan |
|---|---|---:|---:|
| `R1_verb_stem` | Feʼl o'zagi (`terla` → `terlamoq` bor) — o'chirildi | 3551 | 3551 |
| `R2_mok_typo` | `-mok`/`-maq` xatosi, to'g'ri shakli bor — o'chirildi | 29 | 29 |
| `R3_plural` | `-lar` ko'plik shakli, birlik shakli bor — o'chirildi | 19 | 19 |
| `R4_too_short` | 1–2 harfli, so'zlar ro'yxatida yo'q — o'chirildi | 93 | 93 |
| `R5_wordlist_pos` | Turkumlar so'zlar ro'yxati asosida tuzatildi | 5483 | 0 |
| `R6_closed_class` | Yopiq turkumlar (`data/curation/closed_classes.tsv`) | 186 | 30 |

## So'z turkumlari

| Turkum | Avval | Keyin |
|---|---:|---:|
| ot | 57147 | 48763 |
| fe'l | 8215 | 8243 |
| sifat | 1423 | 5222 |
| son | 49 | 120 |
| olmosh | 67 | 145 |
| ravish | 647 | 954 |
| komakchi | 59 | 84 |
| boglovchi | 24 | 52 |
| yuklama | 18 | 38 |
| modal | 56 | 83 |
| taqlid | 160 | 266 |
| undov | 48 | 107 |

## Ko'rib chiqish uchun (`review/curation_review.tsv`)

| Belgi | Tavsif | Soni |
|---|---|---:|
| `possible_plural` | -lar bilan tugagan, birlik shakli bazada yo'q yoki turkumi boshqa | 176 |
| `verb_suffix_not_verb` | -moq/-mak bilan tugagan, lekin feʼl emas | 77 |
| `verb_without_moq` | feʼl, lekin -moq/-mak bilan tugamagan | 5 |
| `adjective_suffix_as_noun` | -li/-siz/-iy bilan tugagan, faqat ot; ehtimol sifat | 951 |
| `mok_typo_unresolved` | -mok/-maq xatosi, to'g'ri shakli bazada yo'q | 19 |

Atoqli ot nomzodlari (`review/proper_noun_candidates.tsv`): 8046 ta. Ular bazada qoladi; bu ro'yxat 3-bosqichda atoqli otlarni belgilash uchun ishlatiladi.
