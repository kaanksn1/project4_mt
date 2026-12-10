#!/usr/bin/env python3
"""Kişi 5 — otomatik skorlar: corpus BLEU (taban), chrF++ ve eşli bootstrap.

Her veri seti × yön için direct ve pivot çıktısını aynı referanslara karşı
puanlar. Fark için eşli bootstrap (aynı yeniden örneklenmiş cümle kümesinde iki
sistem) ile %95 güven aralığı ve tek yönlü p değeri verir. sacreBLEU imzaları
rapora yazılır.

Manifest (yollar manifest dosyasına göre):
  {"systems": ["direct", "pivot"],            # isteğe bağlı; ilk iki sistem karşılaştırılır
   "sets": [
     {"dataset": "flores_devtest", "direction": "deu_Latn-tur_Latn",
      "input": "../data/frozen/flores/devtest_deu_Latn-tur_Latn.jsonl",   # example_id, target_text
      "direct": "../runs/direct/flores_deu_tur.jsonl",                     # example_id, prediction_text
      "pivot": "../runs/pivot/flores_deu_tur.jsonl"},
     ...]}

Kullanım:
  python eval/score.py --manifest eval/score_manifest.json --out eval/scores
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval.human_form import (FormError, index_by_id, manifest_references, parse_direction, read_jsonl,  # noqa: E402
                             run_info, sha256_file)

N_BOOT = 1000
SEED = 20261212


def make_metrics():
    from sacrebleu.metrics import BLEU, CHRF

    return {"BLEU": BLEU(), "chrF++": CHRF(word_order=2)}


# Eşli bootstrap için sacreBLEU'nun cümle istatistiği fonksiyonları kullanılır (sacreBLEU'nun
# kendi paired bootstrap'i de bunları kullanır). Alt çizgili oldukları için sürüm <3 ile
# sınırlı (eval/requirements.txt); test_stats_sum_matches_corpus_score toplamın
# corpus_score ile aynı olduğunu her sürümde denetler.
def sentence_stats(metric, hyps, refs):
    import numpy as np

    return np.asarray(metric._extract_corpus_statistics(hyps, [refs]), dtype=float)


def score_from_stats(metric, stats_sum) -> float:
    return metric._compute_score_from_stats(list(stats_sum)).score


def paired_bootstrap(metric, stats_a, stats_b, n=N_BOOT, seed=SEED) -> dict:
    """stats_*: cümle başına istatistik matrisi (aynı sıra). Fark = B - A."""
    import numpy as np

    rng = np.random.default_rng(seed)
    m = stats_a.shape[0]
    base_a = score_from_stats(metric, stats_a.sum(0))
    base_b = score_from_stats(metric, stats_b.sum(0))
    diffs, a_scores, b_scores = [], [], []
    for _ in range(n):
        idx = rng.integers(0, m, m)
        sa = score_from_stats(metric, stats_a[idx].sum(0))
        sb = score_from_stats(metric, stats_b[idx].sum(0))
        a_scores.append(sa)
        b_scores.append(sb)
        diffs.append(sb - sa)
    diffs = np.asarray(diffs)
    delta = base_b - base_a
    # tek yönlü: gözlenen farkın işaretine karşı örneklerin oranı
    p = float(np.mean(diffs <= 0)) if delta > 0 else float(np.mean(diffs >= 0)) if delta < 0 else 1.0
    return {"a": base_a, "b": base_b, "delta": delta,
            "delta_ci95": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
            "a_ci95": [float(np.percentile(a_scores, 2.5)), float(np.percentile(a_scores, 97.5))],
            "b_ci95": [float(np.percentile(b_scores, 2.5)), float(np.percentile(b_scores, 97.5))],
            "p_value": p, "n_boot": n}


def load_set(entry, base: Path, systems):
    parse_direction(entry["direction"])
    inp_path = base / entry["input"]
    inputs = index_by_id(read_jsonl(inp_path), inp_path, [])
    refs, ref_path = manifest_references(entry, base, inputs, inp_path)
    if set(refs) != set(inputs):
        raise FormError(f"{entry['dataset']} {entry['direction']}: referans ve girdi kimlikleri aynı değil "
                        f"(fark {len(set(refs) ^ set(inputs))})")
    ids = list(inputs)
    outs, files, warnings = {}, {"input": {"path": str(inp_path), "sha256": sha256_file(inp_path)},
                                 "reference": {"path": str(ref_path), "sha256": sha256_file(ref_path)}}, []
    for s in systems:
        path = base / entry[s]
        rows = index_by_id(read_jsonl(path), path, ["prediction_text"])
        missing = [i for i in ids if i not in rows]
        extra = [i for i in rows if i not in refs]
        if missing or extra:
            raise FormError(f"{entry['dataset']} {entry['direction']} {s}: kimlikler referansla aynı değil "
                            f"(eksik {len(missing)}, fazla {len(extra)}; ilk: {(missing or extra)[0]})")
        empty = [i for i in ids if not rows[i]["prediction_text"].strip()]
        if empty:
            warnings.append(f"{s}: {len(empty)} boş çıktı (ilk: {empty[0]}); boş metin olarak puanlandı")
        outs[s] = [rows[i]["prediction_text"] for i in ids]
        files[s] = {"path": str(path), "sha256": sha256_file(path)}
    return ids, [refs[i] for i in ids], outs, files, warnings


def score_set(refs, outs, systems, n_boot=N_BOOT, seed=SEED) -> dict:
    metrics = make_metrics()
    a, b = systems[0], systems[1]
    res = {}
    for name, metric in metrics.items():
        st = {s: sentence_stats(metric, outs[s], refs) for s in systems}
        corpus = {s: score_from_stats(metric, st[s].sum(0)) for s in systems}
        res[name] = {"corpus": corpus, "signature": str(metric.get_signature()),
                     "paired_bootstrap": paired_bootstrap(metric, st[a], st[b], n_boot, seed)}
    return res


def _f(x, d=1):
    return f"{x:.{d}f}"


def render_md(results, systems) -> str:
    a, b = systems[0], systems[1]
    n_boot = results[0]["scores"]["BLEU"]["paired_bootstrap"]["n_boot"] if results else N_BOOT
    lines = ["# Otomatik skorlar", "", f"Fark = {b} − {a}. Eşli bootstrap: {n_boot} örnek, seed {SEED}; "
             "p tek yönlü (gözlenen farkın tersine düşen örneklerin oranı).", ""]
    for metric in ("BLEU", "chrF++"):
        lines += [f"## {metric}", "", f"| Veri seti | Yön | Tür | n | {a} | {b} | Fark | Farkın %95 GA | p |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for r in results:
            pb = r["scores"][metric]["paired_bootstrap"]
            lo, hi = pb["delta_ci95"]
            lines.append(f"| {r['dataset']} | {r['direction']} | {r['result_type']} | {r['n']} | {_f(pb['a'])} | {_f(pb['b'])} | "
                         f"{pb['delta']:+.1f} | [{lo:+.1f}, {hi:+.1f}] | {pb['p_value']:.3f} |")
        lines.append("")
    sigs = sorted({r["scores"][m]["signature"] for r in results for m in ("BLEU", "chrF++")})
    lines += ["## sacreBLEU imzaları", ""] + [f"- `{s}`" for s in sigs]
    warn = [f"- {r['dataset']} {r['direction']}: {w}" for r in results for w in r["warnings"]]
    if warn:
        lines += ["", "## Uyarılar", ""] + warn
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="BLEU, chrF++ ve eşli bootstrap")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-boot", type=int, default=N_BOOT)
    args = ap.parse_args(argv)
    try:
        mpath = Path(args.manifest)
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        systems = manifest.get("systems", ["direct", "pivot"])
        if len(systems) != 2:
            raise FormError(f"tam iki sistem karşılaştırılır (verilen: {systems}); diğerleri için ayrı manifest")
        results = []
        for entry in manifest["sets"]:
            ids, refs, outs, files, warnings = load_set(entry, mpath.parent, systems)
            scores = score_set(refs, outs, systems, args.n_boot)
            results.append({"dataset": entry["dataset"], "direction": entry["direction"], "n": len(ids),
                            "result_type": entry.get("result_type", "pretrained_inference"),
                            "files": files, "warnings": warnings, "scores": scores})
            pb = scores["BLEU"]["paired_bootstrap"]
            print(f"[score] {entry['dataset']} {entry['direction']}: BLEU {systems[0]} {pb['a']:.1f} / "
                  f"{systems[1]} {pb['b']:.1f} (Δ {pb['delta']:+.1f}, p {pb['p_value']:.3f})", file=sys.stderr)
            for w in warnings:
                print(f"[score] UYARI: {w}", file=sys.stderr)
    except FormError as exc:
        print(f"[score] DURDUR: {exc}", file=sys.stderr)
        return 2
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    doc = {"created_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
           "manifest": str(mpath), "manifest_sha256": sha256_file(mpath), "systems": systems,
           "n_boot": args.n_boot, "seed": SEED, **run_info(("sacrebleu", "numpy")), "results": results}
    (out / "scores.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "scores.md").write_text(render_md(results, systems), encoding="utf-8")
    print(f"[score] -> {out / 'scores.md'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
