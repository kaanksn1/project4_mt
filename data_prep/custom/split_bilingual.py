#!/usr/bin/env python3
"""İki dilli (Almanca + Türkçe aynı dosyada) bir PDF'i iki ayrı .txt dosyasına ayırır.

Neden: DRK "Fair für alle" gibi broşürler iki dili aynı baskıda, yan yana
veriyor. align_docs.py her dil için ayrı dosya bekliyor. Bu betik metni satır
satır okur, her satırın dilini basit işaretlerle (Türkçeye özgü harfler,
sık kelimeler) belirler ve satırları sırasını koruyarak iki dosyaya yazar.

- İki dilin işaretlerini birlikte taşıyan satırlar (iki sütunun karıştığı
  satırlar) atılır ve sayılır.
- İşareti olmayan kısa satırlar bir önceki satırın diline eklenir
  (satır kaydırmasıyla bölünmüş cümle devamı).
- Dil değiştiğinde boş satır bırakılır; align_docs.py paragrafları buna göre ayırır.

Kullanım:
  python data_prep/custom/split_bilingual.py data/raw/custom/drk_fair1_de-tr.pdf \
      --de data/raw/custom/drk_fair1_de.txt --tr data/raw/custom/drk_fair1_tr.txt
"""
from __future__ import annotations

import argparse
import re
import sys

TR_CHARS = set("ğĞıİşŞ")
DE_CHARS = set("äÄß")
TR_WORDS = {
    "ve", "bir", "bu", "için", "ile", "olarak", "veya", "değil", "da", "de", "ki",
    "çocuk", "parası", "eğer", "daha", "olan", "gibi", "ancak", "sonra", "kadar",
    "mı", "mi", "mu", "mü", "ben", "siz", "sizin", "benim", "ise", "hakkında",
    "yardımı", "başvuru", "olmak", "üzere", "tarafından", "göre", "bilgi",
}
DE_WORDS = {
    "der", "die", "das", "und", "ist", "nicht", "für", "mit", "von", "zu", "den",
    "dem", "sie", "ich", "ein", "eine", "einen", "auf", "auch", "wenn", "oder",
    "bei", "wird", "werden", "kann", "können", "nach", "über", "sind", "es", "im",
    "zum", "zur", "aus", "als", "wie", "mein", "meine", "habe", "haben", "kindergeld",
}
WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)


def score(line: str) -> tuple[int, int]:
    words = [w.lower() for w in WORD_RE.findall(line)]
    tr = sum(1 for ch in line if ch in TR_CHARS) * 2 + sum(1 for w in words if w in TR_WORDS)
    de = sum(1 for ch in line if ch in DE_CHARS) * 2 + sum(1 for w in words if w in DE_WORDS)
    return tr, de


def classify(line: str) -> str | None:
    """'tr', 'de', 'mixed' ya da None (karar verilemedi)."""
    tr, de = score(line)
    if tr == 0 and de == 0:
        return None
    if tr >= 2 and de >= 2 and min(tr, de) * 2 >= max(tr, de):
        return "mixed"
    if tr > de:
        return "tr"
    if de > tr:
        return "de"
    return None


def extract_lines(path: str) -> list[str]:
    from pypdf import PdfReader

    reader = PdfReader(path)
    if reader.is_encrypted:
        reader.decrypt("")
    lines: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        lines.extend(text.splitlines())
        lines.append("")  # sayfa sonu
    return lines


def split(lines: list[str]):
    out = {"de": [], "tr": []}
    stats = {"de": 0, "tr": 0, "mixed": 0, "unknown_dropped": 0, "continued": 0}
    current = None
    for raw in lines:
        line = raw.strip()
        if not line:
            for lang in out:
                if out[lang] and out[lang][-1] != "":
                    out[lang].append("")
            continue
        lang = classify(line)
        if lang == "mixed":
            stats["mixed"] += 1
            current = None
            continue
        if lang is None:
            if current is None:
                stats["unknown_dropped"] += 1
                continue
            lang = current
            stats["continued"] += 1
        else:
            stats[lang] += 1
        if lang != current:
            other = "tr" if lang == "de" else "de"
            if out[other] and out[other][-1] != "":
                out[other].append("")
        out[lang].append(line)
        current = lang
    return out, stats


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İki dilli PDF'i DE ve TR metinlerine ayırır")
    ap.add_argument("pdf")
    ap.add_argument("--de", required=True, help="Almanca çıktı .txt")
    ap.add_argument("--tr", required=True, help="Türkçe çıktı .txt")
    args = ap.parse_args(argv)

    out, stats = split(extract_lines(args.pdf))
    for lang, path in (("de", args.de), ("tr", args.tr)):
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out[lang]).strip() + "\n")
    print(
        f"[split_bilingual] DE satır {stats['de']} | TR satır {stats['tr']} | "
        f"devam satırı {stats['continued']} | karışık (atıldı) {stats['mixed']} | "
        f"belirsiz (atıldı) {stats['unknown_dropped']}"
    )
    if stats["de"] == 0 or stats["tr"] == 0:
        print("[UYARI] Dillerden biri boş çıktı; bu belge iki dilli olmayabilir.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
