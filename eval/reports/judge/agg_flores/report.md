# LLM hakem raporu

İşler: `eval/reports/judge/jobs_flores.jsonl` · hakemler: claude, gemini, codex · konsey kuralı: majority · aynı çıktılar otomatik beraberlik

## Kararlar (yön başına)

| Yön | Hakem | direct | pivot | tie | review | kapsama | R1=R2 tutarlılık | R3 uyumu |
|---|---|---|---|---|---|---|---|---|
| deu_Latn-tur_Latn | claude | 67 | 81 | 13 | 39 | 0.805 | 0.860 | 0.936 |
| deu_Latn-tur_Latn | gemini | 71 | 79 | 9 | 41 | 0.795 | 0.880 | 0.903 |
| deu_Latn-tur_Latn | codex | 73 | 90 | 14 | 23 | 0.885 | 0.915 | 0.967 |
| deu_Latn-tur_Latn | **konsey** | 71 | 83 | 9 | 37 | 0.815 | — | — |
| tur_Latn-deu_Latn | claude | 47 | 83 | 9 | 61 | 0.695 | 0.785 | 0.885 |
| tur_Latn-deu_Latn | gemini | 50 | 92 | 12 | 46 | 0.770 | 0.845 | 0.911 |
| tur_Latn-deu_Latn | codex | 58 | 99 | 13 | 30 | 0.850 | 0.920 | 0.924 |
| tur_Latn-deu_Latn | **konsey** | 52 | 94 | 11 | 43 | 0.785 | — | — |

## İnsana göre kalibrasyon (review = çekimser)

| Yön | Hakem | n (insan karar verdi) | hakem karar verdi | kapsama | doğruluk (karar verilen) | doğru / tümü | Cohen κ |
|---|---|---|---|---|---|---|---|
| deu_Latn-tur_Latn | claude | 39 | 30 | 0.769 | 0.800 | 0.615 | 0.649 |
| deu_Latn-tur_Latn | gemini | 39 | 32 | 0.821 | 0.719 | 0.590 | 0.517 |
| deu_Latn-tur_Latn | codex | 39 | 34 | 0.872 | 0.706 | 0.615 | 0.492 |
| deu_Latn-tur_Latn | **konsey** | 39 | 32 | 0.821 | 0.750 | 0.615 | 0.566 |
| tur_Latn-deu_Latn | claude | 37 | 24 | 0.649 | 0.500 | 0.324 | 0.217 |
| tur_Latn-deu_Latn | gemini | 37 | 28 | 0.757 | 0.500 | 0.378 | 0.208 |
| tur_Latn-deu_Latn | codex | 37 | 25 | 0.676 | 0.520 | 0.351 | 0.237 |
| tur_Latn-deu_Latn | **konsey** | 37 | 26 | 0.703 | 0.500 | 0.351 | 0.191 |

İki dilli incelemeye gidecek maddeler: `review_queue.csv` (102 madde; konsey review: 80, yalnızca R3 çelişkisi: 22).
