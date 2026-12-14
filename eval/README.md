# eval/ — Kişi 5: değerlendirme

## Nihai hakem sonuçlarını yeniden üretme

Aşağıdaki komutlar kaydedilmiş Claude, Gemini ve Codex kararlarını çoğunluk kuralıyla birleştirir. FLORES koşusu mevcut insan kararlarından Cohen’s κ değerini de hesaplar. Komutları depo kökünde çalıştır. Çıktılar `artifacts/` altında oluşturulur.

```text
python eval/llm_judge.py aggregate --council majority --jobs eval/reports/judge/jobs_flores.jsonl --results eval/reports/judge/claude_flores.jsonl eval/reports/judge/gemini_flores.jsonl eval/reports/judge/codex_flores.jsonl --human eval/reports/human/collected.jsonl --out artifacts/agg_flores
python eval/llm_judge.py aggregate --council majority --jobs eval/reports/judge/jobs_custom.jsonl --results eval/reports/judge/claude_custom.jsonl eval/reports/judge/gemini_custom.jsonl eval/reports/judge/codex_custom.jsonl --out artifacts/agg_custom
```

Hakem kayıtları dondurulmuş iş dosyalarının SHA-256 değerine bağlıdır. Git, iş dosyalarının satır sonlarını korur. Sonuçları yeniden birleştirirken depodaki `jobs_flores.jsonl` ve `jobs_custom.jsonl` dosyalarını kullan. [Yayımlanan sonuç tabloları](reports/results_tables.md)

## İnsan değerlendirme formu (`human_form.py`)

İki dilli değerlendirici için kör A/B formu. Üç adım:

| Adım | Ne zaman | Komut | Çıktı |
|---|---|---|---|
| 1. `sample` | Test seti donunca, **model çıktısına bakmadan** | aşağıda | `eval/plan/flores_plan.json` (commit edilir) |
| 2. `make` | Direct ve pivot resmî çıktıları gelince | aşağıda | `form.xlsx`, yön başına CSV, `mapping.json` (gizli), `form_meta.json` |
| 3. `collect` | Değerlendirici formu geri gönderince | aşağıda | `human_decisions.jsonl` (direct / pivot / tie / review) |

```bash
pip install -r eval/requirements.txt

python eval/human_form.py sample --test-input data/frozen/flores/deu_Latn-tur_Latn.input.jsonl \
    --direction deu_Latn-tur_Latn --direction tur_Latn-deu_Latn --out eval/plan/flores_plan.json

python eval/human_form.py make --plan eval/plan/flores_plan.json --manifest eval/manifests/flores.json \
    --alignment-sample <Samet'in alignment_check_sample.csv yolu> --out eval/forms/flores

python eval/human_form.py collect --form eval/forms/flores/form_doldurulmus.xlsx \
    --mapping eval/forms/flores/mapping.json --out eval/human/flores_human_decisions.jsonl
```

### Hazır manifestler (`eval/manifests/`)

Yollar manifest dosyasına göredir. Çıktı adları Kişi 3'ün koşu komutuyla aynı kuralı izler: `runs/<rota>/<set>_<kaynak>-<hedef>.jsonl`.

| Dosya | Kullanan | İçerik |
|---|---|---|
| `flores.json` | `human_form make`, `llm_judge prepare` | FLORES iki yön |
| `custom.json` | `llm_judge prepare` | Kendi set iki yön |
| `score.json` | `score.py` | 2 set × 2 yön |

```json
{"directions": [
  {"name": "deu_Latn-tur_Latn",
   "input": "../../data/frozen/flores/deu_Latn-tur_Latn.input.jsonl",
   "reference": "../../data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl",
   "direct": "../../runs/direct/flores_deu_Latn-tur_Latn.jsonl",
   "pivot": "../../runs/pivot/flores_deu_Latn-tur_Latn.jsonl"},
  ...
]}
```

Beklenen 8 resmî çıktı: `runs/{direct,pivot}/{flores,custom}_{deu_Latn-tur_Latn,tur_Latn-deu_Latn}.jsonl` (+ her birinin `.run.json` kaydı). Modele yalnızca `*.input.jsonl` verilir; `custom_*.jsonl` tam kayıt dosyaları koşuda kullanılmaz.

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

## LLM hakemi (`llm_judge.py`)

Aynı plan dosyasını kullanır: hakem, plandaki yön başına 200 maddeye karar verir; insanın gördüğü 40 madde bunların içindedir.

