#!/usr/bin/env python3
"""Dondurulmuş kendi seti için son temizlik (model çıktısı görülmeden, 10 Aralık).

1. PDF satır sonu tireleri: Türkçe metinde iki küçük harf arasında kalan tire
   ("Alman-ya", "ola-rak", "gönderebi-lirim") kaldırılır. URL içeren
   sözcüklere ("/", "www", ".html", ".de") dokunulmaz. Almanca tarafa
   dokunulmaz (Almanca metinde bu kalıp yalnızca URL'lerde var).
2. Başa yapışmış URL ve başlık artıkları: STRIP_PREFIX'teki kimliklerde, belirtilen
   dildeki metnin başındaki tam dize silinir (dize metinde yoksa betik durur).
3. Baş kısmı kopuk cümleler: EXCLUDE'daki kimlikler iki yönden de çıkarılır
   (kimlikler yeniden numaralanmaz). Eksik kısım PDF'e bakılmadan güvenle
   tamamlanamadığı için düzeltilmez, çıkarılır.

Değişiklikler data/frozen/custom/cleaning_report.md dosyasına yazılır; README'deki
satır sayıları ve SHA-256 değerleri güncellenir.

Kullanım (repo kökünden):  python data_prep/custom/clean_frozen.py
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

DIRECTIONS = ("deu_Latn-tur_Latn", "tur_Latn-deu_Latn")
LOWER = "a-zçğıöşüâîû"
HYPHEN_RE = re.compile(rf"(?<=[{LOWER}])-(?=[{LOWER}])")
URLISH = ("/", "www", ".html", ".de", "http", "@")
EXCLUDE = {
    "custom-0056": "Almanca metin kesik: sorunun baş kısmı eksik ('Bildung und Teilhabe beantragen?')",
    "custom-0094": "Türkçe metin cümle ortasından başlıyor ('makamları, ...'); Almancadaki 'Vorsicht: Manche "
                   "Ausländerbehörden' karşılığı eksik",
    "custom-0266": "Türkçe metnin öznesi eksik ('sağlık konularındaki ...'); Almancadaki 'Das Kommunale "
                   "Integrationszentrum' karşılığı yok",
}
STRIP_PREFIX = {  # kimlik: (dil, metnin başından silinecek tam dize)
    "custom-0004": ("deu", "themen/familie/familienleistungen/kindergeld "),
    "custom-0256": ("deu", "kinder-und-jugendgesundheit/ beratungsstelle-fruehe-hilfen.html "),
    "custom-0084": ("tur", "https://www.bmwsb.bund.de/DE/ wohnen/wohngeld/wohngeld-plus /wohngeld-plus_node "
                           "Konut yardımı hakkında bilgi "),
    "custom-0112": ("tur", "Arbeitsrecht/Mindestlohn/uebersetzungenmindestlohn-broschuere.html "
                           "Asgari ücret hakkında bilgi "),
    "custom-0192": ("tur", "https://www.stadt-muenster.de/gesundheit/wegweiser.html "),
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def dehyphenate(text: str) -> tuple[str, list[str]]:
    """Türkçe metindeki satır sonu tirelerini kaldırır; URL'lere dokunmaz."""
    changed = []

    def fix(token: str) -> str:
        if any(u in token for u in URLISH) or not HYPHEN_RE.search(token):
            return token
        new = HYPHEN_RE.sub("", token)
        changed.append(f"{token} → {new}")
        return new

    return " ".join(fix(t) for t in text.split(" ")), changed


def main() -> int:
    root = Path(".").resolve()
    frozen = root / "data" / "frozen" / "custom"
    report = ["# Kendi set — son temizlik raporu", "",
              "Model çıktısı görülmeden yapıldı. Kural: `data_prep/custom/clean_frozen.py`.", ""]
    for d in DIRECTIONS:
        src_lang, tgt_lang = d.split("-")
        tr_field = "target_text" if tgt_lang == "tur_Latn" else "source_text"
        field_of = {"tur": tr_field, "deu": "source_text" if tr_field == "target_text" else "target_text"}
        full = frozen / f"custom_{d}.jsonl"
        rows = read_jsonl(full)
        kept, changes = [], []
        for r in rows:
            if r["example_id"] in EXCLUDE:
                continue
            ch = []
            if r["example_id"] in STRIP_PREFIX:
                lang, prefix = STRIP_PREFIX[r["example_id"]]
                f = field_of[lang]
                if not r[f].startswith(prefix):
                    raise SystemExit(f"{r['example_id']}: beklenen artık bulunamadı ({f})")
                r[f] = r[f][len(prefix):]
                ch.append(f"{lang}: baştaki artık silindi ('{prefix.strip()[:40]}…')")
            r[tr_field], hy = dehyphenate(r[tr_field])
            ch += hy
            if ch:
                changes.append((r["example_id"], ch))
            kept.append(r)
        write_jsonl(full, kept)
        write_jsonl(frozen / f"{d}.input.jsonl", [{"example_id": r["example_id"], "source_text": r["source_text"]}
                                                  for r in kept])
        write_jsonl(frozen / f"{d}.ref.jsonl", [{"example_id": r["example_id"], "target_text": r["target_text"]}
                                                for r in kept])
        report += [f"## {d} ({len(rows)} → {len(kept)} çift; Türkçe alan: `{tr_field}`)", "",
                   "| example_id | Değişiklik |", "|---|---|"]
        report += [f"| {eid} | {'; '.join(ch)} |" for eid, ch in changes]
        report.append("")
    report += ["## Çıkarılan çiftler", "", "| example_id | Neden |", "|---|---|"]
    report += [f"| {k} | {v} |" for k, v in EXCLUDE.items()]
    (frozen / "cleaning_report.md").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")

    # README: belge başına sayılar, satır sayıları ve SHA-256 değerleri
    readme = frozen / "README.md"
    text = readme.read_text(encoding="utf-8")
    groups = Counter(r["group_id"] for r in read_jsonl(frozen / f"custom_{DIRECTIONS[0]}.jsonl"))
    for g, n in groups.items():
        text = re.sub(rf"(\| `{re.escape(g)}` \| )\d+( \|)", rf"\g<1>{n}\g<2>", text)
    text = re.sub(r"(\| \*\*Toplam\*\* \| \*\*)\d+(\*\* \|)", rf"\g<1>{sum(groups.values())}\g<2>", text)

    def row(m):
        path = root / m.group(1)
        n = sum(1 for line in path.read_text(encoding="utf-8").split("\n") if line.strip()) if m.group(2) else ""
        return f"| `{m.group(1)}` | {n} | `{sha256_file(path)}` |"

    text = re.sub(r"\| `(data/frozen/custom/[^`]+)` \| (\d*) \| `[0-9a-f]{64}` \|", row, text)
    note = ("\n## Son temizlik (10 Aralık, model çıktısından önce)\n\n"
            "PDF satır sonu tireleri Türkçe metinden kaldırıldı, başa yapışmış URL/başlık artıkları "
            f"silindi ({len(STRIP_PREFIX)} çift), baş kısmı kopuk {len(EXCLUDE)} çift çıkarıldı; "
            "ayrıntı `cleaning_report.md`, kural `data_prep/custom/clean_frozen.py`.\n")
    if "## Son temizlik" not in text:
        text = text.rstrip("\n") + "\n" + note
    readme.write_text(text, encoding="utf-8", newline="\n")
    print(f"[clean_frozen] {sum(groups.values())} çift; rapor: {(frozen / 'cleaning_report.md').relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
