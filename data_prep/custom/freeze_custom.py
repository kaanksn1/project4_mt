#!/usr/bin/env python3
"""Kendi setimizi (DE<->TR Kamu Bilgilendirme Seti) data/frozen/custom/ altına dondurur.

FLORES ile aynı biçim:
  <yön>.input.jsonl  (example_id, source_text)       -> modele verilen tek girdi
  <yön>.ref.jsonl    (example_id, target_text)       -> yalnızca puanlamada
Ayrıca Kaan'ın README'sine göre:
  custom_<yön>.jsonl (tam kayıtlar), summary.md, manifest.csv kopyalanır.
Hepsinin SHA-256 değeri data/frozen/custom/README.md'ye yazılır.

Kullanım (repo kökünden):
  python data_prep/custom/freeze_custom.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

DIRECTIONS = ("deu_Latn-tur_Latn", "tur_Latn-deu_Latn")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def die(msg: str) -> None:
    print(f"[HATA] {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> int:
    root = Path(".").resolve()
    proc = root / "data" / "processed" / "custom"
    frozen = root / "data" / "frozen" / "custom"
    manifest = root / "data_prep" / "custom" / "manifest.csv"
    summary = proc / "summary.md"

    for p in [summary, manifest] + [proc / f"custom_{d}.jsonl" for d in DIRECTIONS]:
        if not p.exists():
            die(f"{p.relative_to(root)} bulunamadı. Önce align_docs.py çalıştırılmalı.")

    frozen.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    counts = {}
    ids_by_dir = {}
    for d in DIRECTIONS:
        rows = read_jsonl(proc / f"custom_{d}.jsonl")
        ids = [r["example_id"] for r in rows]
        if len(ids) != len(set(ids)):
            die(f"{d}: example_id tekrar ediyor.")
        if any(r.get("split") != "test" for r in rows):
            die(f"{d}: split=test olmayan kayıt var.")
        ids_by_dir[d] = ids
        counts[d] = len(rows)
        full = frozen / f"custom_{d}.jsonl"
        shutil.copyfile(proc / f"custom_{d}.jsonl", full)
        inp = frozen / f"{d}.input.jsonl"
        ref = frozen / f"{d}.ref.jsonl"
        write_jsonl(inp, [{"example_id": r["example_id"], "source_text": r["source_text"]} for r in rows])
        write_jsonl(ref, [{"example_id": r["example_id"], "target_text": r["target_text"]} for r in rows])
        written += [full, inp, ref]
    if set(ids_by_dir[DIRECTIONS[0]]) != set(ids_by_dir[DIRECTIONS[1]]):
        die("İki yönün example_id kümeleri farklı.")

    for src in (summary, manifest):
        dst = frozen / src.name
        shutil.copyfile(src, dst)
        written.append(dst)

    attrs = root / "data" / "frozen" / ".gitattributes"
    if not attrs.exists():
        attrs.write_text("*.jsonl -text\n*.csv -text\n*.md -text\n", encoding="utf-8", newline="\n")

    groups: dict[str, int] = {}
    for r in read_jsonl(proc / f"custom_{DIRECTIONS[0]}.jsonl"):
        groups[r.get("group_id", "?")] = groups.get(r.get("group_id", "?"), 0) + 1

    if any(g in groups for g in ("kg-merkblatt", "kiz-merkblatt")):
        FAMILIENKASSE_NOTE = (
            "- Familienkasse belgelerinde Türkçe sürüm daha eski baskıdır; tutarı değişen cümleler "
            "\"sayılar farklı\" filtresinde atıldı."
        )
    else:
        FAMILIENKASSE_NOTE = (
            "- Familienkasse broşürleri (Kindergeld, Kinderzuschlag) çıkarıldı: Almanca ve Türkçe "
            "sürümlerin aynı baskı olduğu doğrulanamadı (Türkçe sürüm daha eski baskı; Kaan'ın "
            "denemesinde tutarlar farklı çıktı). Ekip kararı, 10 Aralık."
        )
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# DE↔TR Kamu Bilgilendirme Seti — dondurulmuş test dosyaları",
        "",
        f"Dondurma zamanı (yerel): {now}. Bu dosyalar model çıktısı görülmeden üretildi; değiştirilmez.",
        "",
        "- Kaynak belgeler, URL'ler, yayıncılar ve baskılar: `manifest.csv`",
        "- Hizalama ayrıntıları (LaBSE, yalnızca 1-1, filtreler, ham dosya SHA-256): `summary.md`",
        "- Kimlik: `custom-NNNN`, iki yönde aynı. `group_id` = belge kimliği. `split` = test.",
        "- DRK ve Münster belgeleri iki dilli tek PDF'tir (aynı baskı); "
        "`data_prep/custom/split_bilingual.py` ile DE/TR .txt'ye bölünüp hizalandı.",
        FAMILIENKASSE_NOTE,
        "",
        "## Belge başına çift",
        "",
        "| group_id | Çift |",
        "|---|---|",
    ]
    lines += [f"| `{g}` | {n} |" for g, n in groups.items()]
    lines += [
        f"| **Toplam** | **{counts[DIRECTIONS[0]]}** |",
        "",
        "## Dosyalar",
        "",
        "| Dosya | Satır | SHA-256 |",
        "|---|---|---|",
    ]
    for p in written:
        n = sum(1 for _ in open(p, encoding="utf-8")) if p.suffix == ".jsonl" else ""
        lines.append(f"| `{p.relative_to(root).as_posix()}` | {n} | `{sha256_file(p)}` |")
    lines += [
        "",
        "`*.input.jsonl`: `example_id`, `source_text` (modele verilen tek girdi). "
        "`*.ref.jsonl`: `example_id`, `target_text` (yalnızca puanlamada).",
        "",
    ]
    readme = frozen / "README.md"
    readme.write_text("\n".join(lines), encoding="utf-8", newline="\n")

    for d in DIRECTIONS:
        print(f"[freeze_custom] {d}: {counts[d]} kayıt")
    print(f"[freeze_custom] {len(written)} dosya + README.md -> {frozen.relative_to(root).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
