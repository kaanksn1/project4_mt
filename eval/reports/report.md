# Project 4 — German ↔ Turkish: direct translation vs. English pivot

> Draft (Person 5, 11 Dec). Places marked `⟨PENDING: …⟩` are filled in once the official run files, judge decisions and the completed human form arrive. Every number comes from a file in the repository; the source file is named under each table.

## 1. Question

With the same multilingual model (NLLB-200 600M), is German ↔ Turkish translation better done **directly** from source to target, or **through English as a pivot** (source → English → target)? The two directions are studied separately: German → Turkish (primary) and Turkish → German.

## 2. Systems

| | Direct | Pivot |
|---|---|---|
| Steps | source → target (1 model call) | source → `eng_Latn` → target (2 calls) |
| Code | `mt/direct.py` (Person 3) | `mt/pivot.py` (Person 4) |
| Intermediate output | — | `pivot_en_text` (kept in the output file) |

Both routes use the same shared call (`mt/nllb.py`) and the same config file (`configs/nllb.yaml`); the only thing that differs between them is the route.

| Setting | Value | Note |
|---|---|---|
| Model | `facebook/nllb-200-distilled-600M` | revision `f8d333a0`, `pytorch_model.bin` sha256 `c266c2cf…cc42` |
| Decoding | `num_beams=4`, `do_sample=false` | instructor's default (study slide 31), deterministic |
| `max_new_tokens` | 256 | The instructor's example uses 96. The longest frozen sources are 103–111 tokens (measured on the source side only), so 256 was chosen. Outputs that hit the limit are listed under `truncated` in the run record. |
| `batch_size`, `seed` | 8, 42 | |
| Result type | `pretrained_inference` | no fine-tuning |
| Hardware | ⟨PENDING: `hardware` in the run records (GPU name, ROCm version)⟩ | Person 1, WSL2 / ROCm |

## 3. Data

| Set | Source | Items per direction | Note |
|---|---|---|---|
| FLORES+ devtest | `openlanguagedata/flores_plus`, revision `286d1e92`, CC BY-SA 4.0 | 1,012 | General domain, professional translation |
| DE↔TR public-service set | DRK Euskirchen "Fair für alle" 1 and 2, Münster health guide (bilingual official PDFs) | 264 | German original, official Turkish translation |

Steps for the public-service set (Person 2; final cleaning by Person 5):
1. The bilingual PDFs were split into German and Turkish texts and aligned with LaBSE, keeping 1-1 sentence pairs only.
2. The Familienkasse brochures were removed: we could not confirm that the German and Turkish versions were the same edition.
3. Final cleaning before any model output was seen (`data/frozen/custom/cleaning_report.md`): 12 Turkish line-break hyphens joined, 5 URL/heading leftovers removed, 3 pairs cut mid-sentence dropped. 267 → 264 pairs.
4. `check_data.py --final-eval`: 0 STOP, 0 WARNING in both directions.

**Alignment quality check.** 20 pairs, drawn in proportion to document size (8/6/6) with a fixed seed (`eval/alignment/alignment_check_sample.csv`), were given to the independent rater with the question "same meaning?".

| Yes | Partly | No |
|---|---|---|
| ⟨PENDING⟩ | ⟨PENDING⟩ | ⟨PENDING⟩ |

## 4. Evaluation design (registered before any output)

The sampling plans were generated and committed before any model output existed (`eval/plan/*.json`, seed `20261211`). The plan commit precedes the output commit, which can be checked in the git history.

| Layer | Scope | Tool |
|---|---|---|
| Automatic scores | Full sets, 4 set × direction combinations | sacreBLEU 2.6: BLEU, chrF++; paired bootstrap (1,000 samples, seed `20261212`), 95% confidence interval |
| LLM judges | 200 items per set × direction | 3 rounds × 3 judges, council |
| Human (blind A/B) | FLORES only, 40 items per direction (first 30 required), drawn from the judge subset | Independent bilingual rater, dictionary only |

### 4.1 LLM judges

- **Judges:** Claude Sonnet 5.5 (`claude -p`), Gemini 4 Hydrogen (Medium) (`agy`), Codex ⟨PENDING: model name⟩.
- **Rounds:**
  - R1: blind, random A/B order.
  - R2: blind, A/B swapped, in a separate process. If R1 ≠ R2 the item becomes `review` (position bias).
  - R3: with the reference. If it contradicts the blind verdict, the item becomes `review` and goes to the bilingual review list.
