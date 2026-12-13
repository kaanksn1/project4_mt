# Resmî koşu dosyaları doğrulaması

| Set | Yön | Rota | n | Sonuç | Üretim sınırı (truncated) | Not |
|---|---|---|---|---|---|---|
| flores | deu_Latn-tur_Latn | direct | 1012 | tamam | flores-devtest-0469 |  |
| flores | deu_Latn-tur_Latn | pivot | 1012 | tamam | step1_to_eng: —; step2_to_tgt: — |  |
| flores | tur_Latn-deu_Latn | direct | 1012 | tamam | — |  |
| flores | tur_Latn-deu_Latn | pivot | 1012 | tamam | step1_to_eng: —; step2_to_tgt: — |  |
| custom | deu_Latn-tur_Latn | direct | 264 | tamam | custom-0224 |  |
| custom | deu_Latn-tur_Latn | pivot | 264 | tamam | step1_to_eng: —; step2_to_tgt: — |  |
| custom | tur_Latn-deu_Latn | direct | 264 | tamam | — |  |
| custom | tur_Latn-deu_Latn | pivot | 264 | tamam | step1_to_eng: —; step2_to_tgt: — |  |

## Sekiz koşuda ortak alanlar

- `model`: `facebook/nllb-200-distilled-600M`
- `model_revision`: `f8d333a098d19b4fd9a8b18f94170487ad3f821d`
- `git_commit`: `c4ca248d54da73af73146a59f4471b724669d2b0`
- `result_type`: `pretrained_inference`

## Donanım (ilk kayıt)

```json
{
  "platform": "Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39",
  "machine": "x86_64",
  "processor": "x86_64",
  "device": "cuda:0",
  "torch_cuda": null,
  "torch_hip": "7.2.53211-e1a6bc5663",
  "gpu_count": 1,
  "gpu": "AMD Radeon RX 7800 XT"
}
```
