# Adnan Demir — 220911784 — adnan-demir

Person 4: the English pivot route (source → `eng_Latn` → target, two calls to the same model). The team task note of 10 December defines this role. This report lists only my own work:
- [PR #2](https://github.com/kaanksn1/project4_mt/pull/2) (branch `kisi4-pivot`, merged into `main` by Serdar Kaan (Person 1, `kaanksn1`) on 10 December)
- the analysis on branch `kisi4-analiz`

Claims about the pivot route and PR #2 link to a commit, a PR or a PR comment. Claims about the analysis refer to the files in `reports/kisi4/` on this branch.

It does not claim:
- Samed's data (PRs #1, #4, #5)
- Kemal Arif's shared NLLB call, direct route, shared config and limit-case analysis (PR #6, PR #11). He wrote the shared `mt/nllb.py`, `configs/nllb.yaml` and `requirements.txt` (PR #6); Serhan later changed `mt/nllb.py` and `requirements.txt` in PR #9.
- Serhan's evaluation work and his fixes, including the changes to my route in [PR #10](https://github.com/kaanksn1/project4_mt/pull/10) (see below) and PRs #3, #7, #8, #9
- The integration, official runs and scoring by Serdar Kaan (Person 1, `kaanksn1`) (branch `kisi1-runs`, commit [`5b8eadc`](https://github.com/kaanksn1/project4_mt/commit/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97))

I did not run the official translation runs.

## Pivot route (`mt/pivot.py`)

Commit [`c8890d2`](https://github.com/kaanksn1/project4_mt/commit/c8890d2cbbf2338275652f209d6e011ac363c5b4).

- **Two calls in a fixed order.** The route makes two calls to the shared `nllb.translate`:
  - first [source → `eng_Latn`](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/pivot.py#L152)
  - then [`eng_Latn` → target](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/pivot.py#L157)

  The second call gets the first call's output, with only `strip` in between. Both calls use the same model and tokenizer objects and the same config as the direct route.
- **Output.** Each row has `example_id`, `pivot_en_text` and `prediction_text`, in input order.
  - The field name `pivot_en_text` was approved by Person 5 in the [PR #2 review](https://github.com/kaanksn1/project4_mt/pull/2#issuecomment-7591143012).
- **When the run stops.** It stops before the model loads, with a message and exit code 2, when:
  - an ID is missing, blank, not text or duplicated
  - a source is empty
  - a language code is not in NLLB format
  - source or target is `eng_Latn`, or source equals target
  - a JSONL line is broken or empty
  - the config is invalid

  No row is skipped. Empty and truncated outputs are reported and kept. The full list is in the [PR #2 description](https://github.com/kaanksn1/project4_mt/pull/2).
- **Run record (`<output>.run.json`).** It contains:
  - model, revision, `weights_loaded`, `tokenizer_files`
  - `decoding` from the same `nllb.decoding_settings` the direct route uses
  - languages, seed, device, times and command
  - input and output sha256, `empty_outputs`, and per-step `truncated`
  - `git_commit`, `git_dirty`, `code_blobs` and package versions

## Language check (`mt/diagnose.py`)

- **What it does:** It guesses the language of the intermediate text and of the final text. From that it reports whether a language error starts in step 1 or step 2.
- **Method:** script detection plus a stop-word share for 8 languages (in [`c8890d2`](https://github.com/kaanksn1/project4_mt/commit/c8890d2cbbf2338275652f209d6e011ac363c5b4)).
- **Limit:** It does not catch meaning, suffix or tense errors (stated in the [PR #2 description](https://github.com/kaanksn1/project4_mt/pull/2)). Its result on the official runs is reported below.

## Tests and examples

- **`mt/tests/test_pivot.py`:** 38 tests at [`c8890d2`](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/tests/test_pivot.py), using a fake model and tokenizer. Among them:
  - [two calls in order with the same model](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/tests/test_pivot.py#L46)
  - [output format equals the real `mt.direct.run_direct` output plus `pivot_en_text`](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/tests/test_pivot.py#L88)
  - [run record takes weights, tokenizer files and decoding from the shared module](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/tests/test_pivot.py#L154)
  - [bad config stops with a message](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/tests/test_pivot.py#L173)
  - [U+2028 inside a text stays one record](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/tests/test_pivot.py#L199)
  - [truncation recorded per step](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/tests/test_pivot.py#L308)
- **Real-model smoke test (`RUN_SLOW=1`).** It checks that:
  - in both `generate` calls, the first input token is the source language
  - the first generated token is the target language
  - the second call's input is the English intermediate
- **Test run.** At [`2c114ad`](https://github.com/kaanksn1/project4_mt/commit/2c114adc577acc59fdbbaa0663c1c592491480d7), on a clean clone, with pivot and direct together: 70 tests, OK with 2 skipped, and OK in `RUN_SLOW=1` mode. Output is in the [PR #2 description](https://github.com/kaanksn1/project4_mt/pull/2).
- **`examples/pivot/`:** both directions with invented sentences (not test data). They were run from a clean commit (`git_dirty: false`) and added in a separate commit, [`2c114ad`](https://github.com/kaanksn1/project4_mt/commit/2c114adc577acc59fdbbaa0663c1c592491480d7).
  - `NOTES.md` puts each pivot output next to Kemal Arif's direct output.
  - It separates pivot-only shifts (*Bürgeramt* → *mayor's office* in step 1) from word choices both routes share.

## Problems and how they were solved

- **Temporary NLLB call → Kemal Arif's shared call.**
  - My first version had its own temporary `mt/nllb.py`, `configs/nllb.yaml` and `requirements.txt`, marked as temporary. This version is the one Person 5's [review patch](https://github.com/kaanksn1/project4_mt/pull/2#issuecomment-7591143012) is written against.
  - When PR #6 arrived, I rebuilt PR #2 on top of it and removed my temporary files ([`c8890d2`](https://github.com/kaanksn1/project4_mt/commit/c8890d2cbbf2338275652f209d6e011ac363c5b4), commit message).
  - **Removed test:** `test_parse_weights_log` read the loaded weights file from a transformers log message. The shared call loads from the pinned snapshot instead, so the test had nothing left to check. It was replaced by a run-record test, and the smoke test checks `snapshot == revision`.
  - **Other changes in the same commit:** `decoding` now comes from `nllb.decoding_settings`, tokenizer file hashes were added, and a config error now ends with a stop message instead of a traceback.
- **Revision pinning.**
  - My temporary config pinned the model to revision `f8d333a0…` with `use_safetensors: false`. Both lines are visible as context in Person 5's [review patch](https://github.com/kaanksn1/project4_mt/pull/2#issuecomment-7591143012).
  - The shared `mt/nllb.py` now does the pinning (Kemal Arif's work).
- **`max_length` → `max_new_tokens`, and truncation detection.**
  - Person 5 proposed these in the [PR #2 review](https://github.com/kaanksn1/project4_mt/pull/2#issuecomment-7591143012), with a patch. The design is his: the `truncated` list and the `eos_id not in row[1:]` check for NLLB.
  - I applied the patch and checked truncation on the real model: `max_new_tokens=5` gives `truncated=[0, 1, 2]`, and 256 gives `[]`.
  - Where I wrote something differently from the patch, I said so in [my reply](https://github.com/kaanksn1/project4_mt/pull/2#issuecomment-7596175780). For example, the source of the "96" value is labelled as his suggestion.
- **U+2028 / U+2029 in JSONL.**
  - **Reading:** lines are split only on LF and CRLF, never with `str.splitlines()`, because `splitlines()` would cut a record at U+2028 ([`mt/pivot.py` L40–L57](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/pivot.py#L40-L57)).
  - **Writing:** output uses `ensure_ascii=False` but escapes these two characters ([L84–L86](https://github.com/kaanksn1/project4_mt/blob/c8890d2cbbf2338275652f209d6e011ac363c5b4/mt/pivot.py#L84-L86)).
  - Both are covered by tests (see above).
- **Language pair not fixed in the record.** The official direction had not been recorded. So I ran the example in both directions and labelled it, in Turkish, as German–Turkish based on PRs #4, #5 and #6, with no official direction record ([`2c114ad`](https://github.com/kaanksn1/project4_mt/commit/2c114adc577acc59fdbbaa0663c1c592491480d7)).

## Changes by others to my files

- **Serhan (Person 5), [PR #10](https://github.com/kaanksn1/project4_mt/pull/10):** He changed `mt/pivot.py` and `mt/tests/test_pivot.py` in commit [`29ae991`](https://github.com/kaanksn1/project4_mt/commit/29ae991f0c40e80ba18689104c98574643382eff), so that my route matches his fixes to the direct route (PR #9). He added:
  - `result_type` and a `hardware` record
  - input and output path guards (`check_paths`)
  - shared package versions
  - 3 tests

  He reported 77 tests with 75 passing and 2 skipped ([comment](https://github.com/kaanksn1/project4_mt/pull/10#issuecomment-7601772380)). The translation flow did not change. This work is his.
- **Serdar Kaan (Person 1, `kaanksn1`):** He merged PR #10 into `kisi4-pivot` ([`9bc0d80`](https://github.com/kaanksn1/project4_mt/commit/9bc0d80bd7aa27eb9a5d6fcc7aaabd12f5d17c84)) and then PR #2 into `main` ([`fe7d3b2`](https://github.com/kaanksn1/project4_mt/commit/fe7d3b2ce2bd5ffb34ad29fe70c8c2872ad9f772)) on 10 December.

## Analysis of the official runs (`reports/kisi4/`, branch `kisi4-analiz`)

I only read the official outputs on `kisi1-runs` (commit `5b8eadc`). Nothing was rerun, no output was changed and no score was recomputed.

- **Checks against the team note.** For all four set × direction pairs:
  - the pivot IDs equal the direct IDs and the input IDs, in the same order
  - every row has a non-empty `pivot_en_text`
  - the record fields (model, revision, weights sha256, decoding, seed, device, git commit, versions) are identical to direct's
- **`pivot_hata_adaylari.md`:** 14 error candidates where pivot and direct differ in meaning. Each one shows the English intermediate and the step where the error starts; all are marked "not verified by a bilingual reviewer". It also reports a pattern: in FLORES DE→TR, the pivot output is much shorter than direct in 29 items, and the opposite happens in only 5. In 25 of the 29 the English intermediate is at least 70% of the source length in characters. This is a length proxy, not a proof that the intermediate is complete, but it points to the content being lost in the EN→TR step. The selection script (`select_candidates.py`) and its full output are committed.
- **`token_siniri.md`:** The pivot side of the two limit cases, which are both direct DE→TR. It builds on Kemal Arif's PR #11.
  - In `flores-devtest-0469`, the pivot loops in step 2 but stops on its own before the 256-token limit (about 214 tokens when the saved text is re-tokenized). It is therefore not in `truncated`.
  - In `custom-0224`, the pivot drops content in step 2.

## Remaining limits

- **No call count in the record:** The pivot run record has no field like direct's `translate_calls`. The two calls are shown by the code and the tests, not by the record. The code was not changed because the official runs are finished.
- **`mt/diagnose.py` did not work on the official outputs:**
  - All 21 rows it marked "no" were false alarms as language guesses when read by hand. One of them, `flores-devtest-0299`, keeps an untranslated English name in the German output; it is candidate 13 in `pivot_hata_adaylari.md`.
  - It marked many rows "unclear": 572 of 1012 in FLORES DE→TR.
  - It found no output in the wrong language.
  - The step of each error was therefore found by hand from the English intermediate.
- **No bilingual review:** None of the error candidates has been checked by a bilingual reviewer.
- **Truncation is not a loop check:** `truncated` only catches outputs that reach the limit. Loops that stop earlier are missed, as Kemal Arif also shows in PR #11.
