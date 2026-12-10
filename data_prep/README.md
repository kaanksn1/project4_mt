# Kişi 2 — Veri Hazırlığı

> **Proje düzeni (10 Aralık yönergesi):** İngilizce olmayan iki dil arasında
> seçilen bir yönde, aynı held-out kaynak cümleler aynı NLLB modeliyle iki
> rotadan çevrilir: **direct** (kaynak → hedef) ve **pivot** (kaynak →
> `eng_Latn` → hedef). Model eğitimi zorunlu değil; veri tarafının işi sabit
> test kimlikleri ve referansları hazırlamak. Dil çifti ve veri seti henüz seçilmedi.
>
> Buradaki örnekler **uydurmadır** (Week 11 slaytlarındaki servis duyurusu
> örneklerinden türetildi). `tur_Latn → eng_Latn` yönü yalnızca sentetik test
> için kullanılıyor; gerçek projede İngilizce uç dil olamaz.
> Eşikler taslaktır; gerçek veri gelince train dağılımına göre sabitlenir.

## İçerik

| Dosya | Ne işe yarar |
|---|---|
| `check_data.py` | Kayıt kontrolleri (yalnızca standart kütüphane, Python 3.9+) |
| `samples/sample_records.jsonl` | 15 uydurma kayıt: temiz, boş, hizasız, tekrar, aynı duyurunun kopyası, bölümler arası örtüşme |
| `samples/sample_broken.jsonl` | İşlemi durduran hatalar: tekrar kimlik, eksik alan, geçersiz split, bozuk JSON |
| `reports/*.md` | İki örnek dosya için script'in ürettiği gerçek raporlar |
| `tests/test_check_data.py` | 36 birim testi |
| `kontrol_listesi.md` | Veri geldiğinde uygulanacak tam kontrol listesi |

## Çalıştırma ve doğrulama

Dil kodları **zorunludur** ve NLLB dil-yazı kodu olmalıdır (`tur_Latn`,
`kmr_Latn`, `eng_Latn` …). `tr`, `en` gibi kısa kodlar reddedilir. Varsayılan
yön yoktur.

```bash
python data_prep/check_data.py data_prep/samples/sample_records.jsonl \
    --src-lang tur_Latn --tgt-lang eng_Latn --report data_prep/reports/sample_records_check.md
# [check_data] 15 JSON kayıt | 0 DURDUR | 11 UYARI  (çıkış kodu 0)

python data_prep/check_data.py data_prep/samples/sample_broken.jsonl \
    --src-lang tur_Latn --tgt-lang eng_Latn --report data_prep/reports/sample_broken_check.md
# [check_data] 4 JSON kayıt | 4 DURDUR | 0 UYARI    (çıkış kodu 1)

# Nihai değerlendirme (held-out test) dosyası:
python data_prep/check_data.py <test.jsonl> --src-lang <kod> --tgt-lang <kod> --final-eval

python -m unittest discover -s data_prep/tests      # Ran 36 tests ... OK
```

### Gerçek veri öncesi yapılan üç düzeltme (10 Aralık)

| # | Sorun | Düzeltme | Testler |
|---|---|---|---|
| 1 | Boş dosya, test kaydı olmayan dosya ve kaynağı/referansı boş test kaydı kontrolden geçebiliyordu. | Kayıt yoksa her modda `F01` DURDUR. `--final-eval` modunda test kaydı yoksa `F02`, test kaynağı veya referansı boşsa `F03` DURDUR. Test satırı **silinmez**, nedeni raporda yazılır. | `EmptyAndFinalEvalTests` (7) |
| 2 | Dil varsayılan olarak `tr → en` alınıyordu. Türkçe büyük/küçük harf kuralı yalnız `tr` koduna bağlıydı; `tur_Latn` ile verildiğinde normalize örtüşme kaçıyordu. | `--src-lang` / `--tgt-lang` zorunlu, NLLB kodu doğrulanıyor, iki taraf aynı olamaz. Noktalı/noktasız i kuralı NLLB koduna bağlandı (`tur_Latn`, `azj_Latn`, `crh_Latn`), kaynak ve hedefte ayrı uygulanıyor. | `LanguageCodeTests` (9) |
| 3 | `str.splitlines()` metin içindeki U+2028 (ve U+2029, U+0085, form feed) karakterinde kaydı bölüyordu; geçerli kayıt iki bozuk JSON satırı gibi raporlanıyordu. | Okuyucu yalnız fiziksel LF/CRLF satırlarıyla bölüyor; rapordaki satır sayısı da aynı kuralı kullanıyor. | `LineSplittingTests` (4) |

