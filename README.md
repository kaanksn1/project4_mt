# German ↔ Turkish translation: direct vs. English pivot

Is German ↔ Turkish better translated directly, or through English? Both routes use the same model (`facebook/nllb-200-distilled-600M`) with the same settings, in both directions, on two test sets.

**Full report:** [`eval/reports/report.md`](eval/reports/report.md)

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
| `contributions/` | Personal contribution reports |

## How to run

Check the runs and recompute the scores (no GPU needed):

```bash
pip install -r eval/requirements.txt
python eval/verify_runs.py --manifest eval/manifests/score.json --out /tmp/runs_check.md
python eval/score.py --manifest eval/manifests/score.json --out /tmp/scores
```

Translate again (needs PyTorch for your hardware):

```bash
pip install -r requirements.txt
python -m mt.direct --config configs/nllb.yaml --input data/frozen/flores/deu_Latn-tur_Latn.input.jsonl \
  --output /tmp/direct.jsonl --src deu_Latn --tgt tur_Latn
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
| Serdar Kaan | Integration, official runs |
| Samed Ortakaya | Data |
| Kemal Arif Karabacıoğlu | Direct route |
| Adnan Demir | Pivot route |
| Ozan Serhan Denizhan | Evaluation, report, presentation |

AI tools were used for code drafting and as LLM judges; details are in the report and the contribution reports.
