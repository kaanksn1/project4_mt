"""Kişi 3 — resmî çıktılarda tekrar döngüsü taraması.

Koşu kaydındaki `truncated` listesi yalnızca max_new_tokens sınırına çarpan
çıktıları yakalar. Model bir kelimeyi döngüye sokup sınırdan önce EOS üretirse
bu çıktı orada görünmez. Bu betik bütün çıktılarda ardışık tekrar eden 1–4
kelimelik öbekleri arar ve sonucu `truncated` listeleriyle yan yana yazar.

Yalnızca kayıtlı çıktıları okur; model çalıştırmaz, hiçbir dosyayı değiştirmez.

Kullanım (repo kökünden, runs/ klasörü kisi1-runs dalından gelir):
  python analysis/kisi3/repetition_check.py --runs runs --min-repeats 4
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROUTES = ("direct", "pivot")
FILES = ("flores_deu_Latn-tur_Latn", "flores_tur_Latn-deu_Latn",
         "custom_deu_Latn-tur_Latn", "custom_tur_Latn-deu_Latn")
FIELDS = ("pivot_en_text", "prediction_text")


def longest_repeat(text: str, max_n: int = 4) -> tuple[int, str]:
    """En uzun ardışık tekrar: (tekrar sayısı, tekrar eden öbek). Boşluğa göre bölünür."""
    words = text.split()
    best = (1 if words else 0, words[0] if words else "")
    for n in range(1, max_n + 1):
        for start in range(len(words) - n + 1):
            gram = words[start:start + n]
            count, pos = 1, start + n
            while words[pos:pos + n] == gram:
                count, pos = count + 1, pos + n
            if count > best[0]:
                best = (count, " ".join(gram))
    return best


def read_jsonl(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh.read().split("\n") if line.strip()]


def truncated_ids(run: dict) -> list[str]:
    cut = run.get("truncated") or []
    if isinstance(cut, dict):  # pivot: adım adım
        return sorted({eid for ids in cut.values() for eid in ids})
    return list(cut)


def scan(runs_dir: str, min_repeats: int) -> list[dict]:
    found = []
    for route in ROUTES:
        for name in FILES:
            path = os.path.join(runs_dir, route, name + ".jsonl")
            with open(os.path.join(runs_dir, route, name + ".run.json"), encoding="utf-8") as fh:
                cut = set(truncated_ids(json.load(fh)))
            for row in read_jsonl(path):
                for field in FIELDS:
                    if field not in row:
                        continue
                    count, gram = longest_repeat(row[field])
                    if count >= min_repeats:
                        found.append({"route": route, "file": name, "example_id": row["example_id"],
                                      "field": field, "repeats": count, "ngram": gram,
                                      "words": len(row[field].split()),
                                      "in_truncated": row["example_id"] in cut})
            for eid in sorted(cut):
                if not any(f["example_id"] == eid and f["file"] == name and f["route"] == route for f in found):
                    found.append({"route": route, "file": name, "example_id": eid, "field": None,
                                  "repeats": None, "ngram": None, "words": None, "in_truncated": True})
    return found


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--min-repeats", type=int, default=4)
    args = ap.parse_args(argv)
    found = scan(args.runs, args.min_repeats)
    print("| route | file | example_id | field | repeats | n-gram | words | in `truncated` |")
    print("|---|---|---|---|---:|---|---:|---|")
    for f in found:
        print(f"| {f['route']} | {f['file']} | {f['example_id']} | {f['field']} | {f['repeats']} | "
              f"{f['ngram']} | {f['words']} | {'yes' if f['in_truncated'] else 'no'} |")
    print(f"\n{len(found)} row(s); threshold: an n-gram (n = 1–4) repeated at least "
          f"{args.min_repeats} times in a row.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