- **Council:** unanimous. If even one judge differs, the item is `review`.
- Two identical translations count as `tie` automatically and are not sent to the judges.
- Unreadable or unrun rounds are reported with their own reason, never silently dropped.

### 4.2 Human evaluation and agreement

- The form shows only the source and two candidates (A/B). No route names, reference, English intermediate or LLM verdicts.
- The A/B mapping (`mapping.json`) was committed before the form was sent.
- Decisions are converted to route labels: `direct` / `pivot` / `tie` / `review`. "Not sure" counts as abstention.
- **Cohen's κ** is computed per direction, between the human and the council, on route labels. Reported: κ, number of items compared, judge coverage, accuracy on decided items.

### 4.3 Verification

Before evaluation, `eval/verify_runs.py` checks each of the eight runs for:
- IDs matching the reference exactly, and the record count
- empty or duplicate predictions
- input and output SHA-256 in the run record
- route, languages and shared decoding settings
- `git_dirty`
- the same model, revision and commit across all eight runs

Result: ⟨PENDING: `eval/reports/runs_check.md`⟩.

## 5. Results

### 5.1 Automatic scores

| Set | Direction | BLEU direct | BLEU pivot | Δ (95% CI) | chrF++ direct | chrF++ pivot | Δ (95% CI) |
|---|---|---|---|---|---|---|---|
| FLORES | DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| FLORES | TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| Public-service | DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| Public-service | TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |

sacreBLEU signatures: ⟨PENDING⟩. Source: `runs/eval/all/scores.md` (Person 1) and an independent recomputation (`eval/score.py`).

Notes for interpretation:
- If the confidence interval of the BLEU difference for the public-service set, DE→TR, contains zero (Person 1's report says so; to be verified), the difference is not statistically significant.
- Outputs that hit the generation limit: `flores-devtest-0469` and `custom-0224` in direct DE→TR (Person 1), ⟨PENDING: verification⟩.

### 5.2 LLM judge preferences

| Set | Direction | direct | pivot | tie | review | Coverage | R1–R2 consistency |
|---|---|---|---|---|---|---|---|
| FLORES | DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| FLORES | TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| Public-service | DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| Public-service | TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |

Per-judge details, valid verdict counts and commands: ⟨PENDING: `eval/reports/judge/agg_*/report.md`⟩. Bilingual review list: `review_queue.csv`.

### 5.3 Human evaluation and κ

| Direction | Compared | κ (human–council) | Coverage | Accuracy |
|---|---|---|---|---|
| DE→TR | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| TR→DE | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |

If the human form has not come back: **κ pending**.

## 6. Error analysis

Candidates are ranked with `eval/examples.py`; the examples in the presentation are picked and interpreted by hand. Each example shows the source, direct output, English intermediate, pivot output and reference, and explains at which step the meaning changed.

| # | ID | Set / direction | Type | Step where meaning changed |
|---|---|---|---|---|
| 1 | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| 2 | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| 3 | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |

Types to look for: lost numbers and dates, forms of address (Sie/du ↔ siz/sen; English "you" makes no distinction), grammatical gender (Ärztin/Arzt; absent in Turkish and English), institution names (Wohngeldbehörde, Familienkasse), compounds, generation limit.

## 7. Limitations

- FLORES sentences are English originals; the German and Turkish versions were translated from English. This may favour the English pivot on FLORES, which is why the German-original public-service set is reported separately.
- One model only (600M, distilled); a larger NLLB or another model may behave differently.
- The public-service set is small (264) and comes from three documents; the domain is narrow and confidence intervals are wide.
- A single human rater, on FLORES only, 40 items per direction.
- LLM judges can be wrong even in the reference-free rounds; κ is there to measure this.

## 8. Deliverables

| File | Contents |
|---|---|
| `eval/reports/runs_check.md` | Run verification |
| `runs/eval/all/scores.md`, `eval/reports/scores/` | Automatic scores, signatures, confidence intervals |
| `eval/reports/judge/` | Judge verdicts, reports, bilingual review list |
| `eval/reports/human/` | Completed human form summary, alignment check, κ |
| `eval/reports/error_candidates.md` | Error examples |
| `sunum/proje4_sunum.pptx` | Presentation (5 slides) |
| ⟨personal contribution report⟩ | Last |
