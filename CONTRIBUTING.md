# Hissa qo'shish qo'llanmasi

Bazani yaxshilashga yordam berganingiz uchun rahmat! Bu yerda tilshunoslar ham, dasturchilar ham hissa qo'sha oladi.

*English summary at the end.*

## 1. Xato topdingizmi yoki so'z yetishmayaptimi?

GitHub'da [Issue oching](../../issues/new/choose) va mos shablonni tanlang:

- **So'z turkumi xato** — so'zga noto'g'ri turkum berilgan yoki turkumi yetishmayapti.
- **Yetishmayotgan so'z** — bazada bo'lishi kerak bo'lgan so'z yo'q.
- **Imlo yoki yozuv xatosi** — lemma noto'g'ri yozilgan, kirill shakli xato yoki yozuv umuman so'z emas.
- **Dastur xatosi** — skript yoki test ishlamayapti.

Iloji bo'lsa, manba ko'rsating: izohli lug'at, grammatika darsligi yoki gapdagi misol.

## 2. O'zingiz tuzatmoqchimisiz?

`data/processed/`, `data/interim/` va `exports/` papkalaridagi fayllar **qo'lda tahrirlanmaydi**, ular skriptlar tomonidan yaratiladi. Tuzatish shu manba fayllardan biriga kiritiladi:

| Nimani tuzatmoqchisiz | Qaysi fayl | Amallar |
|---|---|---|
| Yozuv imlosi yoki belgilari, keraksiz yozuv | `data/manual_fixes.tsv` | `replace` — almashtirish (`a\|b` ikkiga ajratadi), `review`, `drop` — o'chirish |
| Yordamchi so'zlarning turkumi | `data/curation/closed_classes.tsv` | `set` — turkumlarni aniq belgilash (`son\|ot`), `drop` — o'chirish |
| UPOS tegi | `data/curation/upos_overrides.tsv` | `lemma`, `pos`, `upos` |
| Umumiy qoida | `scripts/clean.py`, `scripts/curate.py`, `scripts/enrich.py` | — |

Har bir qatorning `note` ustuniga qisqa izoh yozing: nima uchun shunday qaror qilindi.

### Ish tartibi

```bash
git clone https://github.com/ddasturbek/uzbek-lemma-pos-lexicon
cd uzbek-lemma-pos-lexicon
git checkout -b tuzatish-nomi

# ... manba fayllarni tahrirlang ...

python scripts/build.py          # bazani qayta yaratadi va tekshiradi
pip install pytest scikit-learn
python -m pytest -q tests        # barcha testlar o'tishi kerak

git add -A
git commit -m "Qisqa tavsif"
git push -u origin tuzatish-nomi
```

So'ng GitHub'da Pull Request oching. CI quyidagilarni avtomatik tekshiradi:
- yaratilgan fayllar skript natijasiga mosligi (`build.py` ni ishga tushirishni unutmang);
- alifbo, takrorlar, teglar va kirill yozuvi to'g'riligi.

### `review/` papkasidagi ro'yxatlar

Tilshunoslar uchun eng foydali ish shu ro'yxatlarni ko'rib chiqish:

| Fayl | Nima bor |
|---|---|
| `review/curation_review.tsv` | `-li/-siz/-iy` bilan tugagan, lekin `ot` deb belgilangan so'zlar; `-lar` va `-moq` bilan tugagan shubhali so'zlar |
| `review/proper_noun_candidates.tsv` | atoqli ot nomzodlari |
| `review/needs_review.tsv` | chet el harfli, juda qisqa va ko'p so'zli yozuvlar |

Bitta PR'da bitta mavzu bo'yicha (masalan, "`-li` bilan tugagan 50 ta so'z") tuzatish kiritish qulay.

## 3. Qoidalar

- **Imlo.** Lotin yozuvidagi rasmiy imlo ishlatiladi. Manba fayllarda oddiy `'` yozish mumkin, skript uni avtomatik ravishda `ʻ` / `ʼ` ga o'tkazadi.
- **Lemma.** So'zning lug'atdagi boshlang'ich shakli yoziladi: otlar birlikda va bosh kelishikda, feʼllar `-moq` shaklida.
- **Turkumlar.** An'anaviy o'zbek tili grammatikasidagi 12 turkum ishlatiladi. UPOS teglari avtomatik ravishda qo'yiladi.
- **Kod.** Bazani yaratish uchun faqat Python standart kutubxonasi ishlatiladi. Yangi qoida uchun test yozing.
- **Versiya.** Reliz chiqarishda `CHANGELOG.md`, `CITATION.cff` va `.zenodo.json` dagi versiya yangilanadi.

---

## English summary

- **Report problems** through the issue templates: wrong POS, missing word, spelling error or bug.
- **Never edit generated files** in `data/processed/`, `data/interim/` or `exports/`. Edit the source files instead: `data/manual_fixes.tsv`, `data/curation/*.tsv`, or the scripts.
- **Before opening a PR**, run `python scripts/build.py` and `python -m pytest -q tests`.
- **Good first tasks** are the review lists in `review/`.
