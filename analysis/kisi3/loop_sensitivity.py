"""Kişi 3 — tekrar döngülerinin otomatik skora etkisi (yalnızca duyarlılık kontrolü).

Resmî skorlar değişmez. Bu betik aynı skorlama ayarlarıyla (sacreBLEU BLEU ve
chrF++, eval/score.py ile aynı) her rota için iki sayı verir: bütün maddeler ve
döngü maddeleri İKİ ROTADAN BİRDEN çıkarılmış hâli. Çıkarılan maddeler
repetition_check.py'nin bulduğu kimliklerdir; seçim çıktıya göre yapıldığı için
bu sayılar resmî sonuç yerine kullanılmaz.

Kullanım (repo kökünden):
  python analysis/kisi3/loop_sensitivity.py --root .
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repetition_check import read_jsonl, scan  # noqa: E402

SETS = (("flores", "deu_Latn-tur_Latn"), ("flores", "tur_Latn-deu_Latn"),
        ("custom", "deu_Latn-tur_Latn"), ("custom", "tur_Latn-deu_Latn"))


def main(argv=None) -> int:
    from sacrebleu.metrics import BLEU, CHRF

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".", help="data/frozen ve runs/ klasörlerini içeren kök")
    ap.add_argument("--min-repeats", type=int, default=4)
    args = ap.parse_args(argv)

    loops = {(f["file"], f["example_id"]) for f in scan(os.path.join(args.root, "runs"), args.min_repeats)}
    print("| set | direction | excluded | n | metric | direct (all) | pivot (all) | diff (all) "
          "| direct (excl.) | pivot (excl.) | diff (excl.) |")
    print("|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|")
    for ds, direction in SETS:
        name = f"{ds}_{direction}"
        refs = {r["example_id"]: r["target_text"]
                for r in read_jsonl(os.path.join(args.root, "data", "frozen", ds, f"{direction}.ref.jsonl"))}
        outs = {route: {r["example_id"]: r["prediction_text"]
                        for r in read_jsonl(os.path.join(args.root, "runs", route, name + ".jsonl"))}
                for route in ("direct", "pivot")}
        ids = list(refs)
        assert all(set(o) == set(ids) for o in outs.values()), f"{name}: kimlikler eşleşmiyor"
        drop = sorted(eid for f, eid in loops if f == name)
        kept = [i for i in ids if i not in drop]
        for label, metric in (("BLEU", BLEU()), ("chrF++", CHRF(word_order=2))):
            def score(route, keep):
                return metric.corpus_score([outs[route][i] for i in keep], [[refs[i] for i in keep]]).score
            a = {r: score(r, ids) for r in outs}
            b = {r: score(r, kept) for r in outs}
            print(f"| {ds} | {direction} | {', '.join(drop) or '—'} | {len(ids)}→{len(kept)} | {label} | "
                  f"{a['direct']:.1f} | {a['pivot']:.1f} | {a['pivot'] - a['direct']:+.1f} | "
                  f"{b['direct']:.1f} | {b['pivot']:.1f} | {b['pivot'] - b['direct']:+.1f} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
