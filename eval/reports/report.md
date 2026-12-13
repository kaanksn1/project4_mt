# Project 4 — German ↔ Turkish: direct translation vs. English pivot

> Draft (Person 5, 13 Dec). Every number comes from a file in the repository; the source file is named under each table. Open: personal contribution report.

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
| Hardware | AMD Radeon RX 7800 XT (WSL2), torch 2.9.1 + ROCm 7.2.1, transformers 5.27.0 | Person 1, WSL2 / ROCm |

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

**Licences** (Person 2, `data/frozen/custom/LISANS_VE_KONTROL.md`): the two DRK Euskirchen brochures (189 pairs) are CC BY-SA 3.0 DE; the Münster health guide (75 pairs) states no open licence, and permission to redistribute it has not been confirmed.

**Alignment quality check.** 20 pairs, drawn in proportion to document size (8/6/6) with a fixed seed (`eval/alignment/alignment_check_sample.csv`), were given to the independent rater with the question "same meaning?".

| Yes | Partly | No |
|---|---|---|
| 15 | 5 | 0 |

The rater checked this one sample only; no second alignment form was sent. Person 2 separately noted one mismatch outside the sample: `custom-0033` pairs a German statement (*Ich bekomme Kindergeld für mein Kind.*) with a Turkish conditional (*… alıyorsam*). It stays in the set, which was frozen before any model output.

## 4. Evaluation design

The sampling plans were generated and committed before any model output existed (`eval/plan/*.json`, seed `20261211`). The plan commit precedes the output commit, which can be checked in the git history.

| Layer | Scope | Tool |
|---|---|---|
| Automatic scores | Full sets, 4 set × direction combinations | sacreBLEU 2.6: BLEU, chrF++; paired bootstrap (1,000 samples, seed `20261212`), 95% confidence interval |
| LLM judges | 200 items per set × direction | 3 rounds × 3 judges, council |
| Human (blind A/B) | FLORES only, 40 items per direction (first 30 required), drawn from the judge subset | Independent bilingual rater, dictionary only |

### 4.1 LLM judges

- **Judges:** Claude Sonnet 5.5 (`claude -p`), Gemini 4 Hydrogen (Medium) (`agy`), Codex CLI with `gpt-6.3-astra` (reasoning effort `low`).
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
  - Codex: run by Person 1 on a separate Windows machine with the same job files (same SHA-256). Model and effort are pinned on the command line and recorded in the run records. The run stopped several times on usage limits and was resumed.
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

Result: all eight runs pass (record counts 1012 / 264, same model revision and git commit `c4ca248`). The only outputs cut at the generation limit are `flores-devtest-0469` and `custom-0224`, both direct DE→TR (`eval/reports/runs_check.md`).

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

| Set | Direction | direct | pivot | tie | review | Coverage | R1–R2 consistency (Claude / Gemini / Codex) |
|---|---|---|---|---|---|---|---|
| FLORES | DE→TR | 71 | 83 | 9 | 37 | 81.5% | 0.86 / 0.88 / 0.92 |
| FLORES | TR→DE | 52 | 94 | 11 | 43 | 78.5% | 0.79 / 0.85 / 0.92 |
| Public-service | DE→TR | 62 | 82 | 25 | 31 | 84.5% | 0.91 / 0.86 / 0.94 |
| Public-service | TR→DE | 53 | 62 | 41 | 44 | 78.0% | 0.87 / 0.86 / 0.92 |

Council decisions on 200 items per row. In all four rows pivot is preferred more often than direct. For public-service TR→DE this differs from BLEU and chrF++ (§5.1), where direct is ahead; the gap there is also the smallest (62 vs 53).

All 2,400 judge calls of each judge returned a valid verdict. Per-judge details and commands: `eval/reports/judge/agg_flores/report.md`, `eval/reports/judge/agg_custom/report.md`, and the `*.runs.jsonl` files. Bilingual review list: `agg_*/review_queue.csv` (FLORES 102, public-service 101 items; of these 80 and 75 have no council majority, the other 22 and 26 were decided but at least one judge changed its verdict once it saw the reference).

**Agreement between the judges.** Pairwise Cohen's κ on each judge's final label (raw agreement and number of items in brackets), over items where both judges gave a label; identical translation pairs, which are not sent to judges, are left out.

