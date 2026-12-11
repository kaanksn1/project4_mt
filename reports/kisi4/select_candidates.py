#!/usr/bin/env python3
"""Kişi 4 — pivot hata ADAYLARINI resmî koşu çıktılarından otomatik işaretler.

Bu betik yalnızca okur. Resmî koşu ve girdi dosyalarını değiştirmez; onları
`git show <rev>:<yol>` ile doğrudan commit'ten okur (varsayılan: kisi1-runs@5b8eadc).
Skor tablosu hesaplamaz. Cümle chrF++ yalnızca aday sıralamak içindir.

Her set × yön için satır başına:
  - chrF++ (sacrebleu 2.6.0, word_order=2) direct ve pivot için, Δ = pivot − direct
  - pivota özgü bayraklar ve adım tahmini (adım 1: kaynak → İngilizce, adım 2: İngilizce → hedef):
      loop      : 1–4 kelimelik öbek arka arkaya ≥ 4 kez (ara metinde varsa adım 1, yoksa adım 2)
      omission  : pivot son çeviri direct'e göre < %60 karakter; ara metin/kaynak oranı
                  ≥ 0.7 ise adım 2 (ara metin tam), değilse adım 1
      negation  : kaynakta olumsuzluk var, direct'te var, pivot son çeviride yok
                  (ara metinde de yoksa adım 1, varsa adım 2)
      number    : kaynaktaki bir sayı direct'te var, pivotta yok (ara metinde de yoksa adım 1)
      pronoun   : tur→deu'da ara metinde cinsiyetli zamir (he/his/him/she/her) var, kaynakta
                  cinsiyetli kelime yok — Türkçe "o" İngilizcede cinsiyet kazanmış olabilir (adım 1)
Adaylar: Δ ≤ --delta (varsayılan −15) veya en az bir bayrak. Seçim ve yorum insanın işidir.

Kullanım (repo kökünden, kisi1-runs dalı fetch edilmiş olmalı):
  python reports/kisi4/select_candidates.py --rev 5b8eadc --out reports/kisi4/pivot_aday_listesi.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys

SETS = ("flores", "custom")
DIRS = ("deu_Latn-tur_Latn", "tur_Latn-deu_Latn")

NEG = {
    "deu_Latn": re.compile(r"\b(nicht|kein\w*|nie|niemals|nichts|niemand|ohne)\b", re.I),
    "tur_Latn": re.compile(r"(\b(değil\w*|yok\w*|hiç|asla|hiçbir)\b|\w+(m[ıiuü]yor|m[ae]y[ae]c[ae]k|m[ae]d[ıi]|m[ae]m[ıi]ş|m[ae]z)\w*)", re.I),
    "eng_Latn": re.compile(r"(\b(not|no|never|none|nothing|nobody|neither|nor|without|cannot)\b|n't\b)", re.I),
}
NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")
GENDERED_EN = re.compile(r"\b(he|his|him|himself|she|her|hers|herself)\b", re.I)
TR_GENDER_WORDS = re.compile(r"\b(kadın|erkek|bayan|bay|kız\w*|oğl\w*|anne\w*|baba\w*|eş\w*|karı\w*|koca\w*)\b", re.I)


def git_jsonl(rev: str, path: str) -> list[dict]:
    raw = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, check=True).stdout
    return [json.loads(line) for line in raw.decode("utf-8").split("\n") if line.strip()]


def numbers(text: str) -> set[str]:
    return {n.replace(".", "").replace(",", "") for n in NUM_RE.findall(text or "")}


def longest_loop(text: str) -> tuple[int, str]:
    words, best = text.split(), (1, "")
    for n in range(1, 5):
        for i in range(len(words) - n + 1):
            gram, k = words[i:i + n], 1
            while words[i + k * n:i + (k + 1) * n] == gram:
                k += 1
            if k > best[0]:
                best = (k, " ".join(gram))
    return best


def flags_for(src, src_lang, tgt_lang, en, piv, dire):
    out = []
    lp_piv, lp_en, lp_dir = longest_loop(piv), longest_loop(en), longest_loop(dire)
    if lp_piv[0] >= 4 or lp_en[0] >= 4:
        step = 1 if lp_en[0] >= 4 else 2
        out.append(("loop", step, f"'{(lp_en if step == 1 else lp_piv)[1]}' ×{(lp_en if step == 1 else lp_piv)[0]}"
                    + (f"; direct'te de döngü ×{lp_dir[0]}" if lp_dir[0] >= 4 else "")))
    if dire and len(piv) < 0.6 * len(dire) and lp_dir[0] < 4:
        step = 2 if len(en) >= 0.7 * len(src) else 1
        out.append(("omission", step, f"pivot {len(piv)} / direct {len(dire)} karakter; ara/kaynak {len(en) / max(len(src), 1):.2f}"))
    if NEG[src_lang].search(src) and NEG[tgt_lang].search(dire) and not NEG[tgt_lang].search(piv):
        step = 1 if not NEG["eng_Latn"].search(en) else 2
        out.append(("negation", step, "kaynakta ve direct'te olumsuzluk var, pivotta yok"))
    lost = sorted(n for n in numbers(src) if n in numbers(dire) and n not in numbers(piv))
    if lost:
        step = 1 if any(n not in numbers(en) for n in lost) else 2
        out.append(("number", step, f"pivotta eksik sayı: {', '.join(lost)}"))
    if src_lang == "tur_Latn" and GENDERED_EN.search(en) and not TR_GENDER_WORDS.search(src):
        out.append(("pronoun", 1, f"ara metinde cinsiyetli zamir: {', '.join(sorted({m.lower() for m in GENDERED_EN.findall(en)}))}"))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rev", default="5b8eadc", help="koşu dosyalarının okunacağı commit (kisi1-runs)")
    ap.add_argument("--out", required=True, help="CSV çıktı yolu (yalnızca aday satırlar)")
    ap.add_argument("--delta", type=float, default=-15.0, help="Δ chrF++ eşiği (pivot − direct)")
    args = ap.parse_args(argv)
    sys.stderr.reconfigure(encoding="utf-8")

    from sacrebleu.metrics import CHRF
    chrf = CHRF(word_order=2)
    fields = ["set", "direction", "example_id", "delta_chrf", "chrf_direct", "chrf_pivot", "flags", "steps",
              "notes", "source_text", "reference", "direct", "pivot_en_text", "pivot"]
    rows, total, asym = [], 0, {}
    for s in SETS:
        for d in DIRS:
            src_lang, tgt_lang = d.split("-")
            inp = {r["example_id"]: r["source_text"] for r in git_jsonl(args.rev, f"data/frozen/{s}/{d}.input.jsonl")}
            ref = {r["example_id"]: r["target_text"] for r in git_jsonl(args.rev, f"data/frozen/{s}/{d}.ref.jsonl")}
            dire = {r["example_id"]: r["prediction_text"] for r in git_jsonl(args.rev, f"runs/direct/{s}_{d}.jsonl")}
            piv = git_jsonl(args.rev, f"runs/pivot/{s}_{d}.jsonl")
            # Simetrik kısalık sayımı (iki çıktıda da döngü yokken): pivot < 0.6 × direct ve tersi
            no_loop = [r for r in piv if longest_loop(r["prediction_text"])[0] < 4 and longest_loop(dire[r["example_id"]])[0] < 4]
            p_short = [r for r in no_loop if len(r["prediction_text"]) < 0.6 * len(dire[r["example_id"]])]
            asym[f"{s} {d}"] = (len(piv), len(p_short),
                                sum(len(r["pivot_en_text"]) >= 0.7 * len(inp[r["example_id"]]) for r in p_short),
                                sum(len(dire[r["example_id"]]) < 0.6 * len(r["prediction_text"]) for r in no_loop))
            for r in piv:
                total += 1
                eid = r["example_id"]
                cd = chrf.sentence_score(dire[eid], [ref[eid]]).score
                cp = chrf.sentence_score(r["prediction_text"], [ref[eid]]).score
                fl = flags_for(inp[eid], src_lang, tgt_lang, r["pivot_en_text"], r["prediction_text"], dire[eid])
                if cp - cd <= args.delta or fl:
                    rows.append({"set": s, "direction": d, "example_id": eid, "delta_chrf": round(cp - cd, 1),
                                 "chrf_direct": round(cd, 1), "chrf_pivot": round(cp, 1),
                                 "flags": ";".join(f[0] for f in fl), "steps": ";".join(str(f[1]) for f in fl),
                                 "notes": " | ".join(f[2] for f in fl), "source_text": inp[eid], "reference": ref[eid],
                                 "direct": dire[eid], "pivot_en_text": r["pivot_en_text"], "pivot": r["prediction_text"]})
    rows.sort(key=lambda x: (x["delta_chrf"], x["set"], x["direction"], x["example_id"]))
    with open(args.out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    counts = {}
    for r in rows:
        for f in (r["flags"].split(";") if r["flags"] else ["delta"]):
            counts[f] = counts.get(f, 0) + 1
    for k, (n, ps, ps2, ds) in asym.items():
        print(f"[kısalık] {k} (n={n}): pivot<0.6×direct {ps} (ara metin tam: {ps2}) | direct<0.6×pivot {ds}", file=sys.stderr)
    print(f"[select] {total} satır tarandı, {len(rows)} aday -> {args.out}; bayraklar: {counts}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
