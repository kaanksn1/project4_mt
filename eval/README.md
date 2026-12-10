# eval/ — Kişi 5: değerlendirme

## İnsan değerlendirme formu (`human_form.py`)

İki dilli değerlendirici için kör A/B formu. Üç adım:

| Adım | Ne zaman | Komut | Çıktı |
|---|---|---|---|
| 1. `sample` | Test seti donunca, **model çıktısına bakmadan** | aşağıda | `eval/plan/flores_plan.json` (commit edilir) |
| 2. `make` | Direct ve pivot resmî çıktıları gelince | aşağıda | `form.xlsx`, yön başına CSV, `mapping.json` (gizli), `form_meta.json` |
| 3. `collect` | Değerlendirici formu geri gönderince | aşağıda | `human_decisions.jsonl` (direct / pivot / tie / review) |

```bash
pip install -r eval/requirements.txt

python eval/human_form.py sample --test-input data/frozen/flores/devtest_deu_Latn-tur_Latn.jsonl \
    --direction deu_Latn-tur_Latn --direction tur_Latn-deu_Latn --out eval/plan/flores_plan.json

python eval/human_form.py make --plan eval/plan/flores_plan.json --manifest eval/form_manifest.json \
    --alignment-sample data/processed/custom/alignment_check_sample.csv --out eval/forms/flores

python eval/human_form.py collect --form eval/forms/flores/form_doldurulmus.xlsx \
    --mapping eval/forms/flores/mapping.json --out eval/human/flores_human_decisions.jsonl
```

`form_manifest.json` yolları manifest dosyasına göredir:

```json
{"directions": [
  {"name": "deu_Latn-tur_Latn", "input": "../data/frozen/flores/devtest_deu_Latn-tur_Latn.jsonl",
   "direct": "../runs/direct/flores_deu_tur.jsonl", "pivot": "../runs/pivot/flores_deu_tur.jsonl"},
  {"name": "tur_Latn-deu_Latn", "input": "...", "direct": "...", "pivot": "..."}
]}
```

FLORES çok yönlü olduğu için iki yönün `example_id`'leri aynıdır; plan tek kimlik listesiyle yapılır.

### Kurallar (önceden kayıtlı)

- **Plan çıktıdan önce.** Hakem alt kümesi (yön başına 200) ve kalibrasyon adayları yalnızca kimliklerden ve seed'den (`20261211`) çıkar. Plan commit'i, çıktı commit'inden önce olmalı.
- **Kalibrasyon ⊂ hakem alt kümesi.** Değerlendiricinin gördüğü 40 madde, hakemin de karar verdiği maddeler; kappa bunlar üzerinden hesaplanır.
- **İki yön örtüşmez.** Değerlendirici aynı cümleyi iki dilde görmez.
- **İlk 30 zorunlu, son 10 isteğe bağlı** (yön başına).
- **A/B dengeli ve seed'li:** her yönde 20 madde A=direct, 20 madde A=pivot; sıra karışık.
- **Formda yalnızca kaynak + iki aday.** Referans, İngilizce ara çeviri (`pivot_en_text`) ve rota adı yok.
- **Birebir aynı iki aday formdan atlanır** (otomatik beraberlik, insana sorulmaz); planın sıradaki adayı alınır. Atlananlar `mapping.json` → `skipped_identical` içinde raporlanır.
- **`mapping.json` değerlendiriciye gönderilmez**, form gönderilmeden commit edilir (sonradan değiştirilmediği commit geçmişinden görülür).
- **Kararlar rota etiketine çevrilir** (`direct` / `pivot` / `tie` / `review`); kappa harf üzerinden değil, rota etiketi üzerinden. "Emin değilim" = `review` (çekimser).

### Form

- `form.xlsx`: Açıklama sayfası, yön başına bir sayfa (Karar sütununda açılır liste: A / B / Berabere / Emin değilim), istenirse kendi setin hizalama kontrol sayfası. Google Sheets'e yüklenince açılır liste korunur.
- Yön başına CSV yedek olarak üretilir (openpyxl yoksa yalnızca CSV).
- `collect` zorunlu satırda boş ya da geçersiz karar görürse durur ve satır kodlarını listeler.

## Testler

```bash
python -m unittest discover -s eval/tests -t .
```
