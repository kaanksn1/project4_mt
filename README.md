# Project 4: German ↔ Turkish, direct translation vs. English pivot

With one model (`facebook/nllb-200-distilled-600M`), is German ↔ Turkish better translated directly, or through English (source → English → target)? Both directions, two test sets, the same decoding settings on both routes.

- **Report:** [`eval/reports/report.md`](eval/reports/report.md)
- **Presentation:** [`sunum/proje4_sunum.pptx`](sunum/proje4_sunum.pptx)
- **Personal contribution reports:** [`contributions/`](contributions/)

## Results

| Set | Direction | BLEU direct | BLEU pivot | chrF++ direct | chrF++ pivot |
|---|---|---|---|---|---|
| FLORES+ devtest (1,012) | DE→TR | 16.6 | 17.5 | 46.3 | 47.0 |
| FLORES+ devtest (1,012) | TR→DE | 21.0 | 22.7 | 48.0 | 50.0 |
| Public-service (264) | DE→TR | 15.1 | 16.1 | 41.6 | 43.1 |
| Public-service (264) | TR→DE | 23.5 | 21.0 | 49.5 | 48.2 |

The public-service DE→TR difference is not significant on BLEU. Three LLM judges preferred the pivot, but their agreement with a bilingual human rater was moderate for DE→TR (κ = 0.57) and low for TR→DE (κ = 0.19). See the report for details and limitations.

## Layout

| Path | Contents |
|---|---|
| `mt/` | Direct and pivot routes, shared NLLB call |
| `configs/nllb.yaml` | Model revision and decoding settings used by both routes |
| `data/frozen/` | Frozen test inputs and references |
| `data_prep/` | Scripts and checks that produced the data |
| `runs/` | Official translations, run records (`*.run.json`) and score table |
| `eval/` | Scoring, LLM judge, blind human forms, run verification |
| `eval/reports/` | Scores, judge verdicts, human decisions, report |
| `sunum/` | Presentation and the scripts that build it |

## Reproducing the numbers

Run from the repository root. No GPU is needed for evaluation.

```bash
pip install -r eval/requirements.txt
```

Check the eight official runs:

```bash
python eval/verify_runs.py --manifest eval/manifests/score.json --out /tmp/runs_check.md
```

Recompute BLEU and chrF++:

```bash
python eval/score.py --manifest eval/manifests/score.json --out /tmp/scores
```

Re-aggregate the stored judge verdicts (FLORES; for the public-service set replace `flores` with `custom` and drop `--human`):

```bash
python eval/llm_judge.py aggregate --jobs eval/reports/judge/jobs_flores.jsonl \
  --results eval/reports/judge/claude_flores.jsonl eval/reports/judge/gemini_flores.jsonl eval/reports/judge/codex_flores.jsonl \
  --human eval/reports/human/collected.jsonl --out /tmp/agg_flores
```

Translating again needs the packages in `requirements.txt` and a PyTorch build for your GPU:

```bash
python -m mt.direct --config configs/nllb.yaml --input data/frozen/flores/deu_Latn-tur_Latn.input.jsonl \
  --output /tmp/direct.jsonl --src deu_Latn --tgt tur_Latn
```

`mt.pivot` takes the same arguments.

## Data and licences

- FLORES+ (`openlanguagedata/flores_plus`): CC BY-SA 4.0. See `data/frozen/flores/README.md`.
- DRK Euskirchen "Fair für alle" 1 and 2 (189 pairs): CC BY-SA 3.0 DE.
- Stadt Münster health guide (75 pairs): no open licence stated; permission to redistribute has not been confirmed. See `data/frozen/custom/LISANS_VE_KONTROL.md`.

## Team

Serdar Kaan (integration, official runs), Samed Ortakaya (data), Kemal Arif Karabacıoğlu (direct route), Adnan Demir (pivot route), Ozan Serhan Denizhan (evaluation, report, presentation).

AI tools were used for code drafting and as LLM judges; see the report and the contribution reports.
