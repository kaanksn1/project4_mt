# DE↔TR Kamu Bilgilendirme Seti — dondurulmuş test dosyaları

Dondurma zamanı (yerel): 2026-12-10 21:34. Bu dosyalar model çıktısı görülmeden üretildi; değiştirilmez.

- Kaynak belgeler, URL'ler, yayıncılar ve baskılar: `manifest.csv`
- Hizalama ayrıntıları (LaBSE, yalnızca 1-1, filtreler, ham dosya SHA-256): `summary.md`
- Kimlik: `custom-NNNN`, iki yönde aynı. `group_id` = belge kimliği. `split` = test.
- DRK ve Münster belgeleri iki dilli tek PDF'tir (aynı baskı); `data_prep/custom/split_bilingual.py` ile DE/TR .txt'ye bölünüp hizalandı.
- Familienkasse broşürleri (Kindergeld, Kinderzuschlag) çıkarıldı: Almanca ve Türkçe sürümlerin aynı baskı olduğu doğrulanamadı (Türkçe sürüm daha eski baskı; Kaan'ın denemesinde tutarlar farklı çıktı). Ekip kararı, 10 Aralık.

## Belge başına çift

| group_id | Çift |
|---|---|
| `drk-fair1` | 109 |
| `drk-fair2` | 80 |
| `muenster-gesundheit` | 75 |
| **Toplam** | **264** |

## Dosyalar

| Dosya | Satır | SHA-256 |
|---|---|---|
| `data/frozen/custom/custom_deu_Latn-tur_Latn.jsonl` | 264 | `8e8765a4dc9af12653df551c6152edbb500b3cfc593fed4d5be3b67d16901e0d` |
| `data/frozen/custom/deu_Latn-tur_Latn.input.jsonl` | 264 | `6027cf1bbbb9bbdda3bb1a0ef0bf7f4273477fe455e4529b29eee7bdccbd97fb` |
| `data/frozen/custom/deu_Latn-tur_Latn.ref.jsonl` | 264 | `13fd3086481b442a4b2ae603c2cafcd4b6095a78863d9d1d68faa99b30bc1964` |
| `data/frozen/custom/custom_tur_Latn-deu_Latn.jsonl` | 264 | `ebe31223d09b97e1a20cd75c966e239b5510484250fa707a5bf8394110acfe24` |
| `data/frozen/custom/tur_Latn-deu_Latn.input.jsonl` | 264 | `ef6433e5f80b342bc425e2435497649fd7ac7a89970c01d65da087d7daaa08d1` |
| `data/frozen/custom/tur_Latn-deu_Latn.ref.jsonl` | 264 | `87fadeddda4b28fd2b5cbaf6bb106a033bd009cca9a8bbee2acaa2ffe93fa26c` |
| `data/frozen/custom/summary.md` |  | `f484c53b3261fc9c9dc928945946b8001e92ac6fa37c664347714b853c57bdf6` |
| `data/frozen/custom/manifest.csv` |  | `1669c1397db0bd0b782f2e44cd087e8988c723c382522c014a5244669c71636c` |
| `data/frozen/custom/cleaning_report.md` |  | `c787d05e149e22a33efcbe15900eea3d0c19b4ddf7c3e6bd49b2d2690d3c1c86` |

`*.input.jsonl`: `example_id`, `source_text` (modele verilen tek girdi). `*.ref.jsonl`: `example_id`, `target_text` (yalnızca puanlamada).

## Son temizlik (10 Aralık, model çıktısından önce)

PDF satır sonu tireleri Türkçe metinden kaldırıldı, başa yapışmış URL/başlık artıkları silindi (5 çift), baş kısmı kopuk 3 çift çıkarıldı; ayrıntı `cleaning_report.md`, kural `data_prep/custom/clean_frozen.py`.

## Lisans ve iki dilli kontrol

Kaynakların lisans ve kullanım notu ile iki dilli hizalama kontrolü: LISANS_VE_KONTROL.md.
