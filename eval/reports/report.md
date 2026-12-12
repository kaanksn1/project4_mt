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
- **Council:** majority of the judges' final decisions (more than half agree on one label). `review` does not count as a vote. With two judges both must agree; with three, two of three are enough. If no label has a majority, the item is `review`. Any item where a judge changed its verdict once the reference was shown (R3 conflict) also goes to the bilingual review list, even if the council decides.
- Two identical translations count as `tie` automatically and are not sent to the judges.
- Unreadable or unrun rounds are reported with their own reason, never silently dropped.
- **How the judges were run (disclosed as-is):**
  - Claude: model `claude-sonnet-5-5`. The reasoning-effort level was not fixed on the command line; it came from the local Claude Code settings (a model-specific value of `low`, a general value of `medium`), so we cannot state the effective level with certainty.
  - Gemini: model `Gemini 4 Hydrogen (Medium)`, effort fixed in the model name. The run hit the account quota several times. The remaining jobs of the public-service set were finished under a second account, with the same model and the same command. The job file is identical (same SHA-256), and finished jobs were not re-run.
  - Failed calls (quota or session limits) were stored as unreadable and re-run later. Only valid verdicts enter the aggregation.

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
| FLORES | DE→TR | 16.6 | 17.5 | +0.9 [0.3, 1.6] | 46.3 | 47.0 | +0.7 [0.2, 1.2] |
| FLORES | TR→DE | 21.0 | 22.7 | +1.7 [0.9, 2.4] | 48.0 | 50.0 | +2.0 [1.4, 2.5] |
| Public-service | DE→TR | 15.1 | 16.1 | +1.0 [−0.4, 2.6] (∋ 0) | 41.6 | 43.1 | +1.6 [0.3, 2.8] |
| Public-service | TR→DE | 23.5 | 21.0 | −2.5 [−4.2, −0.9] | 49.5 | 48.2 | −1.3 [−2.4, −0.2] |

Δ = pivot − direct, paired bootstrap (1,000 resamples, seed 20261212). sacreBLEU 2.6.0 signatures: BLEU `nrefs:1|case:mixed|eff:no|tok:13a|smooth:exp`, chrF++ `nrefs:1|case:mixed|eff:yes|nc:6|nw:2|space:no`. Source: `runs/eval/all/scores.md` (Person 1). Our independent recomputation (`eval/score.py`) gives identical numbers.

Notes for interpretation:
- **Public-service DE→TR, BLEU:** the 95% CI of the difference (+1.0) is [−0.4, +2.6] and contains zero, so this BLEU difference is not statistically significant (confirmed; p = 0.077). The chrF++ difference for the same set is significant ([0.3, 2.8]).
- **Public-service TR→DE** is the only case where direct is ahead on both metrics (−2.5 BLEU, −1.3 chrF++, both CIs exclude zero). In the other three cases pivot is ahead.
- **Outputs that hit the generation limit** (`max_new_tokens` = 256): `flores-devtest-0469` and `custom-0224`, both direct DE→TR (verified in the run records). Neither is a long translation cut short. In both, the model fell into a repetition loop (*yukarı* ×74, *İSAK* ×74). The limit list does not catch every loop: a third direct loop (`custom-0227`, *eçim kartı* ×27) and one pivot loop (`flores-devtest-0469`, step 2) ended before the limit. All four loops are in DE→TR. Removing them changes each route by at most 0.5 points and leaves the direct–pivot difference unchanged or almost unchanged (analysis by Person 3, `analysis/kisi3/README.md`; Person 4, `reports/kisi4/token_siniri.md`). The official scores include these items; nothing was re-run.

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
- The Claude judge's effective reasoning-effort level is not recorded (see §4.1); the other two judges are pinned by model name.
- Items without a council majority are `review` (coverage below 100%); the judge numbers describe the items the council could decide, not all items.
- The repetition loops (all in DE→TR) are included in the scores; we did not tune decoding (`no_repeat_ngram_size`, `repetition_penalty`) after seeing the test outputs.
- Error examples were read by the authors; a bilingual reviewer has checked only the items on the review list.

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
