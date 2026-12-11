# Proje 4 — Almanca ↔ Türkçe: doğrudan çeviri ve İngilizce pivot

> İskelet (Kişi 5, 11 Ara). `⟨BEKLİYOR: …⟩` işaretli yerler resmî koşu dosyaları, hakem kararları ve doldurulmuş insan formu gelince doldurulur. Sayıların her biri depodaki bir dosyadan gelir; kaynak dosya her tablonun altında yazılıdır.

## 1. Soru

Aynı çok dilli model (NLLB-200 600M) ile Almanca ↔ Türkçe çeviride, kaynak dilden hedefe **doğrudan** çeviri mi, yoksa **İngilizce üzerinden pivot** (kaynak → İngilizce → hedef) mi daha iyi? İki yön ayrı ayrı incelenir: Almanca → Türkçe (birincil) ve Türkçe → Almanca.

## 2. Sistemler

| | Direct | Pivot |
|---|---|---|
| Adımlar | kaynak → hedef (1 model çağrısı) | kaynak → `eng_Latn` → hedef (2 çağrı) |
| Kod | `mt/direct.py` (Kişi 3) | `mt/pivot.py` (Kişi 4) |
| Ara çıktı | — | `pivot_en_text` (çıktı dosyasında saklanır) |

İki rota aynı ortak çağrıyı (`mt/nllb.py`) ve aynı ayar dosyasını (`configs/nllb.yaml`) kullanır; aralarında değişen tek şey rotadır.

| Ayar | Değer | Not |
|---|---|---|
| Model | `facebook/nllb-200-distilled-600M` | revision `f8d333a0`, `pytorch_model.bin` sha256 `c266c2cf…cc42` |
| Çözümleme | `num_beams=4`, `do_sample=false` | hocanın varsayılanı (study slayt 31), belirlenimci |
| `max_new_tokens` | 256 | Hocanın örneği 96. Dondurulmuş kaynakların en uzunları 103–111 token olduğu için (yalnızca kaynak ölçülerek) 256 seçildi. Sınıra takılanlar koşu kaydında `truncated` altında listelenir. |
| `batch_size`, `seed` | 8, 42 | |
| Sonuç türü | `pretrained_inference` | ince ayar yok |
| Donanım | ⟨BEKLİYOR: koşu kayıtlarındaki `hardware` (GPU adı, ROCm sürümü)⟩ | Kişi 1, WSL2 / ROCm |

## 3. Veri

| Set | Kaynak | Yön başına örnek | Not |
|---|---|---|---|
| FLORES+ devtest | `openlanguagedata/flores_plus`, revision `286d1e92`, CC BY-SA 4.0 | 1.012 | Genel alan, profesyonel çeviri |
| DE↔TR Kamu Bilgilendirme Seti | DRK Euskirchen "Fair für alle" 1 ve 2, Münster sağlık rehberi (iki dilli resmî PDF'ler) | 264 | Almanca özgün, resmî Türkçe çeviri |

Kendi set için adımlar (Kişi 2, son temizlik Kişi 5):
1. İki dilli PDF'ler DE/TR metinlerine bölündü, LaBSE ile yalnızca 1-1 cümle hizalaması yapıldı.
2. Familienkasse broşürleri çıkarıldı: DE ve TR sürümlerinin aynı baskı olduğu doğrulanamadı.
3. Model çıktısı görülmeden son temizlik (`data/frozen/custom/cleaning_report.md`): 12 Türkçe satır sonu tiresi birleştirildi, 5 URL/başlık artığı silindi, cümle ortasından kopuk 3 çift çıkarıldı. 267 → 264 çift.
4. `check_data.py --final-eval`: iki yönde 0 DURDUR, 0 UYARI.

**Hizalama kalite kontrolü.** Belge oranında (8/6/6) ve sabit tohumla seçilen 20 çift (`eval/alignment/alignment_check_sample.csv`), bağımsız değerlendiriciye "aynı anlam mı?" diye soruldu.

| Evet | Kısmen | Hayır |
|---|---|---|
| ⟨BEKLİYOR⟩ | ⟨BEKLİYOR⟩ | ⟨BEKLİYOR⟩ |

## 4. Değerlendirme tasarımı (çıktılardan önce kaydedildi)

Örnekleme planları model çıktısı yokken üretilip commit edildi (`eval/plan/*.json`, seed `20261211`). Plan commit'i çıktı commit'inden önce gelir; bu git geçmişinden doğrulanabilir.

| Katman | Kapsam | Araç |
|---|---|---|
| Otomatik skor | Tam setler, 4 set × yön | sacreBLEU 2.6: BLEU, chrF++; eşli bootstrap (1.000 örnek, seed `20261212`), %95 güven aralığı |
| LLM hakemi | Her set × yön için 200 madde | 3 tur × 3 hakem, konsey |
| İnsan (kör A/B) | Yalnızca FLORES, yön başına 40 madde (ilk 30 zorunlu), hakem alt kümesinin içinden | Bağımsız iki dilli değerlendirici, yalnızca sözlük |

### 4.1 LLM hakemi

- **Hakemler:** Claude Sonnet 5.5 (`claude -p`), Gemini 4 Hydrogen (Medium) (`agy`), Codex ⟨BEKLİYOR: model adı⟩.
- **Turlar:**
  - R1: kör, A/B rastgele.
  - R2: kör, A/B ters, ayrı süreçte. R1 ≠ R2 ise madde `review` olur (konum yanlılığı).
  - R3: referanslı. Kör kararla çelişirse `review` olur ve madde iki dilli inceleme listesine gider.
- **Konsey:** oy birliği. Bir hakem bile farklıysa `review`.
- Birebir aynı iki çeviri otomatik `tie` sayılır, hakeme sorulmaz.
- Okunamayan ya da koşulmamış turlar ayrı nedenle raporlanır; sessizce düşürülmez.

### 4.2 İnsan değerlendirmesi ve uyum

- Formda yalnızca kaynak ve iki aday (A/B) var. Rota adı, referans, İngilizce ara çeviri ve LLM kararları yok.
- A/B eşlemesi (`mapping.json`) form gönderilmeden commit edildi.
- Kararlar rota etiketine çevrilir: `direct` / `pivot` / `tie` / `review`. "Emin değilim" çekimser sayılır.
- **Cohen κ** her yön için ayrı, insan ile konsey arasında, rota etiketleri üzerinden hesaplanır. Raporlananlar: κ, karşılaştırılan madde sayısı, hakem kapsaması, karar verilenlerde doğruluk.

### 4.3 Doğrulama

Değerlendirmeden önce `eval/verify_runs.py` sekiz koşunun her biri için şunları denetler:
- kimliklerin referansla birebir eşleşmesi ve kayıt sayısı
- boş ya da yinelenen tahmin
- koşu kaydındaki girdi ve çıktı SHA-256'ları
- rota, diller ve ortak çözümleme ayarları
- `git_dirty`
- sekiz koşuda aynı model, revision ve commit

Sonuç: ⟨BEKLİYOR: `eval/reports/runs_check.md`⟩.

## 5. Sonuçlar

### 5.1 Otomatik skorlar

| Set | Yön | BLEU direct | BLEU pivot | Δ (%95 GA) | chrF++ direct | chrF++ pivot | Δ (%95 GA) |
|---|---|---|---|---|---|---|---|
| FLORES | DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| FLORES | TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| Kendi set | DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| Kendi set | TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |

sacreBLEU imzaları: ⟨BEKLİYOR⟩. Kaynak: `runs/eval/all/scores.md` (Kişi 1) ve bağımsız yeniden hesap (`eval/score.py`).

Yorumlanacak notlar:
- Kendi set DE→TR'de BLEU farkının güven aralığı sıfırı içeriyorsa (Kişi 1'in raporu öyle diyor, doğrulanacak), fark istatistiksel olarak anlamlı değil.
- Üretim sınırına takılan çıktılar: direct DE→TR'de `flores-devtest-0469` ve `custom-0224` (Kişi 1), ⟨BEKLİYOR: doğrulama⟩.

