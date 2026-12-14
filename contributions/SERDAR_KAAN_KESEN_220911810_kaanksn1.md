# Serdar Kaan Kesen · 220911810 · kaanksn1

Person 1 handled GitHub integration, the eight official translation runs and automatic scores, and the Codex judge runs.

## GitHub integration and run setup

- Integrated the frozen FLORES+ and public-service test sets, the shared NLLB and direct route, the pivot route, and the scoring manifests. I merged the direct implementation before the pivot route so both used the same translation function and configuration. [Integration checkpoint used for the official runs](https://github.com/kaanksn1/project4_mt/commit/c4ca248d54da73af73146a59f4471b724669d2b0)
- Reviewed the judge workflow against the project files. The review covered joining separate reference files by `example_id`, checking the job file and command when resuming, and sending R3 disagreements to bilingual review. Serhan implemented these corrections. [Judge review and fixes](https://github.com/kaanksn1/project4_mt/pull/3) · [Correction commit](https://github.com/kaanksn1/project4_mt/commit/b29e705)
- Merged the supplementary direct and pivot analyses and the source and licence documentation. [PR #11](https://github.com/kaanksn1/project4_mt/pull/11) · [PR #12](https://github.com/kaanksn1/project4_mt/pull/12) · [PR #13](https://github.com/kaanksn1/project4_mt/pull/13)

## Official translation runs and scoring

- Ran direct translation and the English pivot for DE→TR and TR→DE on FLORES+ devtest (1,012 examples per direction) and the frozen public-service set (264 per direction). All eight runs used `facebook/nllb-200-distilled-600M` at the recorded revision, four beams, deterministic decoding, a 256-token generation limit and the same frozen inputs for both routes. They ran on an AMD Radeon RX 7800 XT with ROCm under WSL2. [Run verification and hardware record](https://github.com/kaanksn1/project4_mt/blob/main/eval/reports/runs_check.md)
- Checked the input and output IDs and counts, retained the run records and the pivot's English intermediate text, computed corpus BLEU and chrF++, and committed the predictions and scores. [Official run commit](https://github.com/kaanksn1/project4_mt/commit/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97) · [Automatic score table](https://github.com/kaanksn1/project4_mt/blob/main/runs/eval/all/scores.md)
- Prepared a supplementary 20-pair alignment form from the 264-pair snapshot. The final report records the independent rater's results on the separate sample used in the evaluation. [Supplementary form commit](https://github.com/kaanksn1/project4_mt/commit/78ee25f3c6989e1ea9129d382b7aa700f053348e) · [Reported alignment results](https://github.com/kaanksn1/project4_mt/blob/main/eval/reports/human/alignment_result.md)

## Codex judge

- Ran Codex CLI on Windows with `-m gpt-6.3-astra` and reasoning effort `low`, using the exact FLORES and public-service job files prepared by Serhan. The run produced 1,200 valid verdicts per set across two directions and three rounds. I resumed after usage limits and verified the job hashes, IDs, A/B labels and compatibility with the aggregation script before handing over both result files and both run logs. [FLORES run log](https://github.com/kaanksn1/project4_mt/blob/main/eval/reports/judge/codex_flores.jsonl.runs.jsonl) · [Public-service run log](https://github.com/kaanksn1/project4_mt/blob/main/eval/reports/judge/codex_custom.jsonl.runs.jsonl)

I used Codex to check the integration, run the experiments and verify the files. Samed handled data preparation, Kemal the direct route and shared NLLB code, Adnan the pivot route, and Serhan the evaluation pipeline, other judges, calibration, report and presentation. The bilingual ratings were provided by the independent rater. [Final team report](https://github.com/kaanksn1/project4_mt/blob/main/eval/reports/report.md)
