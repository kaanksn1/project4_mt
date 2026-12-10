# FLORES+ — dondurulmuş test dosyaları (DE ↔ TR)

Bu dosyalar model çıktısı görülmeden üretildi ve commit edildi. Değiştirilmez.

## Kaynak

- Veri seti: [`openlanguagedata/flores_plus`](https://huggingface.co/datasets/openlanguagedata/flores_plus) (FLORES+)
- Revizyon (commit): `286d1e920e5ad8cf3a5bbbb5baac111d13d082de`
- Lisans: CC BY-SA 4.0. Atıf: FLORES+ / Open Language Data Initiative; NLLB Team (2022); Goyal vd. (2022). Türetilmiş dosyalar aynı lisansla paylaşılır.
- Diller: `deu_Latn`, `tur_Latn` (+ anlam kontrolü için `eng_Latn`)
- Bölümler: devtest (1.012) → `test`, dev (997) → `validation`

## Kimlik kuralı

`flores-<bölüm>-<NNNN>`: FLORES id sırasına göre 1'den başlayan numara. Aynı cümle iki yönde de aynı kimliği taşır.

## Ham dosyalar (data/raw/flores, repoda yok)

| Dosya | SHA-256 |
|---|---|
| `data/raw/flores/dev/deu_Latn.jsonl` | `97d8ef6707f18a9ea17210ad001fde21721e9f6a3b5647ccc791266fbbd0201c` |
| `data/raw/flores/dev/eng_Latn.jsonl` | `5b0267273e0ccc7c2c935f9cb19070f26e4c04775180220ea1a33f72bacbe037` |
| `data/raw/flores/dev/tur_Latn.jsonl` | `e80799362524cd5c8cf6dd883c7c4eb353adaeaa6c3227ca788563dc6f4292b5` |
| `data/raw/flores/devtest/deu_Latn.jsonl` | `d221bb2bd72b2ec433fd6b93d25045acbef3038eb0b61b7f6315ba1bb3585d6a` |
| `data/raw/flores/devtest/eng_Latn.jsonl` | `afa116a2ffb7de95aa320c11c229301d76a8108cba3125744c10304ffaa128bd` |
| `data/raw/flores/devtest/tur_Latn.jsonl` | `fa764b3a62fb07b8290ede7f64846efab229227670985bc2ca3acd141efa69c7` |

## Dondurulmuş dosyalar (yalnızca devtest = test)

| Dosya | Satır | SHA-256 |
|---|---|---|
| `data/frozen/flores/deu_Latn-tur_Latn.input.jsonl` | 1012 | `7021bb1eb7aaea176c1bf40f57ec545f4b312f4d27719eef4a7af057de1b793b` |
| `data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl` | 1012 | `f6f74175c05ca55b505bc2a9d621ca009a7f9b32a0723f9d23ce3eed1b1c455c` |
| `data/frozen/flores/tur_Latn-deu_Latn.input.jsonl` | 1012 | `362c14c5232325313c09254dc20cc5d85e73e24617c7c1f8f6ee5b803f3b6204` |
| `data/frozen/flores/tur_Latn-deu_Latn.ref.jsonl` | 1012 | `254b95857783e9eeff5d8922736fdee0c41dcf9efea7b59c78603dcf8f69f9cd` |

`*.input.jsonl`: `example_id`, `source_text` (modele verilen tek girdi). `*.ref.jsonl`: `example_id`, `target_text` (yalnızca puanlamada kullanılır).

## İşlenmiş yön dosyaları (data/processed/flores, gitignore'da)

| Dosya | Kayıt (test + validation) |
|---|---|
| `data/processed/flores/flores_deu_Latn-tur_Latn.jsonl` | 2009 |
| `data/processed/flores/flores_tur_Latn-deu_Latn.jsonl` | 2009 |

## Veri raporu notları

- FLORES+'ta Almanca ve Türkçe metinlerin ikisi de İngilizce asıldan çevrilmiştir; bu durum İngilizce üzerinden giden pivot rotayı kayırabilir.
- 10 cümlelik anlam kontrolü: `data_prep/reports/flores_spotcheck.md`.

## Yeniden üretme

```bash
python data_prep/flores/prepare_flores.py --revision 286d1e920e5ad8cf3a5bbbb5baac111d13d082de
```
