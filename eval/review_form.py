#!/usr/bin/env python3
"""Kişi 5 — konseyin karar veremediği maddeler için kör iki dilli inceleme formu.

  make     agg_{set}/review_queue.csv içinden konsey kararı 'review' olan ve
           insanın ilk formda oylamadığı maddelerden, her set × yön için seed'li
           N tanesini seçer. A/B ataması dengelidir. Google Forms betiğini ve
           gizli eşlemeyi yazar (eşleme form gönderilmeden commit edilir).
  collect  Google Forms yanıt CSV'sini rota etiketlerine çevirir ve özetler.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gform import APPS_SCRIPT, NOTES_HELP, NOTES_TITLE, read_responses, sha256_file  # noqa: E402
from human_form import (CHOICE_TO_LABEL, CHOICES, FormError, direction_title,  # noqa: E402
                        now_iso, read_jsonl)

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "eval" / "reports"
OUT = REPORTS / "human" / "review"
SETS = ("flores", "custom")
SET_TITLES = {"flores": "Genel cümleler", "custom": "Kamu hizmeti metinleri"}

DESCRIPTION = """Merhaba! Bu ikinci ve kısa form: 40 soru. Her soruda bir kaynak cümle ve iki makine çevirisi (A ve B) var. Kaynak cümlenin ANLAMINI hangi çevirinin daha doğru aktardığını seçin.

• A veya B: biri daha doğruysa (fark küçük olsa da)
• Berabere: ikisi de aynı derecede iyi ya da aynı derecede kötüyse
• Emin değilim: cümleyi tam anlayamadıysanız ya da karar veremediyseniz

Akıcılıktan önce anlama bakın: sayılar, olumsuzluk, kimin kime ne yaptığı, isimler.

Kurallar: cümleleri çeviri araçlarına veya yapay zekâ sohbet botlarına vermeyin. Tek bir kelime için sözlüğe bakabilirsiniz. Formu tek başınıza doldurun.

A ve B'nin hangi sistemden geldiği bilerek gizlenmiştir; sıra her soruda karışıktır."""


def by_id(path) -> dict:
    return {r["example_id"]: r for r in read_jsonl(path)}


def cmd_make(args) -> int:
    rated = {(r["direction"], r["example_id"]) for r in read_jsonl(REPORTS / "human" / "collected.jsonl")}
    pages, mapping, used, k = [], [], set(), 0
    for s in SETS:
        manifest = json.loads((ROOT / "eval" / "manifests" / f"{s}.json").read_text(encoding="utf-8"))
        with open(REPORTS / "judge" / f"agg_{s}" / "review_queue.csv", encoding="utf-8-sig", newline="") as fh:
            queue = [r for r in csv.DictReader(fh) if r["council"] == "review"]
        for d in manifest["directions"]:
            k += 1
            base = ROOT / "eval" / "manifests"
            src = by_id(base / d["input"])
            out = {route: by_id(base / d[route]) for route in ("direct", "pivot")}
            pool = sorted(r["example_id"] for r in queue
                          if r["direction"] == d["name"] and (d["name"], r["example_id"]) not in rated)
            rng = random.Random(f"{args.seed}:{s}:{d['name']}")
            rng.shuffle(pool)
            # aynı cümle iki yönde birden gösterilmez
            picked = [i for i in pool if i not in used][:args.n]
            if len(picked) < args.n:
                raise FormError(f"{s} {d['name']}: yeterli madde yok ({len(picked)})")
            used.update(picked)
            a_routes = ["direct", "pivot"] * (args.n // 2) + ["direct"] * (args.n % 2)
            rng.shuffle(a_routes)
            items = []
            for n, (eid, a) in enumerate(zip(picked, a_routes), start=1):
                b = "pivot" if a == "direct" else "direct"
                code = f"{k}-{n:02d}"
                text = {route: out[route][eid]["prediction_text"] for route in out}
                items.append({"title": f"{code}. Kaynak: {src[eid]['source_text']}",
                              "help": f"A)  {text[a]}\n\nB)  {text[b]}",
                              "choices": list(CHOICES), "required": True})
                mapping.append({"code": code, "set": s, "direction": d["name"], "example_id": eid,
                                "A": a, "B": b, "pool": len(pool)})
            pages.append({"title": f"Bölüm {k}: {SET_TITLES[s]}, {direction_title(d['name'])}",
                          "help": "Kaynak cümle soru başlığında, iki çeviri altında (A ve B).",
                          "items": items, "notes": True})
    OUT.mkdir(parents=True, exist_ok=True)
    spec = {"title": "Çeviri inceleme formu (ek, 40 soru)", "description": DESCRIPTION,
            "notes_title": NOTES_TITLE, "notes_help": NOTES_HELP, "pages": pages}
    script = OUT / "google_form.gs"
    script.write_text(APPS_SCRIPT.replace("__SPEC__", json.dumps(spec, ensure_ascii=True, indent=1)),
                      encoding="utf-8")
    meta = {"created_at": now_iso(), "seed": args.seed, "per_set_direction": args.n,
            "selection": "konsey=review, ilk insan formunda oylanmamış, seed'li rastgele",
            "apps_script_sha256": sha256_file(script), "items": mapping}
    (OUT / "mapping.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[review] {len(mapping)} soru -> {script}", file=sys.stderr)
    return 0


def cmd_collect(args) -> int:
    meta = json.loads((OUT / "mapping.json").read_text(encoding="utf-8"))
    choices, notes = read_responses(Path(args.responses), args.row)
    rows = []
    for m in meta["items"]:
        raw = choices.get(m["code"], "")
        if raw not in CHOICES:
            raise FormError(f"{m['code']}: karar yok ya da geçersiz: {raw!r}")
        label = CHOICE_TO_LABEL.get(raw) or m[raw]
        rows.append({k: m[k] for k in ("code", "set", "direction", "example_id")}
                    | {"raw_choice": raw, "label": label, "note": notes.get(m["code"], "")})
    (OUT / "collected.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                         encoding="utf-8")
    counts = Counter((r["set"], r["direction"], r["label"]) for r in rows)
    for s in SETS:
        for d in sorted({r["direction"] for r in rows}):
            print(s, d, {lab: counts[(s, d, lab)] for lab in ("direct", "pivot", "tie", "review")})
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Konsey 'review' maddeleri için kör inceleme formu")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--n", type=int, default=10, help="set × yön başına madde")
    m.add_argument("--seed", type=int, default=20261213)
    c = sub.add_parser("collect")
    c.add_argument("--responses", required=True)
    c.add_argument("--row", type=int, default=None)
    args = ap.parse_args(argv)
    try:
        return cmd_make(args) if args.cmd == "make" else cmd_collect(args)
    except FormError as e:
        print(f"[review] DURDUR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
