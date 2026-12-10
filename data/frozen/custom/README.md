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
| `drk-fair1` | 111 |
| `drk-fair2` | 80 |
| `muenster-gesundheit` | 76 |
| **Toplam** | **267** |

## Dosyalar

| Dosya | Satır | SHA-256 |
|---|---|---|
| `data/frozen/custom/custom_deu_Latn-tur_Latn.jsonl` | 267 | `c4790f16c237f44ddbcaffac1f1749d04d8acbe62f8b77fa4d6693cc81966576` |
| `data/frozen/custom/deu_Latn-tur_Latn.input.jsonl` | 267 | `aa7caf2dac2eb66e34e50f1d37d86d2c6b8d5a9b45afe6d6f6a7a917df026417` |
| `data/frozen/custom/deu_Latn-tur_Latn.ref.jsonl` | 267 | `0d4eac83912e620a4cdd8963d5deac518f7e2df1ed552bd2b49ae9d593ec1333` |
| `data/frozen/custom/custom_tur_Latn-deu_Latn.jsonl` | 267 | `72dae9b7ea60020aac1a5032f03f63e0fc7459d0186cbd0f5a20d71147c9d3e5` |
| `data/frozen/custom/tur_Latn-deu_Latn.input.jsonl` | 267 | `399c1419e7c2f855938ed749677b526215c76cf4c0f67a177b11267f2555db9c` |
| `data/frozen/custom/tur_Latn-deu_Latn.ref.jsonl` | 267 | `98cb8d3eb67c7048be1f540a5a55b5e46cb654335d7610af9b2e129578d7bb2f` |
| `data/frozen/custom/summary.md` |  | `f484c53b3261fc9c9dc928945946b8001e92ac6fa37c664347714b853c57bdf6` |
| `data/frozen/custom/manifest.csv` |  | `1669c1397db0bd0b782f2e44cd087e8988c723c382522c014a5244669c71636c` |

`*.input.jsonl`: `example_id`, `source_text` (modele verilen tek girdi). `*.ref.jsonl`: `example_id`, `target_text` (yalnızca puanlamada).