| Adım | Komut | Çıktı |
|---|---|---|
| `prepare` | `python eval/llm_judge.py prepare --plan eval/plan/flores_plan.json --manifest eval/manifests/flores.json --out eval/judge/flores_jobs.jsonl` (kendi set: `custom_plan.json` + `manifests/custom.json`) | Her madde için 3 iş (R1 kör, R2 A/B yer değiştirmiş, R3 referanslı) |
| `run` | aşağıda, hakem başına bir kez | `eval/judge/results/flores_<hakem>.jsonl` |
| `aggregate` | `python eval/llm_judge.py aggregate --jobs eval/judge/flores_jobs.jsonl --results eval/judge/results/flores_*.jsonl --human eval/human/flores_human_decisions.jsonl --out eval/judge/report_flores` | `report.md`, `judge_decisions.jsonl`, `review_queue.csv` |

Manifest `human_form` ile aynıdır. R3 ve skorlama için referans: manifestte `"reference": "<dosya>"` verilirse ayrı referans dosyasından (`example_id` + `target_text` ya da `reference_text`), verilmezse girdideki `target_text`'ten okunur. Ekip kararı referansı ayrı tutmak olduğu için `reference` önerilir.

```bash
# Claude (abonelik, Sonnet 5.5): hazır komut
python eval/llm_judge.py run --jobs eval/judge/flores_jobs.jsonl --judge claude \
    --out eval/judge/results/flores_claude.jsonl --workers 3
# Gemini (abonelik, agy)
python eval/llm_judge.py run --jobs eval/judge/flores_jobs.jsonl --judge gemini \
    --cmd "agy -p {prompt} --disable-slash-commands --model 'Gemini 4 Hydrogen (Medium)'" \
    --out eval/judge/results/flores_gemini.jsonl --workers 8
# Codex (arkadaşın bilgisayarında; repo klonlanır, yalnızca sonuç dosyası geri gelir)
python eval/llm_judge.py run --jobs eval/judge/flores_jobs.jsonl --judge codex \
    --cmd "codex exec --skip-git-repo-check -m MODEL {prompt}" --out eval/judge/results/flores_codex.jsonl --workers 3
# MODEL: Codex'in model listesinde "dengeli" diye tanımlanan model; Luna değil ("easier tasks" sınıfı)
```

- Her iş **ayrı bir süreç** ve boş bir geçici klasörde çalışır: R2, R1'i görmez (yeni oturum); hakem proje dosyalarını görmez.
- Yarıda kalırsa aynı komut kaldığı yerden devam eder; yarım kalmış son satır silinir. Sonuç dosyasındaki her kayıt hakem adı, komut ve iş dosyasının hash'iyle işaretlidir: bunlardan biri değişmişse `run` durur (yeni `--out` gerekir), `aggregate` başka iş dosyasına ait sonucu reddeder. Deneme için `--limit 5`.
- Komutta `{prompt}` istemi argüman olarak, `{prompt_file}` dosya yolu olarak verir; ikisi yoksa istem stdin'den gider.
- İstem, hakemden son satıra `VERDICT: A|B|TIE|REVIEW` yazmasını ister; betik cevaptaki **son** `VERDICT:` ifadesini alır (model ardından kapanış cümlesi eklese de okunur). Okunamayan cevap bir kez yeniden denenir; yine okunamazsa sonuç dosyasına `verdict: null` yazılır, sonraki `run` onu tekrar dener, `aggregate` onu `review` sayar (gerekçe: `okunamayan_tur`).
- Her `run` çağrısı `<sonuç>.runs.jsonl` dosyasına eklenir: hakem komutu (model dahil), işçi/zaman aşımı/yeniden deneme ayarları, sürümler, donanım, git commit.

### Birleştirme kuralları (önceden kayıtlı)

| Aşama | Kural |
|---|---|
| Kör karar | R1 ve R2 aynı rotayı (ya da ikisi de beraberliği) seçtiyse o; değilse `review` (konum yanlılığı) |
| Son karar (hakem başına) | Kör karar R3 (referanslı) ile aynıysa o; değilse `review` ve iki dilli incelemeye |
| Konsey | Varsayılan çoğunluk: hakemlerin son kararlarının yarıdan fazlası aynıysa o, değilse `review` (`review` oy sayılmaz). İki hakemle ikisi aynı olmalı. `--council unanimous` ile oy birliği (duyarlılık için) |
| İki dilli inceleme listesi | Konsey `review` maddeleri **ve** konsey karar verse bile herhangi bir hakemin R3'te fikir değiştirdiği maddeler (`review_queue.csv`, `why` sütunu) |
| Aynı çıktı | İki aday birebir aynıysa `tie` (hakem kararı raporlanır ama konseyi etkilemez) |
| Kalibrasyon | Kappa rota etiketleri (`direct`/`pivot`/`tie`) üzerinden, yön başına. `review` çekimser: insan çekimserse madde sayılmaz; hakem çekimserse kapsamayı düşürür. Rapor: kapsama, karar verilenlerde doğruluk, doğru/tümü, Cohen κ |

