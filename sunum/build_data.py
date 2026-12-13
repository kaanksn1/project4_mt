#!/usr/bin/env python3
"""Kişi 5 — değerlendirme çıktılarından sunum verisi (sunum/data.json) ve rapor tabloları üretir.

Okur (bulunanları; eksik olan bölüm atlanır, sunumda "pending" kalır):
  eval/reports/scores/scores.json            score.py
  eval/reports/judge/agg_{flores,custom}/judge_decisions.jsonl   llm_judge.py aggregate
  eval/reports/human/alignment_result.json   sample_alignment.py --collect
  eval/reports/error_candidates.csv          examples.py
  sunum/selections.json                      ELLE: seçilen hata örnekleri, sonuç maddeleri, Codex modeli

Yazar:
  sunum/data.json                            build_deck.js okur
  eval/reports/results_tables.md             report.md'deki §5 tablolarının dolu hali

  python sunum/build_data.py && node sunum/build_deck.js

selections.json biçimi:
  {"codex_model": "…",
   "examples": [{"set": "custom", "direction": "deu_Latn-tur_Latn", "example_id": "custom-0204",
                 "where": "meaning changed at step 2 (EN→TR)", "explanation": "…"}],
   "conclusions": ["…", "…"]}
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval.llm_judge import agreement_stats  # noqa: E402

SETS = ("flores", "custom")
DIRS = ("deu_Latn-tur_Latn", "tur_Latn-deu_Latn")
SET_NAME = {"flores": "FLORES", "custom": "Public-service"}
DIR_NAME = {"deu_Latn-tur_Latn": "DE→TR", "tur_Latn-deu_Latn": "TR→DE"}


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def scores(path: Path):
    if not path.exists():
        return None, []
    data = json.loads(path.read_text(encoding="utf-8"))
    rows, sigs = [], set()
    for r in data["results"]:
        b, c = r["scores"]["BLEU"], r["scores"]["chrF++"]
        sigs |= {f"BLEU {b['signature']}", f"chrF++ {c['signature']}"}
        # paired_bootstrap: a = direct, b = pivot, delta = pivot − direct
        rows.append({"set": r["dataset"], "direction": r["direction"], "n": r["n"],
                     "bleu_direct": b["corpus"]["direct"], "bleu_pivot": b["corpus"]["pivot"],
                     "bleu_delta": b["paired_bootstrap"]["delta"], "bleu_ci": b["paired_bootstrap"]["delta_ci95"],
                     "bleu_p": b["paired_bootstrap"].get("p_value"),
                     "chrf_direct": c["corpus"]["direct"], "chrf_pivot": c["corpus"]["pivot"],
                     "chrf_delta": c["paired_bootstrap"]["delta"], "chrf_ci": c["paired_bootstrap"]["delta_ci95"],
                     "chrf_p": c["paired_bootstrap"].get("p_value")})
    return rows, sorted(sigs)


def judge(judge_dir: Path):
    rows, kappa, judges = [], [], set()
    for ds in SETS:
        path = judge_dir / f"agg_{ds}" / "judge_decisions.jsonl"
        if not path.exists():
            continue
        dec = read_jsonl(path)
        for d in DIRS:
            dk = [r for r in dec if r["direction"] == d]
            if not dk:
                continue
            judges |= {n for r in dk for n in r["judges"]}
            c = Counter(r["council"] for r in dk)
            rows.append({"set": ds, "direction": d, "n": len(dk), "direct": c["direct"], "pivot": c["pivot"],
                         "tie": c["tie"], "review": c["review"], "coverage": 1 - c["review"] / len(dk),
                         "bilingual_review": sum(r["bilingual_review"] for r in dk)})
            human = {(r["direction"], r["example_id"]): r["human"] for r in dk if "human" in r}
            if ds == "flores" and human:
                pred = {(r["direction"], r["example_id"]): r["council"] for r in dk}
                s = agreement_stats(pred, human)
                kappa.append({"direction": d, "kappa": s["kappa"], "n": s["n"], "decided": s["decided"],
                              "coverage": s["coverage"], "accuracy": s["accuracy_on_decided"]})
    return rows or None, kappa or None, sorted(judges)


def examples(sel: dict, cand_path: Path):
    wanted = sel.get("examples") or []
    if not wanted or not cand_path.exists():
        return None
    with open(cand_path, encoding="utf-8-sig", newline="") as fh:
        cands = {(r["set"], r["direction"], r["example_id"]): r for r in csv.DictReader(fh)}
    out = []
    for w in wanted:
        r = cands.get((w["set"], w["direction"], w["example_id"]))
        if not r:
            raise SystemExit(f"[build_data] DURDUR: seçilen örnek adaylarda yok: {w}")
        out.append({"example_id": w["example_id"], "title": w.get("title", ""), "where": w.get("where", ""),
                    "explanation": w.get("explanation", ""),
                    **{k: r[k] for k in ("source", "direct", "pivot_en", "pivot", "reference")}})
    return out


def f1(x):
    return "—" if x is None else f"{x:.1f}".replace("-0.0", "0.0")


def ci(a):
    if not a:
        return "—"
    s = f"[{f1(a[0])}, {f1(a[1])}]"
    return s + " ∋ 0" if a[0] <= 0 <= a[1] else s


def tables(data: dict, sigs: list[str], judges: list[str]) -> str:
    L = ["# Results tables (generated by sunum/build_data.py)", ""]
    if data.get("scores"):
        L += ["## 5.1 Automatic scores", "",
              "| Set | Direction | BLEU direct | BLEU pivot | Δ (95% CI) | chrF++ direct | chrF++ pivot | Δ (95% CI) |",
              "|---|---|---|---|---|---|---|---|"]
        for r in data["scores"]:
            L.append(f"| {SET_NAME[r['set']]} | {DIR_NAME[r['direction']]} | {f1(r['bleu_direct'])} | {f1(r['bleu_pivot'])} | "
                     f"{f1(r['bleu_delta'])} {ci(r['bleu_ci'])} | {f1(r['chrf_direct'])} | {f1(r['chrf_pivot'])} | "
                     f"{f1(r['chrf_delta'])} {ci(r['chrf_ci'])} |")
        L += ["", "Δ = pivot − direct; `∋ 0` = the 95% CI contains zero (not significant).", "",
              "sacreBLEU signatures:", ""] + [f"- `{s}`" for s in sigs] + [""]
    if data.get("judge"):
        L += ["## 5.2 LLM council", "", f"Judges: {', '.join(judges)}" +
              (f" (Codex: {data['codex_model']})" if data.get("codex_model") else ""), "",
              "| Set | Direction | n | direct | pivot | tie | review | Coverage | Bilingual review list |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in data["judge"]:
            L.append(f"| {SET_NAME[r['set']]} | {DIR_NAME[r['direction']]} | {r['n']} | {r['direct']} | {r['pivot']} | "
                     f"{r['tie']} | {r['review']} | {100 * r['coverage']:.0f}% | {r['bilingual_review']} |")
        L += [""]
    if data.get("kappa"):
        L += ["## 5.3 Human vs. council (FLORES)", "",
              "| Direction | Compared | Council decided | Coverage | Accuracy | Cohen's κ |", "|---|---|---|---|---|---|"]
        for r in data["kappa"]:
            pct = lambda x: "—" if x is None else f"{100 * x:.0f}%"  # noqa: E731
            k = "—" if r["kappa"] is None else f"{r['kappa']:.2f}"
            L.append(f"| {DIR_NAME[r['direction']]} | {r['n']} | {r['decided']} | {pct(r['coverage'])} | {pct(r['accuracy'])} | {k} |")
        L += [""]
    if data.get("alignment"):
        a = data["alignment"]
        L += ["## Alignment check (public-service set, 20 pairs)", "", "| Yes | Partly | No |", "|---|---|---|",
              f"| {a['Evet']} | {a['Kısmen']} | {a['Hayır']} |", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--reports", default=str(ROOT / "eval" / "reports"))
    ap.add_argument("--selections", default=str(ROOT / "sunum" / "selections.json"))
    ap.add_argument("--out", default=str(ROOT / "sunum" / "data.json"))
    args = ap.parse_args(argv)
    R = Path(args.reports)
    sel_path = Path(args.selections)
    sel = json.loads(sel_path.read_text(encoding="utf-8")) if sel_path.exists() else {}

    data = {}
    sc, sigs = scores(R / "scores" / "scores.json")
    jd, kp, judges = judge(R / "judge")
    al_path = R / "human" / "alignment_result.json"
    ex = examples(sel, R / "error_candidates.csv")
    for key, val in (("scores", sc), ("judge", jd), ("kappa", kp), ("examples", ex),
                     ("alignment", json.loads(al_path.read_text(encoding="utf-8"))["counts"] if al_path.exists() else None),
                     ("conclusions", sel.get("conclusions")), ("judge_footnote", sel.get("judge_footnote")), ("codex_model", sel.get("codex_model"))):
        if val:
            data[key] = val
    Path(args.out).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (R / "results_tables.md").write_text(tables(data, sigs, judges) + "\n", encoding="utf-8")
    have = ", ".join(data) or "hiçbiri"
    missing = ", ".join(k for k in ("scores", "judge", "kappa", "alignment", "examples", "conclusions") if k not in data)
    print(f"[build_data] dolu: {have}" + (f" · bekleyen: {missing}" if missing else ""))
    print(f"[build_data] -> {args.out}, {R / 'results_tables.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
