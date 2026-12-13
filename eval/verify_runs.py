#!/usr/bin/env python3
"""Kişi 5 — resmî koşu dosyalarını değerlendirmeden önce doğrular.

eval/manifests/score.json'daki her set × yön × rota için:
  - tahmin dosyası ve <çıktı>.run.json var mı
  - kimlikler referansla birebir aynı mı (sıra girdiyle aynı), kayıt sayısı doğru mu,
    yinelenen ya da boş tahmin var mı; pivotta pivot_en_text dolu mu
  - koşu kaydındaki output_sha256 dosyayla, input_sha256 dondurulmuş girdiyle aynı mı
  - rota, diller, ortak decoding ayarları (num_beams=4, do_sample=false,
    max_new_tokens=256), result_type, git_dirty
  - sekiz koşuda model, revision ve git commit aynı mı
  - üretim sınırına takılan (truncated) kimlikler

Kullanım:
  python eval/verify_runs.py --manifest eval/manifests/score.json --out eval/reports/runs_check.md
Çıkış kodu: 0 hepsi tamam, 1 en az bir DURDUR.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval.human_form import (FormError, manifest_references, parse_direction, read_jsonl,  # noqa: E402
                             run_info, sha256_file)

EXPECTED_DECODING = {"num_beams": 4, "do_sample": False, "max_new_tokens": 256}


def run_record_path(pred: Path) -> Path:
    return pred.with_suffix(".run.json")


def check_one(entry, route, base: Path) -> tuple[dict, list[str], list[str]]:
    """(özet, durdur, uyarı) döndürür."""
    stop, warn = [], []
    src, tgt = parse_direction(entry["direction"])
    inp = base / entry["input"]
    pred = base / entry[route]
    summary = {"set": entry["dataset"], "direction": entry["direction"], "route": route, "file": str(pred)}
    inputs = {r["example_id"]: r for r in read_jsonl(inp)}
    refs, _ = manifest_references(entry, base, inputs, inp)
    if not pred.exists():
        return summary, [f"tahmin dosyası yok: {pred}"], warn
    rows = read_jsonl(pred)
    ids = [r.get("example_id") for r in rows]
    summary["n"] = len(rows)
    dup = [k for k, v in Counter(ids).items() if v > 1]
    if dup:
        stop.append(f"yinelenen kimlik: {len(dup)} (ilk: {dup[0]})")
    if set(ids) != set(refs):
        missing, extra = set(refs) - set(ids), set(ids) - set(refs)
        stop.append(f"kimlikler referansla aynı değil: eksik {len(missing)}, fazla {len(extra)}")
    elif ids != list(inputs):
        warn.append("satır sırası girdiyle aynı değil (puanlama kimlikle eşleştiği için sorun değil)")
    empty = [r["example_id"] for r in rows if not str(r.get("prediction_text", "")).strip()]
    if empty:
        warn.append(f"boş tahmin: {len(empty)} ({', '.join(empty[:5])})")
    if route == "pivot":
        no_en = [r["example_id"] for r in rows if not str(r.get("pivot_en_text", "")).strip()]
        if no_en:
            warn.append(f"boş ya da eksik pivot_en_text: {len(no_en)} ({', '.join(no_en[:5])})")

    rec_path = run_record_path(pred)
    if not rec_path.exists():
        stop.append(f"koşu kaydı yok: {rec_path}")
        return summary, stop, warn
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    summary["record"] = {k: rec.get(k) for k in ("model", "model_revision", "git_commit", "git_dirty",
                                                 "result_type", "device")}
    summary["hardware"] = rec.get("hardware")
    if rec.get("output_sha256") != sha256_file(pred):
        stop.append("koşu kaydındaki output_sha256 dosyayla eşleşmiyor")
    if rec.get("input_sha256") != sha256_file(inp):
        stop.append("koşu kaydındaki input_sha256 dondurulmuş girdiyle eşleşmiyor")
    if rec.get("route") != route:
        stop.append(f"koşu kaydındaki rota {rec.get('route')!r}, beklenen {route!r}")
    if (rec.get("src_lang"), rec.get("tgt_lang")) != (src, tgt):
        stop.append(f"diller {rec.get('src_lang')}→{rec.get('tgt_lang')}, beklenen {src}→{tgt}")
    if rec.get("n_records") not in (None, len(rows)):
        stop.append(f"koşu kaydında n_records {rec.get('n_records')}, dosyada {len(rows)}")
    dec = rec.get("decoding") or {}
    bad = {k: dec.get(k) for k, v in EXPECTED_DECODING.items() if dec.get(k) != v}
    if bad:
        stop.append(f"decoding ortak ayardan farklı: {bad}")
    if rec.get("git_dirty"):
        warn.append("git_dirty: true (commit'lenmemiş değişiklikle koşulmuş)")
    if rec.get("result_type") != "pretrained_inference":
        warn.append(f"result_type {rec.get('result_type')!r}")
    trunc = rec.get("truncated") or []
    if isinstance(trunc, dict):  # pivot: adım adım
        summary["truncated"] = {k: list(v) for k, v in trunc.items()}
    else:
        summary["truncated"] = list(trunc)
    return summary, stop, warn


def render(results, cross) -> str:
    lines = ["# Resmî koşu dosyaları doğrulaması", "",
             "| Set | Yön | Rota | n | Sonuç | Üretim sınırı (truncated) | Not |", "|---|---|---|---|---|---|---|"]
    for s, stop, warn in results:
        t = s.get("truncated")
        if isinstance(t, dict):
            t_txt = "; ".join(f"{k}: {', '.join(v) or '—'}" for k, v in t.items())
        else:
            t_txt = ", ".join(t or []) or "—"
        lines.append(f"| {s['set']} | {s['direction']} | {s['route']} | {s.get('n', '—')} | "
                     f"{'DURDUR' if stop else 'tamam'} | {t_txt} | {'; '.join(stop + warn) or ''} |")
    lines += ["", "## Sekiz koşuda ortak alanlar", ""]
    for k, vals in cross.items():
        lines.append(f"- `{k}`: {', '.join(f'`{v}`' for v in vals)}" + (" ⚠ farklı" if len(vals) > 1 else ""))
    hw = next((s.get("hardware") for s, _, _ in results if s.get("hardware")), None)
    if hw:
        lines += ["", "## Donanım (ilk kayıt)", "", "```json", json.dumps(hw, ensure_ascii=False, indent=2), "```"]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Resmî koşu dosyalarını doğrula")
    ap.add_argument("--manifest", default="eval/manifests/score.json")
    ap.add_argument("--out", default="eval/reports/runs_check.md")
    args = ap.parse_args(argv)
    try:
        mpath = Path(args.manifest)
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        results = [check_one(e, route, mpath.parent) for e in manifest["sets"] for route in manifest["systems"]]
    except FormError as exc:
        print(f"[verify] DURDUR: {exc}", file=sys.stderr)
        return 2
    cross = {}
    for key in ("model", "model_revision", "git_commit", "result_type"):
        vals = sorted({str(s["record"].get(key)) for s, _, _ in results if "record" in s})
        if vals:
            cross[key] = vals
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = render(results, cross)
    out.write_text(text, encoding="utf-8")
    (out.with_suffix(".json")).write_text(json.dumps(
        {"results": [{"summary": s, "stop": st, "warn": w} for s, st, w in results], "cross": cross,
         **run_info()}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(text, file=sys.stderr)
    n_stop = sum(1 for _, st, _ in results if st)
    print(f"[verify] {len(results)} koşu, {n_stop} DURDUR -> {out}", file=sys.stderr)
    return 1 if n_stop else 0


if __name__ == "__main__":
    sys.exit(main())