### 5.2 LLM hakem tercihleri

| Set | Yön | direct | pivot | tie | review | Kapsama | R1-R2 tutarlılığı |
|---|---|---|---|---|---|---|---|
| FLORES | DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| FLORES | TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| Kendi set | DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| Kendi set | TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |

Hakem başına ayrıntı, geçerli karar sayıları ve komutlar: ⟨BEKLİYOR: `eval/reports/judge_*/report.md`⟩. İki dilli inceleme listesi: `review_queue.csv`.

### 5.3 İnsan değerlendirmesi ve κ

| Yön | Karşılaştırılan | κ (insan–konsey) | Kapsama | Doğruluk |
|---|---|---|---|---|
| DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |

İnsan formu dönmediyse: **κ bekliyor**.

## 6. Hata analizi

Adaylar `eval/examples.py` ile sıralanır; sunumdaki örnekler elle seçilip yorumlanır. Her örnekte kaynak, direct, İngilizce ara çeviri, pivot ve referans gösterilir, anlamın hangi adımda değiştiği açıklanır.

| # | Kimlik | Set / yön | Tür | Anlam hangi adımda değişti |
|---|---|---|---|---|
| 1 | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| 2 | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| 3 | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |

Bakılacak türler: sayı ve tarih kaybı, hitap biçimi (Sie/du ↔ siz/sen; İngilizce "you" ayrım yapmaz), dilbilgisel cinsiyet (Ärztin/Arzt; Türkçe ve İngilizcede yok), kurum adları (Wohngeldbehörde, Familienkasse), birleşik sözcükler, üretim sınırı.

## 7. Sınırlar

- FLORES cümleleri özgün olarak İngilizcedir; Almanca ve Türkçe sürümler İngilizceden çevrilmiştir. Bu, İngilizce pivotu FLORES'te kayırabilir. Almanca özgün kendi set bu yüzden ayrıca raporlanır.
- Tek model (600M, distilled); daha büyük NLLB ya da başka bir model aynı sonucu vermeyebilir.
- Kendi set küçük (264) ve üç belgeden; alan dar, güven aralıkları geniş.
- Tek insan değerlendirici, yalnızca FLORES'te ve yön başına 40 madde.
- LLM hakemleri referanssız turlarda da yanılabilir; κ bunu ölçmek için var.

## 8. Teslim edilenler

| Dosya | İçerik |
|---|---|
| `eval/reports/runs_check.md` | Koşu doğrulaması |
| `runs/eval/all/scores.md`, `eval/reports/scores/` | Otomatik skorlar, imzalar, güven aralıkları |
| `eval/reports/judge_*/` | Hakem kararları, rapor, iki dilli inceleme listesi |
| `eval/reports/human/` | Doldurulmuş insan formu özeti, κ |
| `eval/reports/error_candidates.md` | Hata örnekleri |
| ⟨kişisel katkı raporu⟩ | En son |
