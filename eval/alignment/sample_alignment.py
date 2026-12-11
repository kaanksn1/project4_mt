#!/usr/bin/env python3
"""Kişi 5 — kendi set için 20 çiftlik hizalama kontrol örneği (veri kalite kontrolü).

Dondurulmuş, temizlenmiş setten (data/frozen/custom/custom_deu_Latn-tur_Latn.jsonl)
belge (group_id) oranında katmanlı, sabit tohumlu rastgele seçim yapar; model çıktısı
kullanılmaz. Çıktı align_docs.py ile aynı CSV biçimindedir ve
`human_form.py make --alignment-sample` ile forma ayrı sayfa olarak girer.

  python eval/alignment/sample_alignment.py
  python eval/alignment/sample_alignment.py --collect doldurulmus_form.xlsx   # sonucu say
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


SHEET = "Hizalama kontrolü"
LABELS = {"evet": "Evet", "kısmen": "Kısmen", "kismen": "Kısmen", "hayır": "Hayır", "hayir": "Hayır"}


def collect(form: str, sample_csv: str, out: str) -> int:
    """Doldurulmuş formdaki hizalama sayfasını sayar; boş/geçersiz satır varsa durur."""
    from openpyxl import load_workbook

    expected = [r[0] for r in csv.reader(open(sample_csv, encoding="utf-8-sig"))][1:]
    wb = load_workbook(form, read_only=True, data_only=True)
    if SHEET not in wb.sheetnames:
        print(f"[alignment] DURDUR: formda '{SHEET}' sayfası yok")
        return 1
    rows = [list(r) + [None] * 5 for r in wb[SHEET].iter_rows(min_row=2, values_only=True) if r and r[0]]
    wb.close()
    got = {str(r[0]).strip(): (LABELS.get(str(r[3] or "").strip().lower()), (r[4] or "")) for r in rows}
    errors = [f"{eid}: eksik satır" for eid in expected if eid not in got]
    errors += [f"{eid}: geçersiz/boş karar" for eid in expected if eid in got and not got[eid][0]]
    if errors:
        print("[alignment] DURDUR:\n  " + "\n  ".join(errors))
        return 1
    counts = {k: sum(got[e][0] == k for e in expected) for k in ("Evet", "Kısmen", "Hayır")}
    lines = ["# Hizalama kalite kontrolü (kendi set, 20 çift)", "",
             "| Evet | Kısmen | Hayır |", "|---|---|---|",
             f"| {counts['Evet']} | {counts['Kısmen']} | {counts['Hayır']} |", "",
             "| Kimlik | Karar | Not |", "|---|---|---|"]
    lines += [f"| {e} | {got[e][0]} | {str(got[e][1]).replace('|', '/')} |" for e in expected]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    Path(out).with_suffix(".json").write_text(json.dumps(
        {"counts": counts, "items": {e: {"label": got[e][0], "note": str(got[e][1])} for e in expected}},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[alignment] {counts} -> {out}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default="data/frozen/custom/custom_deu_Latn-tur_Latn.jsonl")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--out", default="eval/alignment/alignment_check_sample.csv")
    ap.add_argument("--collect", help="doldurulmuş form.xlsx: hizalama sayfasını say")
    ap.add_argument("--report", default="eval/reports/human/alignment_result.md")
    args = ap.parse_args(argv)
    if args.collect:
        return collect(args.collect, args.out, args.report)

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
