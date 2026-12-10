# DE→TR Kamu Bilgilendirme Seti — hizalama özeti

- manifest: `data_prep\custom\manifest.csv (sha256 d74ef8092d777176…)`
- model: `sentence-transformers/LaBSE`
- min_score: `0.7`
- min_words: `4`
- sayi_esitligi: `zorunlu`
- seed: `20261210`
- max_per_doc: `150`
- kg-merkblatt sha256: `de 04e041bf03f02f51… / tr 1efa52670e873b59…`
- kiz-merkblatt sha256: `de 9518a80165f3da39… / tr ce9123c220d9b085…`
- drk-fair1 sha256: `de 3ea5a17af9007a69… / tr 91487f2f310f4fc5…`
- drk-fair2 sha256: `de 5411e89f3a5d029a… / tr 141a0cbb5bb8c932…`
- muenster-gesundheit sha256: `de 98b7c57a42fefd6b… / tr d793dd4942a4abf3…`

**Kabul edilen çift: 551**

| doc_id | DE cümle | TR cümle | 1-1 aday | Kabul | Ret (nedenler) | Birleşme (2-1/1-2) | Atlanan (1-0/0-1) |
|---|---|---|---|---|---|---|---|
| kg-merkblatt | 519 | 515 | 473 | 149 | benzerlik 20, sayilar_farkli 12, uzunluk_orani 8 | 26 | 10 |
| kiz-merkblatt | 195 | 194 | 155 | 135 | benzerlik 6, sayilar_farkli 10 | 21 | 16 |
| drk-fair1 | 194 | 160 | 138 | 111 | benzerlik 3, sayilar_farkli 2, uzunluk_orani 2 | 15 | 33 |
| drk-fair2 | 125 | 102 | 93 | 80 | benzerlik 4, sayilar_farkli 1 | 4 | 29 |
| muenster-gesundheit | 98 | 96 | 82 | 76 | benzerlik 3, sayilar_farkli 2 | 9 | 3 |

Yalnızca 1-1 eşleşmeler çıktıya girer. Birleşmeler ve atlananlar raporda sayılır.
