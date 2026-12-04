# Hugging Face'ga yuklash

1. Yuklanadigan papkani tayyorlang:

   ```bash
   python scripts/make_dist.py      # dist/huggingface/ papkasi yaratiladi
   ```

2. Hugging Face'da kiring (bir marta kifoya):

   ```bash
   pip install -U huggingface_hub
   huggingface-cli login            # https://huggingface.co/settings/tokens dan "write" token
   ```

3. Dataset repozitoriysini yarating va fayllarni yuklang (`<hf-username>` o'rniga o'z foydalanuvchi nomingizni yozing):

   ```bash
   huggingface-cli repo create uzbek-lemma-pos-lexicon --type dataset
   huggingface-cli upload <hf-username>/uzbek-lemma-pos-lexicon dist/huggingface . \
       --repo-type dataset --commit-message "v1.0.0"
   ```

4. Yuklangach, dataset card'dagi (`huggingface/README.md`) `<hf-username>` ni haqiqiy nom bilan almashtiring. Hugging Face'dagi havolani esa asosiy `README.md` ga qo'shing.

Yangi versiya chiqqanda 1- va 3-qadamlarni takrorlang (`--commit-message "v1.1.0"`).
