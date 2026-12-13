# LLM hakem raporu

İşler: `eval/reports/judge/jobs_custom.jsonl` · hakemler: claude, gemini, codex · konsey kuralı: majority · aynı çıktılar otomatik beraberlik

## Kararlar (yön başına)

| Yön | Hakem | direct | pivot | tie | review | kapsama | R1=R2 tutarlılık | R3 uyumu |
|---|---|---|---|---|---|---|---|---|
| deu_Latn-tur_Latn | claude | 65 | 77 | 27 | 31 | 0.845 | 0.905 | 0.934 |
| deu_Latn-tur_Latn | gemini | 50 | 81 | 26 | 43 | 0.785 | 0.855 | 0.918 |
| deu_Latn-tur_Latn | codex | 64 | 87 | 31 | 18 | 0.910 | 0.935 | 0.973 |
| deu_Latn-tur_Latn | **konsey** | 62 | 82 | 25 | 31 | 0.845 | — | — |
| tur_Latn-deu_Latn | claude | 54 | 58 | 42 | 46 | 0.770 | 0.865 | 0.890 |
| tur_Latn-deu_Latn | gemini | 54 | 67 | 40 | 39 | 0.805 | 0.860 | 0.936 |
| tur_Latn-deu_Latn | codex | 62 | 65 | 48 | 25 | 0.875 | 0.915 | 0.962 |
| tur_Latn-deu_Latn | **konsey** | 53 | 62 | 41 | 44 | 0.780 | — | — |

İki dilli incelemeye gidecek maddeler: `review_queue.csv` (101 madde; konsey review: 75, yalnızca R3 çelişkisi: 26).
