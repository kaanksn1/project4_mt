# DE→TR Kamu Bilgilendirme Seti — hizalama özeti

- manifest: `data_prep\custom\manifest.csv (sha256 1669c1397db0bd0b…)`
- model: `sentence-transformers/LaBSE`
- min_score: `0.7`
- min_words: `4`
- sayi_esitligi: `zorunlu`
- seed: `20261210`
- max_per_doc: `150`
- drk-fair1 sha256: `de 3ea5a17af9007a69… / tr 91487f2f310f4fc5…`
- drk-fair2 sha256: `de 5411e89f3a5d029a… / tr 141a0cbb5bb8c932…`
- muenster-gesundheit sha256: `de 98b7c57a42fefd6b… / tr d793dd4942a4abf3…`

**Kabul edilen çift: 267**

| doc_id | DE cümle | TR cümle | 1-1 aday | Kabul | Ret (nedenler) | Birleşme (2-1/1-2) | Atlanan (1-0/0-1) |
|---|---|---|---|---|---|---|---|
| drk-fair1 | 194 | 160 | 138 | 111 | benzerlik 3, sayilar_farkli 2, uzunluk_orani 2 | 15 | 33 |
| drk-fair2 | 125 | 102 | 93 | 80 | benzerlik 4, sayilar_farkli 1 | 4 | 29 |
| muenster-gesundheit | 98 | 96 | 82 | 76 | benzerlik 3, sayilar_farkli 2 | 9 | 3 |

Yalnızca 1-1 eşleşmeler çıktıya girer. Birleşmeler ve atlananlar raporda sayılır.
