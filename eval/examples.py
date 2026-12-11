#!/usr/bin/env python3
"""Kişi 5 — hata analizi için aday örnekleri çıkarır (seçim ve yorum insanın işi).

Her set × yön için kaynak, direct, İngilizce ara çeviri (pivot_en_text), pivot ve
referansı yan yana koyar; cümle chrF++'ı ve basit bayraklarla aday sıralar:
  - chrF farkı: rotalardan birinin referansa belirgin daha uzak olduğu cümleler
  - sayı kaybı: kaynaktaki bir sayı çeviride yok. Pivotta adım tahmini:
      ara çeviride de yoksa "adım 1 (kaynak→İngilizce)", ara çeviride var ama
      sonda yoksa "adım 2 (İngilizce→hedef)"
  - üretim sınırı: koşu kaydında truncated listesinde olan kimlikler

Kullanım:
  python eval/examples.py --manifest eval/manifests/score.json --out eval/reports/error_candidates
Çıktı: <out>.md (set/yön başına en çok --top aday) ve <out>.csv (tüm satırlar).
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval.human_form import manifest_references, read_jsonl  # noqa: E402

NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")


def numbers(text: str) -> set[str]:
    return {n.replace(".", "").replace(",", "") for n in NUM_RE.findall(text or "")}


def sentence_chrf(hyp: str, ref: str) -> float:
    from sacrebleu.metrics import CHRF

    return CHRF(word_order=2).sentence_score(hyp, [ref]).score


def truncated_ids(pred_path: Path) -> set[str]:
    rec = pred_path.with_suffix(".run.json")
    if not rec.exists():
        return set()
    t = json.loads(rec.read_text(encoding="utf-8")).get("truncated") or []
    if isinstance(t, dict):
        return {i for v in t.values() for i in v}
    return set(t)


def collect(entry, base: Path) -> list[dict]:
    inp = base / entry["input"]
    inputs = {r["example_id"]: r for r in read_jsonl(inp)}
    refs, _ = manifest_references(entry, base, inputs, inp)
    direct = {r["example_id"]: r for r in read_jsonl(base / entry["direct"])}
    pivot = {r["example_id"]: r for r in read_jsonl(base / entry["pivot"])}
    cut_d, cut_p = truncated_ids(base / entry["direct"]), truncated_ids(base / entry["pivot"])
    rows = []
    for eid, rec in inputs.items():
        src, ref = rec["source_text"], refs[eid]
        d, p = direct[eid]["prediction_text"], pivot[eid]["prediction_text"]
        en = pivot[eid].get("pivot_en_text", "")
        cd, cp = sentence_chrf(d, ref), sentence_chrf(p, ref)
        flags = []
        src_nums = numbers(src)
        if src_nums - numbers(d):
            flags.append(f"direct sayı kaybı: {', '.join(sorted(src_nums - numbers(d)))}")
        lost_p = src_nums - numbers(p)
        if lost_p:
            step = "adım 1 (kaynak→İngilizce)" if lost_p - numbers(en) else "adım 2 (İngilizce→hedef)"
            flags.append(f"pivot sayı kaybı: {', '.join(sorted(lost_p))} — {step}")
        if eid in cut_d:
            flags.append("direct üretim sınırı")
        if eid in cut_p:
            flags.append("pivot üretim sınırı")
        rows.append({"set": entry["dataset"], "direction": entry["direction"], "example_id": eid,
                     "source": src, "direct": d, "pivot_en": en, "pivot": p, "reference": ref,
                     "chrf_direct": round(cd, 1), "chrf_pivot": round(cp, 1), "chrf_gap": round(cp - cd, 1),
                     "flags": "; ".join(flags)})
    return rows


def pick(rows, top: int) -> list[dict]:
    flagged = [r for r in rows if r["flags"]]
    worse_pivot = sorted(rows, key=lambda r: r["chrf_gap"])[:top]
    worse_direct = sorted(rows, key=lambda r: -r["chrf_gap"])[:top]
    seen, out = set(), []
    for r in flagged + worse_pivot + worse_direct:
        if r["example_id"] not in seen:
            seen.add(r["example_id"])
            out.append(r)
    return out


def render(groups, top) -> str:
    lines = ["# Hata analizi adayları", "",
             "Otomatik sıralama: bayraklılar, pivotun direct'ten en kötü olduğu ve direct'in pivottan en kötü "
             f"olduğu ilk {top} cümle. Sunumdaki örnekler bunların içinden elle seçilir ve yorumlanır.", ""]
    for (ds, d), rows in groups.items():
        lines += [f"## {ds} · {d}", ""]
        for r in rows:
            lines += [f"### {r['example_id']}  (chrF++ direct {r['chrf_direct']} · pivot {r['chrf_pivot']})"
                      + (f" — {r['flags']}" if r["flags"] else ""), "",
                      f"- **Kaynak:** {r['source']}", f"- **Direct:** {r['direct']}",
                      f"- **İngilizce ara:** {r['pivot_en']}", f"- **Pivot:** {r['pivot']}",
                      f"- **Referans:** {r['reference']}", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Hata analizi adayları")
    ap.add_argument("--manifest", default="eval/manifests/score.json")
    ap.add_argument("--out", default="eval/reports/error_candidates")
    ap.add_argument("--top", type=int, default=8)
    args = ap.parse_args(argv)
    mpath = Path(args.manifest)
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    groups, all_rows = {}, []
    for e in manifest["sets"]:
        rows = collect(e, mpath.parent)
        all_rows += rows
        groups[(e["dataset"], e["direction"])] = pick(rows, args.top)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".md").write_text(render(groups, args.top), encoding="utf-8")
    with open(out.with_suffix(".csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(all_rows[0]))
        w.writeheader()
        w.writerows(all_rows)
    print(f"[examples] {len(all_rows)} satır; adaylar -> {out.with_suffix('.md')}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
