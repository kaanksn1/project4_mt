#!/usr/bin/env python3
"""Kişi 4 — token sınırı ve tekrar döngüsü vakalarının token sayıları (yalnızca okur).

Koşu dosyalarını ve koşu kayıtlarını `git show <rev>:<yol>` ile commit'ten okur (varsayılan
kisi1-runs@5b8eadc). Token sayıları, kayıtlı metnin NLLB tokenizer'ı (sabitlenmiş revision)
ile YENİDEN tokenize edilmesiyle bulunur. Bu yaklaşıktır: koşu kayıtları üretilen token id'lerini
saklamaz. Sayılan değer "metin token'ı"dır; dil etiketi ve </s> dahil değildir. Üretim tarafında
hedef dil etiketi de max_new_tokens bütçesinden bir token kullanır.

Kullanım:
  python reports/kisi4/token_counts.py --rev 5b8eadc
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

REVISION = "f8d333a098d19b4fd9a8b18f94170487ad3f821d"
CASES = [("flores", "deu_Latn-tur_Latn", "flores-devtest-0469"),
         ("custom", "deu_Latn-tur_Latn", "custom-0224"),
         ("custom", "deu_Latn-tur_Latn", "custom-0227")]


def git_text(rev: str, path: str) -> str:
    return subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, check=True).stdout.decode("utf-8")


def git_jsonl(rev: str, path: str) -> dict[str, dict]:
    rows = [json.loads(line) for line in git_text(rev, path).split("\n") if line.strip()]
    return {r["example_id"]: r for r in rows}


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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rev", default="5b8eadc")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")

    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(snapshot_download(
        "facebook/nllb-200-distilled-600M", revision=REVISION, allow_patterns=["*.json", "*.model"]))

    def ntok(text: str, lang: str) -> int:
        tok.src_lang = lang
        return len(tok(text)["input_ids"]) - 2  # [dil etiketi, ..., </s>] -> yalnızca metin

    print("## truncated alanları (koşu kayıtları)\n")
    for route in ("direct", "pivot"):
        for s in ("flores", "custom"):
            for d in ("deu_Latn-tur_Latn", "tur_Latn-deu_Latn"):
                rec = json.loads(git_text(args.rev, f"runs/{route}/{s}_{d}.run.json"))
                print(f"- {route} {s} {d}: max_new_tokens={rec['decoding'].get('max_new_tokens')} "
                      f"truncated={json.dumps(rec.get('truncated'), ensure_ascii=False)}")

    print("\n## Vakalar (metin token'ı, yeniden tokenize; döngü = en uzun ardışık tekrar)\n")
    print("| Kimlik | Kaynak | Direct | Pivot ara (EN) | Pivot son |")
    print("|---|---:|---|---|---|")
    for s, d, eid in CASES:
        src_lang, tgt_lang = d.split("-")
        src = git_jsonl(args.rev, f"data/frozen/{s}/{d}.input.jsonl")[eid]["source_text"]
        dire = git_jsonl(args.rev, f"runs/direct/{s}_{d}.jsonl")[eid]["prediction_text"]
        piv = git_jsonl(args.rev, f"runs/pivot/{s}_{d}.jsonl")[eid]

        def cell(text: str, lang: str) -> str:
            k, gram = longest_loop(text)
            return f"{ntok(text, lang)} tok" + (f", '{gram}' ×{k}" if k >= 4 else "")

        print(f"| `{eid}` | {ntok(src, src_lang)} tok | {cell(dire, tgt_lang)} | "
              f"{cell(piv['pivot_en_text'], 'eng_Latn')} | {cell(piv['prediction_text'], tgt_lang)} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
