#!/usr/bin/env python3
"""Kişi 5 — kendi set için 20 çiftlik hizalama kontrol örneği (veri kalite kontrolü).

Dondurulmuş, temizlenmiş setten (data/frozen/custom/custom_deu_Latn-tur_Latn.jsonl)
belge (group_id) oranında katmanlı, sabit tohumlu rastgele seçim yapar; model çıktısı
kullanılmaz. Çıktı align_docs.py ile aynı CSV biçimindedir ve
`human_form.py make --alignment-sample` ile forma ayrı sayfa olarak girer.

  python eval/alignment/sample_alignment.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path


def allocate(sizes: dict, n: int) -> dict:
    """En büyük kalan yöntemiyle belge başına örnek sayısı."""
    total = sum(sizes.values())
    raw = {k: n * v / total for k, v in sizes.items()}
    out = {k: int(x) for k, x in raw.items()}
    for k in sorted(raw, key=lambda k: (-(raw[k] - out[k]), k))[: n - sum(out.values())]:
        out[k] += 1
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default="data/frozen/custom/custom_deu_Latn-tur_Latn.jsonl")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--out", default="eval/alignment/alignment_check_sample.csv")
    args = ap.parse_args(argv)

    rows = [json.loads(line) for line in open(args.data, encoding="utf-8")]
    by_doc = defaultdict(list)
    for r in rows:
        by_doc[r["group_id"]].append(r)
    quota = allocate({k: len(v) for k, v in by_doc.items()}, args.n)
    picked = []
    for doc in sorted(by_doc):
        picked += random.Random(f"{args.seed}:{doc}").sample(by_doc[doc], quota[doc])
    picked.sort(key=lambda r: r["example_id"])

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["example_id", "Almanca", "Türkçe", "Aynı anlam? (Evet/Kısmen/Hayır)", "Not"])
        for r in picked:
            w.writerow([r["example_id"], r["source_text"], r["target_text"], "", ""])
    meta = {"data": args.data, "data_sha256": hashlib.sha256(Path(args.data).read_bytes()).hexdigest(),
            "n_data": len(rows), "n": len(picked), "seed": args.seed, "per_doc": quota,
            "ids": [r["example_id"] for r in picked]}
    out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[alignment] {len(picked)} çift {quota} -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
