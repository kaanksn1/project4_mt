# Kemal Arif Karabacıoğlu — 220911802 — kemalarif

Person 3: the shared NLLB call and the direct route (source → target in one call). The team task note of 10 December defines this role. This report lists only my own work: PR #6 (branch `kisi3-direct`, merged 10 December) and the analysis on branch `kisi3-analiz`.

It does not claim:
- Samed's data (PRs #1, #4, #5)
- Adnan's pivot route and its analysis (PRs #2, #12)
- Serhan's evaluation and presentation, the final clean-up of the public-service set, and his fixes to both routes (PRs #3, #7, #8, #9, #10)
- Serdar's integration, official runs and scoring

I did not run the official translation runs. Serdar ran them centrally on 10–11 December.

## Shared NLLB call (`mt/nllb.py`)

- I wrote the shared call that both routes use. Its interface is the one the pivot route already expected: `load_config`, `load_model`, `load_info`, `translate(..., truncated=None)`, `check_lang_code_format`, `check_lang_code`, `LanguageCodeError`.
- **Language tags, as the instructor's baseline requires:**
  - The source NLLB code is set on the tokenizer.
  - The target code is forced as the first generated token with `forced_bos_token_id`.
  - Each batch checks that every input starts with the source tag. If it does not, the run stops.
  - Short codes such as `tr` are rejected, not mapped.
- **Model pinning:**
  - Weights and tokenizer load from the Hugging Face snapshot of the pinned revision (`f8d333a0`).
  - The sha256 of the weights file and the tokenizer files go into the run record.
  - This replaced the temporary version, which read the loaded file from a transformers log message.
- **Config check:** the revision must be a full commit hash. All config errors are reported together.
- Outputs that hit `max_new_tokens` are reported by input position, so the routes can list them by `example_id`.

## Direct route (`mt/direct.py`, `mt/records.py`)

- All sources are translated in one `translate` call, and only `source_text` reaches the model.
- The output is `example_id` + `prediction_text` in input order.
- The run stops before loading the model when:
  - an ID is missing, blank, not text or duplicated
  - a source is empty
  - a line is broken or empty
  - a language code has the wrong format
  - source and target are the same
- No row is skipped. Empty outputs are reported and kept.
- JSONL reading follows the same rules as the pivot route (LF/CRLF only, U+2028 safe).
- The run record contains:
  - model and weights hashes
  - decoding settings, languages, seed, device and times
  - the command, and the input and output hashes
  - the number of translate calls
  - truncated IDs, git commit and code blobs, and package versions
- Serhan later added `result_type`, a hardware record, input/output path guards and a ROCm install note in PR #9. That work is his.

## Shared settings (`configs/nllb.yaml`, `requirements.txt`)

- Model `facebook/nllb-200-distilled-600M`, 4 beams, no sampling. These are the instructor's defaults.
- `max_new_tokens` 256 instead of the 96 that Person 5 suggested. I measured only the source side of the frozen inputs with the NLLB tokenizer:
  - the longest sources are 103–111 tokens
  - FLORES DE→TR has median 40 and p95 64
  - at 96, the longest translations would have been cut
  - this was decided before any official output existed

## Tests and examples

- `mt/tests/test_direct.py`: 31 tests with a fake model and tokenizer. They check:
  - one call, source text only
  - tags passed to the tokenizer and to `generate`
  - IDs kept when rows are shuffled
  - both directions
  - truncation indices across batches
  - stops on bad input or bad language codes before the model loads
  - CLI output and run record
- One real-model smoke test (`RUN_SLOW=1`, macOS CPU) checks:
  - the weights sha256 equals the Hub LFS hash
  - every input starts with the source tag and every output starts with the target tag
- I also ran the pivot tests against my `nllb.py`. 36 of 37 passed. The remaining test checked the temporary log parser, which Adnan then removed.
- `examples/direct/`: 5 invented sentences in each direction (not test data), with run records and notes. The Turkish inputs are the same as the pivot example's.

## Analysis of the generation-limit cases (`analysis/kisi3/`)

Open item 3 in Person 1's checklist asked for the two outputs that hit the limit. I read the official outputs; nothing was rerun or changed.

- **Both limit cases are repetition loops**, not long translations that were cut:
  - `flores-devtest-0469`: *yukarı* repeated 74 times
  - `custom-0224`: *İSAK* repeated 74 times
- **The `truncated` list misses loops that end before the limit.** A repetition check over all outputs finds 4 loops:
  - 3 in direct, 1 in pivot, all in DE→TR (Turkish output)
  - only 2 of them are in `truncated`
  - in the pivot's `0469`, the English step is correct and the loop starts in EN→TR
- **Without the loop items (removed from both routes), the direct–pivot difference stays the same** (BLEU unchanged; chrF++ +1.6 → +1.4 on the public-service set).
- Official settings and scores were not changed. No decoding fix was tuned on test.