### Deneme ölçümleri (10 Ara, 2 madde × 3 tur)

- Claude Sonnet 5.5 (`claude -p`): iş başına ~4–5 sn; 3 işçiyle 1.200 iş ≈ 30 dk.
- Gemini (`agy -p`): iş başına ~40–45 sn. Süre modelden bağımsız (varsayılan, Hydrogen Medium ve Hydrogen Low aynı); yük agy'nin kendi açılışında. Bu yüzden model kaliteye göre seçildi: **Gemini 4 Hydrogen (Medium)**; 8 işçiyle 1.200 iş ≈ 1,7 saat.
- İki hakem de bariz tarih ve olumsuzluk hatalarını üç turda tutarlı yakaladı.

## Otomatik skorlar (`score.py`)

Tüm test setinde (FLORES devtest 1.012 × iki yön, kendi DE→TR seti) corpus BLEU (taban) ve chrF++. Direct ile pivot farkı için eşli bootstrap (1.000 örnek, seed 20261212): fark, farkın %95 güven aralığı ve tek yönlü p. sacreBLEU imzaları rapora yazılır.

```bash
python eval/score.py --manifest eval/manifests/score.json --out eval/scores
```

Manifest: `eval/manifests/score.json` (her set için `input`, `reference`, `direct`, `pivot`; isteğe bağlı `result_type`).

- Çıktıdaki kimlikler referansla birebir aynı olmalı, yoksa durur. Sıra farklı olabilir.
- Boş çıktı silinmez; boş metin olarak puanlanır ve uyarı verilir.
- Varsayılan sacreBLEU ayarları (BLEU `tok:13a`, chrF++ `nw:2`); imza `scores.md` sonunda.
- 1.012 cümle × 1.000 bootstrap ≈ 0,5 sn.
- Manifestte tam iki sistem olur. Her set için isteğe bağlı `result_type` (varsayılan `pretrained_inference`; LoRA denemesi için `fine_tuned`). `scores.json` komut, paket sürümleri, donanım ve git commit içerir.

## Tek komutla (`run_all.sh`)

```bash
bash eval/run_all.sh hazirla                     # doğrula → skor → hata adayları → form → hakem işleri → Codex paketi
bash eval/run_all.sh hakemler                    # Claude 12 işçi + Gemini 30 işçi, arka planda (≈ 30 / 65 dk)
bash eval/run_all.sh gform                       # formun Google Forms sürümü (Apps Script: google_form.gs)
bash eval/run_all.sh form-topla yanitlar.csv     # Google Forms yanıt CSV'si (ya da doldurulmuş form.xlsx)
bash eval/run_all.sh birlestir                   # claude/gemini/codex sonuçları + insan → κ, inceleme listesi
bash eval/run_all.sh sunum                       # sunum/data.json, eval/reports/results_tables.md, sunum yeniden
```

Google Forms sürümü (`eval/gform.py`) form.xlsx'ten üretilir; kodlar, A/B metinleri ve zorunluluk mapping.json ile karşılaştırılır. Sıra: zorunlu bölümler, hizalama, sonra isteğe bağlı bölümler. Yanıt CSV'si form.xlsx'in bir kopyasına yazılır ve aynı toplama adımına girer.

Var olan form ve hakem iş dosyaları yeniden üretilmez (sonuçlar onlara bağlı). Deneme: `LIMIT=1 bash eval/run_all.sh hakemler`.

## Koşu doğrulaması (`verify_runs.py`)

Resmî sekiz koşu `runs/{direct,pivot}/{flores,custom}_{yön}.jsonl` yollarına konduktan sonra, değerlendirmeden önce:

```bash
python eval/verify_runs.py --manifest eval/manifests/score.json --out eval/reports/runs_check.md
```

Kimlikler referansla birebir mi, kayıt sayısı, yinelenen/boş tahmin, pivotta `pivot_en_text`, koşu kaydındaki `input_sha256`/`output_sha256`, rota/diller, ortak decoding (`num_beams=4`, `do_sample=false`, `max_new_tokens=256`), `git_dirty`, sekiz koşuda aynı model/revision/commit ve üretim sınırına takılan kimlikler. Bir DURDUR varsa çıkış 1.

## Hata analizi adayları (`examples.py`)

```bash
python eval/examples.py --manifest eval/manifests/score.json --out eval/reports/error_candidates
```

Her set × yön için kaynak, direct, İngilizce ara çeviri, pivot ve referansı yan yana koyar; cümle chrF++ farkı, sayı kaybı (pivotta hangi adımda kaybolduğu) ve üretim sınırı bayraklarıyla aday sıralar. Sunumdaki örnekler bunların içinden elle seçilip yorumlanır.

## Testler

```bash
python -m unittest discover -s eval/tests -t .
```