| Set | Direction | Claude – Gemini | Claude – Codex | Gemini – Codex |
|---|---|---|---|---|
| FLORES | DE→TR | 0.89 (94%, n=136) | 0.96 (98%, n=149) | 0.93 (96%, n=142) |
| FLORES | TR→DE | 0.93 (97%, n=117) | 0.97 (98%, n=126) | 0.87 (93%, n=136) |
| Public-service | DE→TR | 0.86 (92%, n=127) | 0.93 (96%, n=145) | 0.93 (96%, n=136) |
| Public-service | TR→DE | 0.85 (91%, n=114) | 0.89 (93%, n=120) | 0.86 (91%, n=128) |

The judges agree closely with each other (κ 0.85–0.97), much more than with the human rater (§5.3). High agreement between judges therefore does not show that they are right: they may share the same preference, especially in TR→DE.

### 5.3 Human evaluation and κ

FLORES only. 40 items per direction were rated; "Not sure" (1 item DE→TR, 3 items TR→DE) is left out. κ and raw agreement are computed on the items where both the human and the judge gave a label (a judge `review` is an abstention).

| Direction | Judge | Human decided | Judge also decided | Raw agreement | Cohen's κ |
|---|---|---|---|---|---|
| DE→TR | **council** | 39 | 32 | **75.0%** | **0.57** |
| DE→TR | Claude | 39 | 30 | 80.0% | 0.65 |
| DE→TR | Gemini | 39 | 32 | 71.9% | 0.52 |
| DE→TR | Codex | 39 | 34 | 70.6% | 0.49 |
| TR→DE | **council** | 37 | 26 | **50.0%** | **0.19** |
| TR→DE | Claude | 37 | 24 | 50.0% | 0.22 |
| TR→DE | Gemini | 37 | 28 | 50.0% | 0.21 |
| TR→DE | Codex | 37 | 25 | 52.0% | 0.24 |

Agreement is moderate for DE→TR and low for TR→DE. In TR→DE the main disagreement is one-sided: of the items the human rated `direct`, the council rated 5 `direct` and 9 `pivot`, while no item the human rated `pivot` was rated `direct` by the council. The TR→DE judge preference for pivot (§5.2) should therefore not be read as confirmed by the human evaluation.

### 5.4 Bilingual review of items the council could not decide

The council left 155 items as `review`. 21 of them had already been rated in the first human form. From the other 134, 10 items per set × direction were drawn with a fixed seed (20261213) and given to the same rater in a second blind form (no reference, no route names, A/B balanced; mapping committed before sending, `eval/review_form.py`, `eval/reports/human/review/`). The remaining **94 items were not adjudicated**; neither were the items where the council decided but one judge changed its verdict with the reference.

| Set | Direction | direct | pivot | tie |
|---|---|---|---|---|
| FLORES | DE→TR | 4 | 2 | 4 |
| FLORES | TR→DE | 3 | 5 | 2 |
| Public-service | DE→TR | 3 | 4 | 3 |
| Public-service | TR→DE | 4 | 2 | 4 |
| **Total** | | **14** | **13** | **13** |

The rater decided all 40 items (no "Not sure"): 14 direct, 13 pivot, 13 tie, so on this sample neither route is preferred. These decisions are reported separately; they are not merged into the council counts in §5.2 or into κ in §5.3.

Examples (per form section, the first item on which all three judges abstained):

| Item | Source | Direct | Pivot | Rater |
|---|---|---|---|---|
| `flores-devtest-0435` (DE→TR) | Viele übliche Formate (die APS-Formatfamilie, zum Beispiel) haben genau dasselbe oder ein sehr ähnliches Seitenverhältnis. | Birçok yaygın biçim (örneğin APS biçim ailesi) tam olarak aynı veya çok benzer bir sayfa oranına sahiptir. | Birçok yaygın format (örneğin APS biçim ailesi) tam olarak aynı veya çok benzer yan oranlara sahiptir. | tie |
| `flores-devtest-0880` (TR→DE) | İnternette yapılan 'Düşman çevre rotası' araması muhtemelen yerel bir şirketin adresini sağlayacaktır. | Eine Online-Suche nach "Feinds Umlaufbahn" wird wahrscheinlich die Adresse eines lokalen Unternehmens liefern. | Eine Online-Suche nach den "Feindstrecken" wird wahrscheinlich die Adresse eines lokalen Unternehmens geben. | pivot |
| `custom-0161` (DE→TR) | Das kann mit einer Freiheitsstrafe bis zu fünf Jahren oder mit Geldstrafe bestraft werden. | Bu, beş yıl kadar hapis cezasına veya para cezasına çarptırılabilir. | Bu, beş yıla kadar hapis cezası veya para cezası ile cezalandırılır. | pivot |
| `custom-0010` (TR→DE) | Almanya vatandaşı değilsem çocuk parası için başvurabilir miyim? | Wenn ich kein deutscher Staatsbürger bin, kann ich mich für Kindergeld bewerben? | Wenn ich kein deutscher Staatsbürger bin, kann ich mich um Kindergeld bewerben? | tie |

