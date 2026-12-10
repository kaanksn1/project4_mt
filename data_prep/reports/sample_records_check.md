# Veri kontrol raporu (taslak)

- Girdi: `data_prep/samples/sample_records.jsonl`
- SHA-256: `55db507212c5e9d3f4e9e7a5d10a2af2846778f2d9616e84b444c6dcbe20a0d8`
- Dil yönü: `tur_Latn` → `eng_Latn` (NLLB kodları)
- Mod: hazırlık
- Bölmeler: resmî bölmeler (sızıntı = UYARI, silinmez)
- Dolu satır: 15; JSON olarak okunan: 15; şema kontrolünü geçen: 15
- Sonuç: **DEVAM** (0 DURDUR, 11 UYARI bulgusu)

## Kayıt bazında sonuç

| example_id | split | Sonuç | Tetiklenen kontroller |
|---|---|---|---|
| train-000001 (satır 1) | train | GEÇER | — |
| train-000002 (satır 2) | train | UYARI | C07 |
| train-000003 (satır 3) | train | UYARI | C01 |
| train-000004 (satır 4) | train | UYARI | C05 |
| train-000005 (satır 5) | train | GEÇER | — |
| train-000006 (satır 6) | train | UYARI | C03 |
| train-000007 (satır 7) | train | UYARI | C04 |
| train-000008 (satır 8) | train | GEÇER | — |
| train-000009 (satır 9) | train | GEÇER | — |
| validation-000001 (satır 10) | validation | UYARI | C08, C09 |
| validation-000002 (satır 11) | validation | GEÇER | — |
| test-000001 (satır 12) | test | UYARI | C08 |
| test-000002 (satır 13) | test | GEÇER | — |
| train-000010 (satır 14) | train | UYARI | C06 |
| validation-000003 (satır 15) | validation | UYARI | C06, C08 |

## Bulgular

| example_id | Kod | Düzey | Açıklama |
|---|---|---|---|
| train-000003 | C01 | UYARI | hedef boş |
| train-000006 | C03 | UYARI | kaynak ve hedef aynı (çevrilmemiş olabilir) |
| train-000007 | C04 | UYARI | uzunluk oranı 0.08 (kaynak 5 / hedef 64 karakter) |
| train-000004 | C05 | UYARI | sayılar farklı: kaynak [8, 30] / hedef [9, 15] |
| train-000010 | C06 | UYARI | train-000008 ile birebir aynı çift |
| validation-000003 | C06 | UYARI | validation-000001 ile normalize sonrası aynı çift (kopya) |
| train-000002 | C07 | UYARI | train-000001 ile aynı kaynak, farklı hedef — Kişi 5'e bildir |
| test-000001 | C08 | UYARI | train ile örtüşme: kaynak normalize → train-000009; çift normalize → train-000009 |
| validation-000001 | C08 | UYARI | train ile örtüşme: kaynak birebir → train-000008; kaynak normalize → train-000008; çift birebir → train-000008; çift normalize → train-000008 |
| validation-000003 | C08 | UYARI | train ile örtüşme: kaynak normalize → train-000008; çift normalize → train-000008 |
| validation-000001 | C09 | UYARI | group_id=duyuru-05 birden fazla bölümde (train: train-000008, train-000010; validation: validation-000001) |

## Bölüm başına kayıt sayısı (şemayı geçenler)

| Bölüm | Kayıt | Boş çift (C01/F03) |
|---|---|---|
| train | 10 | 1 |
| validation | 3 | 0 |
| test | 2 | 0 |

## Bölümler arası örtüşme (sonraki bölümdeki kayıt sayısı)

| Bölümler | Kaynak birebir | Kaynak normalize | Çift birebir | Çift normalize |
|---|---|---|---|---|
| train ∩ validation | 1 | 2 | 1 | 2 |
| train ∩ test | 0 | 1 | 0 | 1 |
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
