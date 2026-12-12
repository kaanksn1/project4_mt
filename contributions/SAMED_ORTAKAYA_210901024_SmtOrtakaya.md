# Samed Ortakaya – 210901024 – SmtOrtakaya

Person 2: data preparation (data format, quality and leakage checks, FLORES+ test files, custom DE↔TR set). The team task notes of 9 and 10 December define this role. This report lists only my own work:

- [PR #1](https://github.com/kaanksn1/project4_mt/pull/1) (branch `kisi2-veri-hazirlik`): shared data format, check script, sample records, checklist
- [PR #4](https://github.com/kaanksn1/project4_mt/pull/4) (branch `kisi2-flores`): FLORES+ DE↔TR frozen test files
- [PR #5](https://github.com/kaanksn1/project4_mt/pull/5) (branch `kisi2-custom`): custom DE↔TR public-information set, freezing, license and usage note

Claims below link to a commit or a PR.

It does not claim:
- Serdar Kaan's (Person 1, `kaanksn1`) later changes to `data_prep/check_data.py` (`--final-eval`, F01–F03), the alignment script `data_prep/custom/align_docs.py` and its tests, and the 264-pair alignment check form
- the final cleaning of the custom set by Person 5 (`data_prep/custom/clean_frozen.py`, `data/frozen/custom/cleaning_report.md`, 267 → 264 pairs, merged into `kisi2-custom` through [PR #7](https://github.com/kaanksn1/project4_mt/pull/7))
- the translation routes, official runs, scoring, LLM judging and the presentation

I did not run the official translation runs or the scoring.

## Data format and checks (PR #1)

Commit [`ba68c73`](https://github.com/kaanksn1/project4_mt/commit/ba68c73)

- **Format.** One JSONL record per pair: `example_id`, `source_text`, `target_text`, `split`, optional `group_id` / `document_id`. IDs are assigned before filtering and never renumbered.
- **`data_prep/check_data.py`.** Stop checks S01–S04 (invalid JSON, missing fields, invalid split, duplicate ID) and warning checks C01–C09 (empty side, control characters, untranslated pair, length ratio, number mismatch, duplicates, same source with different target, cross-split overlap, group leakage). Cross-split overlap is counted both exactly and after normalization.
- **Turkish-aware normalization.** `I→ı`, `İ→i` before lowercasing; plain `str.lower()` misses leaks such as `İZMİR` vs `İzmir`.
- **Samples and tests.** 15 synthetic records and a broken file that triggers every stop check; 16 unit tests.
- **Slides.** Week 11 slides 13–20 mapped to checks; rule for a grouped split if a new split is needed (copies stay in the same split).

## FLORES+ test files (PR #4)

Commit [`359440e`](https://github.com/kaanksn1/project4_mt/commit/359440e)

- **`data_prep/flores/prepare_flores.py`.** Downloads `openlanguagedata/flores_plus` at a fixed revision (`286d1e920e5ad8cf3a5bbbb5baac111d13d082de`), hashes the raw files, checks 997 dev / 1,012 devtest rows and matching IDs across `deu_Latn`, `tur_Latn`, `eng_Latn`, and writes one file per direction. The same sentence has the same ID in both directions (`flores-devtest-0001` …).
- **`data/frozen/flores/`.** Prediction input (`example_id`, `source_text`) and a separate reference file (`example_id`, `target_text`) per direction, committed before any model output was seen. SHA-256 values, license (CC BY-SA 4.0) and the note that both DE and TR were translated from English (may favour the pivot route) are in its README.
- **`data/frozen/.gitattributes`.** Turns off line-ending conversion so the recorded SHA-256 values stay valid on Windows.
- **Checks.** `check_data.py --final-eval`: 2,009 records per direction, 0 stop, 64 warnings (all C05, number formatting). Cross-split overlap 0.
- **Spot check.** 10 random devtest sentences, DE and TR compared with the English original: 10/10 same meaning, 3 minor TR wording issues (`data_prep/reports/flores_spotcheck.md`).

## Custom DE↔TR set (PR #5)

Commits [`a87c181`](https://github.com/kaanksn1/project4_mt/commit/a87c181), [`76d2046`](https://github.com/kaanksn1/project4_mt/commit/76d2046), [`696dcd9`](https://github.com/kaanksn1/project4_mt/commit/696dcd9)

- **Sources.** Collected German-original public-information documents with official Turkish versions and recorded URL, publisher, edition and file paths in `data_prep/custom/manifest.csv`.
- **`data_prep/custom/split_bilingual.py`.** Splits a single bilingual PDF (DRK, Münster) into German and Turkish text files line by line, so `align_docs.py` can read them. Same-edition requirement is met because both languages come from the same print.
- **Alignment and selection.** Ran `align_docs.py` (5 documents, 551 pairs). After the team required the same edition, removed the two Familienkasse brochures (German 2026 edition vs older Turkish edition; amounts differ) and re-ran: 267 pairs (DRK Fair 1: 111, DRK Fair 2: 80, Münster: 76). No subsampling.
- **`data_prep/custom/freeze_custom.py`.** Writes input/reference files per direction, full records, `summary.md` and the manifest to `data/frozen/custom/` with SHA-256 values in the README.
- **Checks.** `check_data.py --final-eval`: 0 stop, 0 warning in both directions (267 pairs). Flagged the pair now numbered `custom-0033` (German statement, Turkish conditional) for the bilingual evaluator.
- **`data/frozen/custom/LISANS_VE_KONTROL.md`.** License and usage note from each document's imprint: DRK "Fair für alle" 1 and 2 are CC BY-SA 3.0 DE; the Münster guide has no open license and is used only for non-commercial course evaluation in the private repo. Counts updated to the 264-pair version after Person 5's cleaning.

## Tools

Scripts and notes were drafted with Claude (AI assistant), as the team plan assigns code drafting to Claude. I ran every command on my own machine, checked the outputs reported above, and made the commits and PRs myself.

## Open item

- The bilingual evaluator's result for the 264-pair alignment form is pending; it will be added to `data/frozen/custom/LISANS_VE_KONTROL.md`.
