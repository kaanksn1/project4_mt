# DE↔TR Kamu Bilgilendirme Seti — dondurulmuş test dosyaları

Dondurma zamanı (yerel): 2026-12-10 20:36. Bu dosyalar model çıktısı görülmeden üretildi; değiştirilmez.

- Kaynak belgeler, URL'ler, yayıncılar ve baskılar: `manifest.csv`
- Hizalama ayrıntıları (LaBSE, yalnızca 1-1, filtreler, ham dosya SHA-256): `summary.md`
- Kimlik: `custom-NNNN`, iki yönde aynı. `group_id` = belge kimliği. `split` = test.
- DRK ve Münster belgeleri iki dilli tek PDF'tir (aynı baskı); `data_prep/custom/split_bilingual.py` ile DE/TR .txt'ye bölünüp hizalandı.
- Familienkasse belgelerinde Türkçe sürüm daha eski baskıdır; tutarı değişen cümleler "sayılar farklı" filtresinde atıldı.

## Belge başına çift

| group_id | Çift |
|---|---|
| `kg-merkblatt` | 149 |
| `kiz-merkblatt` | 135 |
| `drk-fair1` | 111 |
| `drk-fair2` | 80 |
| `muenster-gesundheit` | 76 |
| **Toplam** | **551** |

## Dosyalar

| Dosya | Satır | SHA-256 |
|---|---|---|
| `data/frozen/custom/custom_deu_Latn-tur_Latn.jsonl` | 551 | `5cf95895fa72ae6c103adfd0443f99c6a2e884ad37579bcbcddee0f7aa47534c` |
| `data/frozen/custom/deu_Latn-tur_Latn.input.jsonl` | 551 | `fbabb05fa3e97b98a725d6ebc920078f549a0c98eb5fe535bb23a2786a2596ba` |
| `data/frozen/custom/deu_Latn-tur_Latn.ref.jsonl` | 551 | `05c00027ad99140e5560376d43bbe2a224f7e2f7735fac4edd6afaf37758bd08` |
| `data/frozen/custom/custom_tur_Latn-deu_Latn.jsonl` | 551 | `0f433daf089ae7d9c99eb75442f4370dbc315d69b19dfd502e29841606039337` |
| `data/frozen/custom/tur_Latn-deu_Latn.input.jsonl` | 551 | `bb1cdd54d8ad36f819feb3002be40899d996fbff905e78a3299143adbe3fa486` |
| `data/frozen/custom/tur_Latn-deu_Latn.ref.jsonl` | 551 | `f7e809a9f8505381d92bdcf13d9c3ce1f8c75d8b351c26b466d19658c748ee15` |
| `data/frozen/custom/summary.md` |  | `d679b478571f2841b18fd1aef13ea7c95bca11cf4b8070460bb0c6ed546f12c0` |
| `data/frozen/custom/manifest.csv` |  | `d74ef8092d777176e7f80152035d830a2d2cd861742a3fa24d921634306b2985` |

`*.input.jsonl`: `example_id`, `source_text` (modele verilen tek girdi). `*.ref.jsonl`: `example_id`, `target_text` (yalnızca puanlamada).
