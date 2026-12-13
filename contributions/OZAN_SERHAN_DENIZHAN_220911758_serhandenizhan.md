# Ozan Serhan Denizhan – 220911758 – serhandenizhan

Person 5: evaluation, LLM judging, human calibration, error analysis, report and presentation. This report lists only my own work: [PR #3](https://github.com/kaanksn1/project4_mt/pull/3), [PR #7](https://github.com/kaanksn1/project4_mt/pull/7), [PR #8](https://github.com/kaanksn1/project4_mt/pull/8), [PR #9](https://github.com/kaanksn1/project4_mt/pull/9), [PR #10](https://github.com/kaanksn1/project4_mt/pull/10) and [PR #14](https://github.com/kaanksn1/project4_mt/pull/14).

It does not claim:
- Serdar Kaan's (Person 1) integration, official translation runs, official score table and the Codex judge run
- Samed's (Person 2) data preparation, custom set, alignment and license note
- Kemal's (Person 3) shared NLLB call, direct route and loop analysis
- Adnan's (Person 4) pivot route and pivot error analysis (the content-drop observation in the report is his; I recounted it)
- the bilingual judgments, which were made by an independent rater outside the team

## Evaluation tools (PR #3, PR #8, PR #14)

- **Pre-registered sampling plans** (`eval/plan/`), committed before any model output existed.
- **Blind A/B human form** (`eval/human_form.py`, `eval/gform.py`): balanced A/B order, no route names, mapping committed before sending.
- **Three-round LLM judge** (`eval/llm_judge.py`): blind, order swapped, with reference; council by majority; bilingual review list.
- **Scoring and checks** (`eval/score.py`, `eval/verify_runs.py`, `eval/examples.py`): BLEU, chrF++, paired bootstrap, run verification, error candidates.

## Results (PR #14)

- Ran the Claude and Gemini judges and merged them with the Codex results.
- Collected the human form (80 decisions, 20 alignment pairs); per-direction Cohen's κ.
- Built and collected a second blind form for 40 items the council could not decide (`eval/review_form.py`).
- Wrote the English report (`eval/reports/report.md`) and the 5-slide presentation (`sunum/`).

## Fixes to other parts (PR #7, PR #9, PR #10)

- Final cleaning of the custom set before any model output (267 → 264 pairs).
- Run-record and input-guard fixes to the direct and pivot routes.

## Tools

Code, report and slides were drafted with Claude (AI assistant), which also ran commands in my session at my request. The human judgments are not AI output.
