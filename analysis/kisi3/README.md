# Person 3: generation-limit cases and repetition loops

This note covers open item 3 in Person 1's checklist: the two outputs that hit the generation limit (`max_new_tokens`). It uses the official runs on branch `kisi1-runs` (commit `5b8eadc`, produced from `main` at `c4ca248`; RX 7800 XT, ROCm, 4 beams, `max_new_tokens` 256).

Nothing was rerun. No setting, output or score was changed. Both scripts only read the saved run outputs, the frozen references and the run records.

```bash
# from a checkout that contains runs/ (branch kisi1-runs)
python analysis/kisi3/repetition_check.py --runs runs --min-repeats 4
python analysis/kisi3/loop_sensitivity.py --root .     # needs sacrebleu (eval/requirements.txt)
```

## 1. What the two limit cases are

The run records list two direct DE→TR outputs under `truncated`. Neither output is a long translation cut short. In both, the model fell into a repetition loop and kept repeating until the limit stopped it.

| Item | Source (DE) | Direct output (DE→TR) | Pivot output (DE→EN→TR) |
|---|---|---|---|
| `flores-devtest-0469` | *Aufwärts bedeutet, dass Sie an der Spitze anfangen und den Bogen schieben sollten. Abwärts bedeutet, …* (violin bowing) | "Yukarı yukarı yukarı …": *yukarı* 74 times in a row, then *aşağı*, *doğru* … until the limit (155 words) | The English step is correct (*"Upwards means you should start at the top and push the bow. …"*). The EN→TR step loops on *yukarı* 62 times, then ends normally (120 words). |
| `custom-0224` | *Vielleicht bekommen Sie vom Arzt/von der Ärztin » ein Rezept für Medikamente … » eine Einweisung ins Krankenhaus DAS REZEPT Wenn Sie Medikamente brauchen, …* | The first part is roughly translated, then "İSAK İSAK İSAK …" 74 times until the limit (89 words). | No loop. The second half is missing: *"Doktorunuzdan ilaçlar veya tıbbi malzemeler için reçete alabilirsiniz."* The English step still contains it, so the content is lost in the EN→TR step. |

The `custom-0224` source is a bulleted list and a heading from the PDF (`»`, `DAS REZEPT`) joined into one segment. The reference has the same structure, so the pair itself is consistent. The model fails on this unusual input.

## 2. `truncated` does not catch every loop

The `truncated` list only records outputs that reach `max_new_tokens` without an end-of-sentence token. A loop that ends before the limit is not listed there. `repetition_check.py` therefore searches every output (and the pivot's English step) for an n-gram of 1–4 words repeated at least 4 times in a row.

| Route | Set and direction | Item | Repeated n-gram | Times | Words | In `truncated` |
|---|---|---|---|---:|---:|---|
| direct | FLORES DE→TR | `flores-devtest-0469` | *yukarı* | 74 | 155 | yes |
| direct | Public-service DE→TR | `custom-0224` | *İSAK* | 74 | 89 | yes |
| direct | Public-service DE→TR | `custom-0227` | *eçim kartı* | 27 | 62 | **no** |
| pivot | FLORES DE→TR | `flores-devtest-0469` | *yukarı* | 62 | 120 | **no** |

- There are **4 loops in all**: 3 in direct and 1 in pivot. **All are in DE→TR**, meaning they appear when the model writes Turkish. There are none in TR→DE and none in the pivot's English step.
- **Only 2 of the 4 appear in `truncated`.** `custom-0227` is a short sentence: *Hierzu berät Sie die Krankenkasse und stellt ggf. einen „Befreiungsausweis“ aus.* (13 words). Its direct output repeats a made-up word, *eçim kartı*, 27 times and then stops by itself. The pivot handles it without a loop, but *Befreiungsausweis* ("exemption card") already becomes *discharge card* in the English step, which makes it *boşaltma kartı* in Turkish. That is a pivot-specific lexical error that starts in step 1.
- **Threshold check:** with a threshold of 3 the same 4 items are found. With 2, the list fills with normal Turkish reduplication (*yavaş yavaş*, *sık sık*) and German repeats (*die die*). Real loops (27–74 repeats) are therefore clearly separate from normal text.

## 3. Effect on the automatic scores (sensitivity only)

`loop_sensitivity.py` scores with the same metrics as `eval/score.py` (sacreBLEU 2.6.0, BLEU and chrF++), first on all items and then without the loop items. The loop items are removed **from both routes**.

The "all items" columns match `runs/eval/all/scores.md` exactly. These are not official numbers: the excluded items were chosen by looking at the outputs.

| Set | Direction | Excluded | Metric | Direct | Pivot | Difference (all) | Difference (excluded) |
|---|---|---|---|---:|---:|---:|---:|
| FLORES | DE→TR | `0469` | BLEU | 16.6 → 16.7 | 17.5 → 17.6 | +0.9 | +0.9 |
| FLORES | DE→TR | `0469` | chrF++ | 46.3 → 46.4 | 47.0 → 47.1 | +0.7 | +0.7 |
| Public-service | DE→TR | `0224`, `0227` | BLEU | 15.1 → 15.3 | 16.1 → 16.3 | +1.0 | +1.0 |
| Public-service | DE→TR | `0224`, `0227` | chrF++ | 41.6 → 42.1 | 43.1 → 43.4 | +1.6 | +1.4 |

The TR→DE sets have no loops, so they do not change. The loops lower each route by at most 0.5 points. **The direct–pivot difference stays the same or almost the same, so the conclusion does not depend on these items.**

## 4. What we did and did not do

- **Did:** We reported the outputs as they are. The official test, settings and scores were not changed, and the loop items remain in scoring. We added a repetition check that finds what the `truncated` list misses, and we showed that the score difference does not depend on these items.
- **Did not:** We did not add `no_repeat_ngram_size` or `repetition_penalty`. Both would change the instructor's baseline decoding (4 beams, same for both routes), and choosing them after seeing the test outputs would be tuning on test. It is a possible next step, to be tried on validation (FLORES `dev`).
- **For the report and the presentation:** These cases are examples of fluency collapse, a different error type from the wrong-meaning errors. The loops appear only in Turkish output. For the items in this note, the pivot's English step is correct for `flores-devtest-0469` and `custom-0224`, so their pivot errors (a loop and an omission) start in the EN→TR step. For `custom-0227`, the lexical error starts in step 1. This holds for these items only. Across all pivot error candidates, Person 4's list (PR #12) finds errors that start in both steps.
- **Not verified:** The examples were checked by the author only, not by a bilingual reviewer. We did not test why the model loops, for example whether it is the decoding setting or the input structure.
