# Veri kontrol raporu (taslak)

- Girdi: `data_prep/samples/sample_broken.jsonl`
- SHA-256: `abfa5d28bf591602890cd4779cd42303155f99e42482fd61cac659c6b92d14a4`
- Dil yönü: `tur_Latn` → `eng_Latn` (NLLB kodları)
- Mod: hazırlık
- Bölmeler: resmî bölmeler (sızıntı = UYARI, silinmez)
- Dolu satır: 5; JSON olarak okunan: 4; şema kontrolünü geçen: 0
- Sonuç: **DURDUR** (4 DURDUR, 0 UYARI bulgusu)

## Kayıt bazında sonuç

| example_id | split | Sonuç | Tetiklenen kontroller |
|---|---|---|---|
| train-000001 (satır 1) | train | DURDUR | S04 |
| train-000001 (satır 2) | train | DURDUR | S04 |
| train-000002 (satır 3) | train | DURDUR | S02 |
| dev-000001 (satır 4) | dev | DURDUR | S03 |
| satır 5 | ? | DURDUR | S01 |

## Bulgular

| example_id | Kod | Düzey | Açıklama |
|---|---|---|---|
| satır 5 | S01 | DURDUR | JSON okunamadı: Expecting ',' delimiter |
| train-000002 | S02 | DURDUR | eksik alan: target_text |
| dev-000001 | S03 | DURDUR | geçersiz split: 'dev' |
| train-000001 | S04 | DURDUR | example_id tekrar ediyor (satırlar: 1, 2) |

## Bölüm başına kayıt sayısı (şemayı geçenler)

| Bölüm | Kayıt | Boş çift (C01/F03) |
|---|---|---|
| train | 0 | 0 |
| validation | 0 | 0 |
| test | 0 | 0 |

## Bölümler arası örtüşme (sonraki bölümdeki kayıt sayısı)

| Bölümler | Kaynak birebir | Kaynak normalize | Çift birebir | Çift normalize |
|---|---|---|---|---|
| train ∩ validation | 0 | 0 | 0 | 0 |
| train ∩ test | 0 | 0 | 0 | 0 |
| validation ∩ test | 0 | 0 | 0 | 0 |

Normalize kuralı: NFC → dile duyarlı küçük harf (azj_Latn, crh_Latn, tur_Latn: I→ı, İ→i; diğerleri str.lower) → noktalama yerine boşluk → boşlukları tekleştirme.

## Kontrol kataloğu

| Kod | Kontrol | Düzey | Ne yapılır |
|---|---|---|---|
| S01 | Satır geçerli bir JSON nesnesi | DURDUR | Dosya düzeltilir |
| S02 | Zorunlu alanlar var ve metin (string) | DURDUR | Dosya düzeltilir |
| S03 | split değeri train / validation / test | DURDUR | Eşleme kuralı düzeltilir |
| S04 | example_id boş değil ve benzersiz | DURDUR | Kimlik üretimi düzeltilir |
| F01 | Dosyada en az bir geçerli kayıt var | DURDUR | Boş veya tamamen bozuk dosya; kaynak dosya kontrol edilir |
| F02 | Nihai değerlendirmede en az bir test kaydı var (--final-eval) | DURDUR | Yanlış dosya veya split eşlemesi; düzeltilir |
| F03 | Nihai değerlendirmede test kaynağı ve referansı dolu (--final-eval) | DURDUR | Satır silinmez; kaynak veri düzeltilir veya ekipçe karar verilir |
| C01 | Kaynak veya hedef boş | UYARI | Train: karantina; val/test: rapor |
| C02 | Kontrol / görünmez karakter | UYARI | Temizlenir, sayısı raporlanır |
| C03 | Kaynak ile hedef aynı (çevrilmemiş) | UYARI | Train: karantina; val/test: rapor |
| C04 | Karakter uzunluğu oranı > 3 veya < 1/3 | UYARI | Hizasızlık şüphesi, elle bakılır |
| C05 | Kaynak ve hedefteki sayılar farklı | UYARI | Hizasızlık şüphesi, elle bakılır |
| C06 | Aynı bölümde tekrar eden çift (birebir veya normalize) | UYARI | Train: tekilleştirme kararı raporlanır |
| C07 | Aynı kaynak, farklı hedef (aynı bölüm) | UYARI | Silinmez; çoklu referans adayı, Kişi 5'e bildirilir |
| C08 | Bölümler arası örtüşme (kaynak/çift, birebir/normalize) | UYARI | Resmî bölüm: silinmez, raporlanır. Kendi bölmemiz: DURDUR |
| C09 | Aynı grup/belge farklı bölümlerde | UYARI | Resmî bölüm: raporlanır. Kendi bölmemiz: DURDUR |