## 6. Error analysis

Candidates are ranked with `eval/examples.py`; the examples in the presentation are picked and interpreted by hand. Each example shows the source, direct output, English intermediate, pivot output and reference, and explains at which step the meaning changed.

| # | ID | Set / direction | Type | Step where meaning changed |
|---|---|---|---|---|
| 1 | `flores-devtest-0083` | FLORES DE→TR | wrong word sense: German *Dämme* (dams) becomes "damages" | step 1 (DE→EN) |
| 2 | `custom-0137` | public-service DE→TR | legal meaning shifts: *Für wen gilt der Mindestlohn nicht?* becomes "Who doesn't get the minimum wage?" | step 1 (DE→EN) |
| 3 | `flores-devtest-0611` | FLORES TR→DE | second sentence dropped | step 1 (TR→EN) |

Explanations are in `sunum/selections.json`; full texts in `eval/reports/error_candidates.csv`.

### 6.1 Content dropped in the second pivot step (FLORES DE→TR)

Among outputs without a repetition loop, the pivot translation is shorter than 60% of the direct translation in **29** of 1,012 FLORES DE→TR items; the reverse happens in **5**. In **25** of the 29 the English intermediate is at least 70% as long as the German source, which points to the EN→TR step. Measured against the reference instead, 49 pivot and 28 direct outputs are shorter than 60% of it. The pattern does not appear in the other three set × direction combinations (4, 1 and 1 items). Length is only a proxy: we have not read all 25 items. The observation was first made by Person 4 (`reports/kisi4/pivot_hata_adaylari.md`) and recounted independently.

Other error types to look for: lost numbers and dates, forms of address (Sie/du ↔ siz/sen), grammatical gender, institution names, compounds.

## 7. Conclusions

1. **Automatic scores:** pivot is ahead in three of the four set × direction cases, by 0.9–1.7 BLEU (the public-service DE→TR difference is not significant on BLEU). Direct is ahead on public-service TR→DE by 2.5 BLEU.
2. **Judged quality:** the LLM council prefers pivot in all four cases. Agreement with the human rater is moderate for DE→TR (κ = 0.57) and low for TR→DE (κ = 0.19), and on the 40 reviewed items the rater preferred neither route (14 direct, 13 pivot, 13 tie). We do not treat the judges' preference as confirmed.
3. **Failure mode:** the pivot can distort meaning at the first step and drop content at the second. In FLORES DE→TR, 29 pivot outputs are far shorter than the direct ones; the reverse happens 5 times.
4. **In short:** neither route is better in every setting. The choice depends on the direction and the text, and the pivot's small average gain comes with these risks.

## 8. Limitations

- FLORES sentences are English originals; the German and Turkish versions were translated from English. This may favour the English pivot on FLORES, which is why the German-original public-service set is reported separately.
- One model only (600M, distilled); a larger NLLB or another model may behave differently.
- The public-service set is small (264) and comes from three documents; the domain is narrow and confidence intervals are wide.
- A single human rater. Calibration covers FLORES only, 40 items per direction.
- Only a sample of the council `review` items was adjudicated by the rater (§5.4).
- LLM judges can be wrong even in the reference-free rounds. Human calibration is low for TR→DE (κ = 0.19), and it covers FLORES only, so it says nothing directly about the public-service judgments.
- The Claude judge's effective reasoning-effort level is not recorded (see §4.1); for the other two judges model and effort are recorded.
- Items without a council majority are `review` (coverage below 100%); the judge numbers describe the items the council could decide, not all items.
- The repetition loops (all in DE→TR) are included in the scores; we did not tune decoding (`no_repeat_ngram_size`, `repetition_penalty`) after seeing the test outputs.
- Error examples were selected and interpreted by the authors.

## 9. Deliverables

| File | Contents |
|---|---|
| `eval/reports/runs_check.md` | Run verification |
| `runs/eval/all/scores.md`, `eval/reports/scores/` | Automatic scores, signatures, confidence intervals |
| `eval/reports/judge/` | Judge verdicts, reports, bilingual review list |
| `eval/reports/human/` | Human form decisions, alignment check, κ, bilingual review |
| `eval/reports/error_candidates.md` | Error examples |
| `sunum/proje4_sunum.pptx` | Presentation (5 slides) |
| ⟨personal contribution report⟩ | Last |