Raporu iki kez üretip karşılaştırdım; aynı çıktı oluşuyor (rapor zaman damgası
içermiyor, girdi dosyasının SHA-256'sını içeriyor). Python 3.13 ile çalıştırıldı.

---

## 1. Veri biçimi (ekip taslağıyla aynı)

JSONL, her satır bir kayıt:

```json
{"example_id": "train-000001", "source_text": "Servis bugün kampüse uğramıyor.", "target_text": "The shuttle does not stop at campus today.", "split": "train", "group_id": "duyuru-01"}
```

- Zorunlu: `example_id`, `source_text`, `target_text`, `split` (`train` / `validation` / `test`)
- İsteğe bağlı: `group_id` veya `document_id` (kaynak veri sağlıyorsa)
- Tahmin girdisi: `example_id`, `source_text` — tahmin çıktısı: `example_id`, `prediction_text`

## 2. Örnek kimliği nasıl benzersiz ve tekrar üretilebilir kalır?

1. **Veri seti kimlik veriyorsa** onu kullanırım: `{split}-{orijinal_id}`.
2. **Vermiyorsa** kimlik, ham dosyadaki satır sırasından üretilir:
   `{split}-{satır_no:06d}` (1'den başlar). Ham dosyalar hash'le dondurulduğu
   için aynı komut her seferinde aynı kimlikleri üretir.
3. Kimlik **filtrelemeden önce** atanır ve sonra hiç değişmez. Elenen kayıtlar
   numarayı boşaltır (boşluk kalabilir), yeniden numaralama yapılmaz. Böylece
   karantina raporundaki kimlik ham veriye geri izlenebilir.
4. Kimlik tekrar ederse işlem durur (S04).

## 3. Satırlar karışırsa kaynak ile hedef nasıl eşleşir?

- Ham veri iki ayrı dosya gelirse (ör. `train.tr` + `train.en`), satır sayıları
  **eşit değilse işlem durur**. Eşitse tek seferde birleştirilip kimlik atanır.
- Bundan sonra kaynak ve hedef **aynı JSON kaydında** taşınır; hiçbir aşamada iki
  ayrı satır listesi olarak tutulmaz. Karıştırma (shuffle) bütün kaydı taşır.
- Tahmin ile referans **satır sırasıyla değil, `example_id` ile** eşleşir (Kişi 5).
- Satır kayması (off-by-one) script'le her zaman yakalanmaz; C04 (uzunluk oranı)
  ve C05 (sayı) ardışık satırlarda topluca uyarı veriyorsa kayma şüphesi vardır,
  rastgele örneklemle elle kontrol edilir.

## 4. Neyi raporlarım, neyde işlemi durdururum?

**DURDUR** — veri yapısı bozuk, devam edilmez:

| Kod | Durum |
|---|---|
| S01 | Dosya UTF-8 değil veya satır geçerli JSON değil |
| S02 | Zorunlu alan eksik ya da metin değil |
| S03 | `split` değeri train / validation / test dışında |
| S04 | `example_id` boş veya tekrar ediyor |
| — | İki dosyalı ham veride kaynak/hedef satır sayısı farklı (birleştirme adımında; henüz kodlanmadı) |
| — | Ham test dosyasının hash'i dondurulan değerden farklı (veri gelince kodlanacak) |
| C08, C09 | Bölmeleri **biz** ürettiysek bölümler arası örtüşme (`--own-splits`) |

**UYARI** — kayıt raporlanır; train'de karantina adayı, validation/test **silinmez**:

| Kod | Durum | Ne yapılır |
|---|---|---|
| C01 | Kaynak veya hedef boş | Train: karantina. Val/test: rapor |
| C02 | Kontrol / görünmez karakter | Temizlenir, sayısı raporlanır |
| C03 | Kaynak = hedef (çevrilmemiş) | Train: karantina. Val/test: rapor |
| C04 | Uzunluk oranı > 3 veya < 1/3 | Elle bakılır |
| C05 | Sayılar farklı | Elle bakılır |
| C06 | Aynı bölümde tekrar (birebir veya normalize kopya) | Tekilleştirme kararı raporlanır |
| C07 | Aynı kaynak, farklı hedef | Silinmez; çoklu referans adayı, Kişi 5'e bildirilir |
| C08 | Resmî bölmelerde bölümler arası örtüşme | Silinmez; birebir ve normalize ayrı sayılır |
| C09 | Aynı grup/belge farklı bölümlerde | Raporlanır |

## 5. Bugünkü kontrol tablosu (script'in gerçek çıktısı)

`samples/sample_records.jsonl`:

| Kayıt | Durum | Kontrol | Sonuç |
|---|---|---|---|
| train-000001 | Temiz çift | Tümü | **GEÇER** |
| train-000002 | train-000001 ile aynı kaynak, başka geçerli çeviri | C07 | **UYARI** — Kişi 5'e çoklu referans |
| train-000003 | Hedef boş | C01 | **UYARI** — karantina |
| train-000004 | `08:30` ↔ `9:15` (hizasız) | C05 | **UYARI** — elle bakılır |
| train-000005 | "Son servis kalktı" ↔ "The next bus is arriving" | Tümü | **GEÇER** ⚠ otomatik kontrol yakalamaz |
| train-000006 | Kaynak = hedef | C03 | **UYARI** — karantina |
| train-000007 | "Evet." ↔ 64 karakterlik cümle | C04 | **UYARI** — oran 0.08 |
| train-000010 | train-000008 ile birebir aynı | C06 | **UYARI** — tekilleştirme |
| validation-000001 | train-000008 ile birebir aynı, aynı grup | C08, C09 | **UYARI** (kendi bölmemizde DURDUR) |
| validation-000003 | Aynı duyurunun e-posta kopyası (`Servis gecikti!`), **farklı** `group_id` | C06, C08 | **UYARI** — grup kimliği farklı olsa da normalize eşleşmeyle yakalanır |
| test-000001 | `İZMİR SERVİSİ…` ↔ train'deki `İzmir servisi…` | C08 | **UYARI** — yalnızca normalize eşleşme |
| validation-000002, test-000002, train-000008/009 | Temiz | Tümü | **GEÇER** |

`samples/sample_broken.jsonl`: tekrar eden kimlik (S04), eksik `target_text`
(S02), `split: "dev"` (S03), bozuk JSON satırı (S01) → **DURDUR**, çıkış kodu 1.

İki önemli gözlem:

- **train-000005** anlamca yanlış eşleşmiş (Week 11 s.13 örneği) ama hiçbir
  otomatik kontrol yakalamıyor. Bu yüzden veri gelince her bölümden rastgele
  100 çift + uyarı alanlardan 50 çift elle okunacak.
- **test-000001** yalnızca Türkçeye duyarlı normalizasyonla yakalanıyor.
  Python'da `"İZMİR".lower()` → `"i̇zmi̇r"` (i + birleşik nokta) olduğu için düz
  `lower()` ile bu sızıntı **görünmez**. Normalizasyon: NFC → Türkçe tarafta
  `I→ı`, `İ→i` → küçük harf → noktalama silme → boşluk tekleştirme. İngilizce
  tarafta `I→i` kalır.

## 6. Week 11 slaytlarıyla bağlantı (s.13–20)

Kaynak: `week11-pro-standalone.pptx` (48 slaytlık sürüm).

| Slayt | Konu | Bu çalışmada karşılığı |
|---|---|---|
| 13 | Dil bilgisi doğru ama yanlış kaynağa bağlanmış çift ("Son servis kalktı" ↔ "The next bus is arriving") | train-000005. Otomatik kontrol yakalamıyor → elle örneklem okuması; bulunursa karantina + gerekçe, kayıt izi korunur |
| 14 | Bir Türkçe cümle iki İngilizce cümleye çevrilmiş | İki İngilizce cümle **aynı kayıtta** kalır; satır başına tek cümleye zorlanmaz (yoksa sahte eksik çeviri ve kayma oluşur) |
| 15–19 | Sözcük/öbek hizalaması (bire çok, çoka bir, öbek) | Kişi 3'ün konusu; veri tarafında sözcük hizalaması yapılmaz, yalnızca cümle düzeyi eşleşme denetlenir |
| 20 | Aynı duyurunun web ve e-posta kopyası; rastgele satır bölmesi testi sızdırır | C06 (bölüm içi kopya), C08 (bölümler arası kopya), C09 (grup sızıntısı); validation-000003 örneği |

### Yeni bölümleme gerekirse: kopyalar aynı bölümde

Resmî bölmeler varsa **aynen korunur**, örtüşme yalnızca raporlanır. Kendi
bölmemizi üretmemiz gerekirse:

1. Aynı `group_id`/`document_id`'ye sahip kayıtlar bir gruba girer.
2. Normalize kaynak cümlesi aynı olan kayıtlar da aynı gruba bağlanır (dosya
   adı ya da grup kimliği farklı kopyalar böylece ayrılmaz — s.20 notu).
3. Bu bağlar birleştirilerek bağlantılı gruplar çıkarılır; **her grup bütün
   olarak** tek bölüme atanır (sabit seed, grup kimliğine göre sıralı atama).
4. Bölme sonrası script `--own-splits` ile çalıştırılır; herhangi bir C08/C09
   bulgusu **DURDUR** demektir.

Sık tekrarlanan meşru kalıplar (ör. "Servis gecikti.") yasaklanmaz; politika
ve etkilenen kayıt sayısı rapora yazılır (s.20 öğretim notu).

## 7. Kişi 5 ile arayüz (s.21–37 Kişi 5'te)

Metrik ayarları ve "akıcı ama anlamı değiştiren" çeviri analizi Kişi 5'in
işi. Veri tarafında bunu desteklemek için:

- Normalizasyon yalnızca **karşılaştırma anahtarı** üretir; ham metin
  değiştirilmez. Olumsuzluk eki gibi tek bir ek (`uğruyor` / `uğramıyor`)
  hiçbir ön işleme adımında silinmez veya kısaltılmaz.
- Aynı kaynağa farklı geçerli çeviriler (C07) silinmez, çoklu referans
  adayı olarak Kişi 5'e listelenir.
- Veri seti örnek başına birden fazla referans veriyorsa hepsi aynı
  `example_id` altında korunur.

## 8. Veri kaynağı seçilirken kontrol edeceğim başlıklar

| Başlık | Kontrol |
|---|---|
| Lisans | Ders projesinde kullanım ve repoda örnek paylaşımı serbest mi? Atıf şartı? |
| Dil yönü | Hangi dil kaynak, hangisi hedef? Veri hangi yönde çevrilmiş (orijinal metin hangisi)? |
| Kaynak sürümü | İndirme adresi / kütüphane sürümü / commit; ham dosyaların SHA-256'sı |
| Resmî bölümler | train/validation/test hazır mı? Test referansları açık mı? |
| Örnek sayısı | Bölüm başına çift sayısı; klasik yöntem (IBM EM) ve NMT için yeterli mi? |
| Dosya biçimi | İki paralel metin dosyası mı, TSV/JSONL mi, XML/TMX mi? Kodlama UTF-8 mi? |
| Grup bilgisi | Belge/konuşma kimliği var mı? (Gruplu bölme ve sızıntı kontrolü için) |
| Alan (domain) | Haber, meclis, altyazı, dini metin…; train ile test aynı alandan mı? |
| Referans sayısı | Örnek başına bir mi, birden fazla resmî referans mı? (Kişi 5) |
| Kamu benchmark'ı mı? | Hazır model kullanılırsa test setini önceden görmüş olma riski |

## 9. Sınırlar ve sonraki adım

- Dil tespiti (yanlış dil/yön şüphesi) ve küçük kelime farkları olan
  neredeyse-aynı kopyaların (near-duplicate) tespiti henüz yok; veri ve dil çifti belli olunca eklenecek.
- Eşikler (oran 3, vb.) taslak; gerçek train dağılımıyla sabitlenecek.
- Model eğitimi zorunlu olmadığı için uzunluk filtresi gerekmiyor. Hocanın
  örnek kodundaki `max_new_tokens=96` sınırı uzun test cümlelerini kesebilir;
  bu Kişi 3 ve 4 ile kontrol edilecek. (Fine-tune bonusu seçilirse train
  uzunluk sınırları o zaman belirlenir.)
- Yönerge gelince: ham veri indirme + hash, iki dosyayı birleştirme, filtre
  adımları, gerekirse gruplu bölme ve adım adım sayı raporu bu script'in
  üzerine eklenecek.
