# German ↔ Turkish translation: direct vs. English pivot

Is German ↔ Turkish better translated directly, or through English? Both routes use the same model (`facebook/nllb-200-distilled-600M`) with the same settings, in both directions, on two test sets.

[Full report](eval/reports/report.md) · [Results tables](eval/reports/results_tables.md) · [Run verification](eval/reports/runs_check.md)

## Results

| Test set (sentences) | Direction | BLEU direct | BLEU pivot | chrF++ direct | chrF++ pivot |
|---|---|---|---|---|---|
| FLORES+ devtest (1,012) | DE→TR | 16.6 | **17.5** | 46.3 | **47.0** |
| FLORES+ devtest (1,012) | TR→DE | 21.0 | **22.7** | 48.0 | **50.0** |
| Public-service texts (264) | DE→TR | 15.1 | **16.1** | 41.6 | **43.1** |
| Public-service texts (264) | TR→DE | **23.5** | 21.0 | **49.5** | 48.2 |

- The pivot leads in three of four cases, by small margins. For public-service DE→TR the BLEU difference is not significant.
- Three LLM judges preferred the pivot, but their agreement with a bilingual human rater was moderate for DE→TR (κ = 0.57) and low for TR→DE (κ = 0.19).

## Repository

| Folder | Contents |
|---|---|
| `mt/`, `configs/` | Translation code and settings |
| `data/`, `data_prep/` | Test data and the scripts that prepared it |
| `runs/` | Official translations and run records |
| `eval/` | Scoring, LLM judges, human evaluation and report |
| [`contributions/`](contributions/) | Personal contribution reports |

## How to run

Check the recorded runs and recompute the scores without a GPU.

```text
python -m pip install -r eval/requirements.txt
python eval/verify_runs.py --manifest eval/manifests/score.json --out artifacts/runs_check.md
python eval/score.py --manifest eval/manifests/score.json --out artifacts/scores
```

To rebuild the council decisions and human calibration from the saved verdicts, see the [evaluation instructions](eval/README.md). The PowerPoint is submitted separately. Its generator and inputs are in [`sunum/`](sunum/).

To translate again, install PyTorch for your hardware and run the route with the shared configuration.

```text
python -m pip install -r requirements.txt
python -m mt.direct --config configs/nllb.yaml --input data/frozen/flores/deu_Latn-tur_Latn.input.jsonl --output artifacts/direct.jsonl --src deu_Latn --tgt tur_Latn
```

`mt.pivot` takes the same arguments.

## Data licences

| Source | Licence |
|---|---|
| FLORES+ (`openlanguagedata/flores_plus`) | CC BY-SA 4.0 |
| DRK Euskirchen "Fair für alle" 1 and 2 (189 pairs) | CC BY-SA 3.0 DE |
| Stadt Münster health guide (75 pairs) | No open licence stated; redistribution permission not confirmed |

## Team

| Member | Role |
|---|---|
| [Serdar Kaan Kesen](contributions/SERDAR_KAAN_KESEN_220911810_kaanksn1.md) | Integration, official runs and scores, Codex judge |
| [Samed Ortakaya](contributions/SAMED_ORTAKAYA_210901024_SmtOrtakaya.md) | Data |
| [Kemal Arif Karabacıoğlu](contributions/KEMAL_ARIF_KARABACIOGLU_220911802_kemalarif.md) | Direct route |
| [Adnan Demir](contributions/ADNAN_DEMIR_220911784_adnan-demir.md) | Pivot route |
| [Ozan Serhan Denizhan](contributions/OZAN_SERHAN_DENIZHAN_220911758_serhandenizhan.md) | Evaluation, report, presentation |

AI tools were used for code drafting and as LLM judges; details are in the report and the contribution reports.
