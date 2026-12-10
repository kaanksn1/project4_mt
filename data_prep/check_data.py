#!/usr/bin/env python3
"""Kişi 2 — paralel veri kayıt kontrolleri (TASLAK).

Yalnızca standart kütüphane kullanır. Girdi: JSONL, her satır bir kayıt
(example_id, source_text, target_text, split, isteğe bağlı group_id veya
document_id). Çıktı: Markdown rapor. Çıkış kodu: herhangi bir DURDUR
bulgusu varsa 1, yoksa 0.

Sonuç düzeyleri:
  GEÇER   — kontrol sorun bulmadı.
  UYARI   — kayıt raporlanır. Train'de karantina adayıdır; validation/test
            kayıtları silinmez, yalnızca raporlanır.
  DURDUR  — veri yapısı bozuk; işleme devam edilmez, önce düzeltilir.

Eşikler TASLAKTIR. Gerçek veri geldiğinde train dağılımına göre sabitlenir.

Dil kodları NLLB dil-yazı kodlarıdır (ör. tur_Latn, eng_Latn, kmr_Latn) ve
açıkça verilmelidir; varsayılan yön yoktur. Normalizasyon kuralı koddan seçilir.

Kullanım:
  python data_prep/check_data.py data_prep/samples/sample_records.jsonl \
      --src-lang tur_Latn --tgt-lang eng_Latn \
      --report data_prep/reports/sample_records_check.md

  # Nihai değerlendirme dosyası (held-out test) için:
  python data_prep/check_data.py <dosya.jsonl> --src-lang <kod> --tgt-lang <kod> --final-eval
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import defaultdict

REQUIRED_FIELDS = ("example_id", "source_text", "target_text", "split")
GROUP_FIELDS = ("group_id", "document_id")
SPLIT_ORDER = ("train", "validation", "test")

PASS, WARN, STOP = "GEÇER", "UYARI", "DURDUR"
SEVERITY = {PASS: 0, WARN: 1, STOP: 2}

LENGTH_RATIO_MAX = 3.0  # taslak eşik: karakter uzunluğu oranı > 3 veya < 1/3
CONTROL_RE = re.compile(
    "[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f​-‏  ﻿]"
)
NUMBER_RE = re.compile(r"\d+")
NLLB_CODE_RE = re.compile(r"^[a-z]{3}_[A-Z][a-z]{3}$")

# Noktalı/noktasız i ayrımı olan Latin yazılı diller (NLLB kodları):
# I -> ı, İ -> i. str.lower() bu dillerde yanlış anahtar üretir.
DOTTED_I_LANGS = {"tur_Latn", "azj_Latn", "crh_Latn"}

# Kontrol kataloğu: kod -> (ne kontrol edilir, düzey, ne yapılır)
CHECKS = {
    "S01": ("Satır geçerli bir JSON nesnesi", STOP, "Dosya düzeltilir"),
    "S02": ("Zorunlu alanlar var ve metin (string)", STOP, "Dosya düzeltilir"),
    "S03": ("split değeri train / validation / test", STOP, "Eşleme kuralı düzeltilir"),
    "S04": ("example_id boş değil ve benzersiz", STOP, "Kimlik üretimi düzeltilir"),
    "F01": ("Dosyada en az bir geçerli kayıt var", STOP, "Boş veya tamamen bozuk dosya; kaynak dosya kontrol edilir"),
    "F02": ("Nihai değerlendirmede en az bir test kaydı var (--final-eval)", STOP, "Yanlış dosya veya split eşlemesi; düzeltilir"),
    "F03": ("Nihai değerlendirmede test kaynağı ve referansı dolu (--final-eval)", STOP, "Satır silinmez; kaynak veri düzeltilir veya ekipçe karar verilir"),
    "C01": ("Kaynak veya hedef boş", WARN, "Train: karantina; val/test: rapor"),
    "C02": ("Kontrol / görünmez karakter", WARN, "Temizlenir, sayısı raporlanır"),
    "C03": ("Kaynak ile hedef aynı (çevrilmemiş)", WARN, "Train: karantina; val/test: rapor"),
    "C04": ("Karakter uzunluğu oranı > 3 veya < 1/3", WARN, "Hizasızlık şüphesi, elle bakılır"),
    "C05": ("Kaynak ve hedefteki sayılar farklı", WARN, "Hizasızlık şüphesi, elle bakılır"),
    "C06": ("Aynı bölümde tekrar eden çift (birebir veya normalize)", WARN, "Train: tekilleştirme kararı raporlanır"),
    "C07": ("Aynı kaynak, farklı hedef (aynı bölüm)", WARN, "Silinmez; çoklu referans adayı, Kişi 5'e bildirilir"),
    "C08": ("Bölümler arası örtüşme (kaynak/çift, birebir/normalize)", WARN, "Resmî bölüm: silinmez, raporlanır. Kendi bölmemiz: DURDUR"),
    "C09": ("Aynı grup/belge farklı bölümlerde", WARN, "Resmî bölüm: raporlanır. Kendi bölmemiz: DURDUR"),
}


def validate_lang(code: str) -> str:
    """NLLB dil-yazı kodunu doğrular (ör. tur_Latn). Kısa kodları (tr, en)
    reddeder; böylece normalizasyon kuralı sessizce yanlış seçilmez."""
    if not isinstance(code, str) or not NLLB_CODE_RE.match(code):
        raise ValueError(
            f"geçersiz dil kodu {code!r}: NLLB dil-yazı kodu bekleniyor (ör. tur_Latn, eng_Latn)"
        )
    return code


def lower_for_lang(text: str, lang: str) -> str:
    """Dile duyarlı küçük harf. Türkçede str.lower() yanlış sonuç verir:
    'İ'.lower() -> 'i̇' (i + U+0307), 'I'.lower() -> 'i' (doğrusu 'ı')."""
    if lang in DOTTED_I_LANGS:
        text = text.replace("I", "ı").replace("İ", "i")
    return text.lower()


def normalize(text: str, lang: str) -> str:
    """Karşılaştırma anahtarı: NFC + dile duyarlı küçük harf + noktalama
    yerine boşluk + boşlukları tekleştirme. Ham metni değiştirmez."""
    text = unicodedata.normalize("NFC", text)
    text = lower_for_lang(text, lang)
    text = "".join(" " if unicodedata.category(ch).startswith("P") else ch for ch in text)
    return " ".join(text.split())


def numbers_in(text: str) -> list[int]:
    return sorted(int(n) for n in NUMBER_RE.findall(text))


def physical_lines(text: str) -> list[str]:
    """Metni yalnızca LF (ve CRLF) ile satırlara böler. str.splitlines()
    U+2028, U+2029, U+0085, form feed gibi karakterlerde de böler; bunlar
    geçerli bir JSON metin alanının içinde ham olarak bulunabilir."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [ln[:-1] if ln.endswith("\r") else ln for ln in lines]


def load_jsonl(raw: bytes):
    """(kayıtlar, dosya düzeyi bulgular) döndürür. Kayıt: (satır_no, dict)."""
    findings = []
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(("dosya", "S01", STOP, f"UTF-8 değil: {exc}"))
        return [], findings
    records = []
    for line_no, line in enumerate(physical_lines(text), start=1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            findings.append((f"satır {line_no}", "S01", STOP, f"JSON okunamadı: {exc.msg}"))
            continue
        if not isinstance(obj, dict):
            findings.append((f"satır {line_no}", "S01", STOP, "Satır bir JSON nesnesi değil"))
            continue
        records.append((line_no, obj))
    return records, findings


def check_records(records, src_lang, tgt_lang, own_splits=False, final_eval=False):
    """Kayıtları kontrol eder. Bulgu: (kimlik, kod, düzey, mesaj).

    src_lang / tgt_lang: NLLB kodları, zorunlu. final_eval=True ise dosya
    held-out değerlendirme dosyasıdır: test kaydı yoksa veya bir test
    kaydının kaynağı/referansı boşsa DURDUR verilir; satır çıkarılmaz."""
    validate_lang(src_lang)
    validate_lang(tgt_lang)
    findings = []
    if not records:
        findings.append(("dosya", "F01", STOP, "dosyada okunabilen hiç kayıt yok"))
    valid = []  # şema kontrollerini geçen kayıtlar
    id_lines = defaultdict(list)

    for line_no, rec in records:
        label = rec.get("example_id") if isinstance(rec.get("example_id"), str) and rec.get("example_id") else f"satır {line_no}"
        ok = True
        missing = [f for f in REQUIRED_FIELDS if f not in rec]
        wrong_type = [f for f in REQUIRED_FIELDS if f in rec and not isinstance(rec[f], str)]
        wrong_type += [f for f in GROUP_FIELDS if rec.get(f) is not None and not isinstance(rec[f], str)]
        if missing or wrong_type:
            parts = []
            if missing:
                parts.append("eksik alan: " + ", ".join(missing))
            if wrong_type:
                parts.append("metin olmayan alan: " + ", ".join(wrong_type))
            findings.append((label, "S02", STOP, "; ".join(parts)))
            ok = False
        if isinstance(rec.get("split"), str) and rec["split"] not in SPLIT_ORDER:
            findings.append((label, "S03", STOP, f"geçersiz split: {rec['split']!r}"))
            ok = False
        eid = rec.get("example_id")
        if isinstance(eid, str):
            if not eid.strip():
                findings.append((label, "S04", STOP, "example_id boş"))
                ok = False
            else:
                id_lines[eid].append(line_no)
        if ok:
            valid.append(rec)

    for eid, lines in sorted(id_lines.items()):
        if len(lines) > 1:
            findings.append((eid, "S04", STOP, f"example_id tekrar ediyor (satırlar: {', '.join(map(str, lines))})"))
    duplicate_ids = {eid for eid, lines in id_lines.items() if len(lines) > 1}
    valid = [r for r in valid if r["example_id"] not in duplicate_ids]

    if final_eval and records and not any(r["split"] == "test" for r in valid):
        findings.append(("dosya", "F02", STOP, "nihai değerlendirme dosyasında geçerli test kaydı yok"))

    # Kayıt düzeyi kalite kontrolleri
    for rec in valid:
        eid, src, tgt = rec["example_id"], rec["source_text"], rec["target_text"]
        if not src.strip() or not tgt.strip():
            side = "kaynak" if not src.strip() else "hedef"
            if not src.strip() and not tgt.strip():
                side = "kaynak ve hedef"
            if final_eval and rec["split"] == "test":
                side = side.replace("hedef", "referans")
                findings.append((eid, "F03", STOP,
                                 f"resmî test kaydında {side} boş; kayıt silinmedi, puanlanamaz"))
            else:
                findings.append((eid, "C01", WARN, f"{side} boş"))
            continue
        if CONTROL_RE.search(src) or CONTROL_RE.search(tgt):
            findings.append((eid, "C02", WARN, "kontrol/görünmez karakter var"))
        if normalize(src, src_lang) == normalize(tgt, tgt_lang):
            findings.append((eid, "C03", WARN, "kaynak ve hedef aynı (çevrilmemiş olabilir)"))
        ratio = len(src.strip()) / len(tgt.strip())
        if ratio > LENGTH_RATIO_MAX or ratio < 1 / LENGTH_RATIO_MAX:
            findings.append((eid, "C04", WARN, f"uzunluk oranı {ratio:.2f} (kaynak {len(src.strip())} / hedef {len(tgt.strip())} karakter)"))
        if numbers_in(src) != numbers_in(tgt):
            findings.append((eid, "C05", WARN, f"sayılar farklı: kaynak {numbers_in(src)} / hedef {numbers_in(tgt)}"))

    # Bölüm içi tekrarlar
    nonempty = [r for r in valid if r["source_text"].strip() and r["target_text"].strip()]
    by_split = defaultdict(list)
    for rec in nonempty:
        by_split[rec["split"]].append(rec)
    for split in SPLIT_ORDER:
        seen_pair = {}
        seen_npair = {}
        seen_src = {}
        for rec in by_split[split]:
            eid = rec["example_id"]
            pair = (rec["source_text"], rec["target_text"])
            nsrc = normalize(rec["source_text"], src_lang)
            ntgt = normalize(rec["target_text"], tgt_lang)
            if pair in seen_pair:
                findings.append((eid, "C06", WARN, f"{seen_pair[pair]} ile birebir aynı çift"))
            elif (nsrc, ntgt) in seen_npair:
                findings.append((eid, "C06", WARN, f"{seen_npair[(nsrc, ntgt)]} ile normalize sonrası aynı çift (kopya)"))
            seen_pair.setdefault(pair, eid)
            seen_npair.setdefault((nsrc, ntgt), eid)
            if nsrc in seen_src:
                first_id, first_tgt = seen_src[nsrc]
                if first_tgt != ntgt:
                    findings.append((eid, "C07", WARN, f"{first_id} ile aynı kaynak, farklı hedef — Kişi 5'e bildir"))
            else:
                seen_src[nsrc] = (eid, ntgt)

    # Bölümler arası örtüşme ve grup sızıntısı
    leak_level = STOP if own_splits else WARN
    overlap_counts = {}
    for i, a in enumerate(SPLIT_ORDER):
        idx = {"src_exact": {}, "src_norm": {}, "pair_exact": {}, "pair_norm": {}}
        for rec in by_split[a]:
            keys = _keys(rec, src_lang, tgt_lang)
            for k, v in keys.items():
                idx[k].setdefault(v, rec["example_id"])
        for b in SPLIT_ORDER[i + 1:]:
            counts = {k: 0 for k in idx}
            for rec in by_split[b]:
                keys = _keys(rec, src_lang, tgt_lang)
                hits = {k: idx[k][v] for k, v in keys.items() if v in idx[k]}
                for k in hits:
                    counts[k] += 1
                if hits:
                    findings.append((rec["example_id"], "C08", leak_level, _overlap_message(a, hits)))
            overlap_counts[(a, b)] = counts

    groups = defaultdict(lambda: defaultdict(list))
    for rec in valid:
        for field in GROUP_FIELDS:
            gid = rec.get(field)
            if gid:
                groups[(field, gid)][rec["split"]].append(rec["example_id"])
    for (field, gid), splits in sorted(groups.items()):
        if len(splits) > 1:
            where = "; ".join(f"{s}: {', '.join(ids)}" for s, ids in sorted(splits.items(), key=lambda x: SPLIT_ORDER.index(x[0])))
            later = [ids for s, ids in sorted(splits.items(), key=lambda x: SPLIT_ORDER.index(x[0]))][1:]
            for ids in later:
                for eid in ids:
                    findings.append((eid, "C09", leak_level, f"{field}={gid} birden fazla bölümde ({where})"))

    return findings, valid, overlap_counts


def _keys(rec, src_lang, tgt_lang):
    nsrc = normalize(rec["source_text"], src_lang)
    ntgt = normalize(rec["target_text"], tgt_lang)
    return {
        "src_exact": rec["source_text"],
        "src_norm": nsrc,
        "pair_exact": (rec["source_text"], rec["target_text"]),
        "pair_norm": (nsrc, ntgt),
    }


def _overlap_message(split_a, hits):
    names = {"src_exact": "kaynak birebir", "src_norm": "kaynak normalize",
             "pair_exact": "çift birebir", "pair_norm": "çift normalize"}
    parts = [f"{names[k]} → {v}" for k, v in hits.items()]
    return f"{split_a} ile örtüşme: " + "; ".join(parts)


def render_report(path, raw, records, findings, valid, overlap_counts, args) -> str:
    lines = []
    lines.append("# Veri kontrol raporu (taslak)\n")
    lines.append(f"- Girdi: `{path}`")
    lines.append(f"- SHA-256: `{hashlib.sha256(raw).hexdigest()}`")
    lines.append(f"- Dil yönü: `{args.src_lang}` → `{args.tgt_lang}` (NLLB kodları)")
    lines.append(f"- Mod: {'nihai değerlendirme (--final-eval)' if getattr(args, 'final_eval', False) else 'hazırlık'}")
    lines.append(f"- Bölmeler: {'kendi bölmemiz (sızıntı = DURDUR)' if args.own_splits else 'resmî bölmeler (sızıntı = UYARI, silinmez)'}")
    n_lines = sum(1 for ln in physical_lines(raw.decode("utf-8", errors="replace")) if ln.strip())
    lines.append(f"- Dolu satır: {n_lines}; JSON olarak okunan: {len(records)}; şema kontrolünü geçen: {len(valid)}")
    stops = sum(1 for f in findings if f[2] == STOP)
    warns = sum(1 for f in findings if f[2] == WARN)
    lines.append(f"- Sonuç: **{'DURDUR' if stops else 'DEVAM'}** ({stops} DURDUR, {warns} UYARI bulgusu)\n")

    lines.append("## Kayıt bazında sonuç\n")
    lines.append("| example_id | split | Sonuç | Tetiklenen kontroller |")
    lines.append("|---|---|---|---|")
    per_id = defaultdict(list)
    for eid, code, level, _ in findings:
        per_id[eid].append((code, level))
    shown = set()
    for line_no, rec in records:
        eid = rec.get("example_id") if isinstance(rec.get("example_id"), str) and rec.get("example_id") else f"satır {line_no}"
        key = (eid, line_no)
        if key in shown:
            continue
        shown.add(key)
        hits = per_id.get(eid, [])
        worst = max((lvl for _, lvl in hits), key=SEVERITY.get, default=PASS)
        codes = ", ".join(sorted({c for c, _ in hits})) or "—"
        split = rec.get("split", "?") if isinstance(rec.get("split"), str) else "?"
        lines.append(f"| {eid} (satır {line_no}) | {split} | {worst} | {codes} |")
    for eid in sorted(e for e in per_id if e.startswith("satır") or e == "dosya"):
        if not any(e == eid for e, _ in shown):
            hits = per_id[eid]
            worst = max((lvl for _, lvl in hits), key=SEVERITY.get)
            lines.append(f"| {eid} | ? | {worst} | {', '.join(sorted({c for c, _ in hits}))} |")

    lines.append("\n## Bulgular\n")
    if findings:
        lines.append("| example_id | Kod | Düzey | Açıklama |")
        lines.append("|---|---|---|---|")
        for eid, code, level, msg in sorted(findings, key=lambda f: (-SEVERITY[f[2]], f[1], f[0])):
            lines.append(f"| {eid} | {code} | {level} | {msg} |")
    else:
        lines.append("Bulgu yok.")

    lines.append("\n## Bölüm başına kayıt sayısı (şemayı geçenler)\n")
    lines.append("| Bölüm | Kayıt | Boş çift (C01/F03) |")
    lines.append("|---|---|---|")
    empty_ids = {f[0] for f in findings if f[1] in ("C01", "F03")}
    for split in SPLIT_ORDER:
        recs = [r for r in valid if r["split"] == split]
        lines.append(f"| {split} | {len(recs)} | {sum(1 for r in recs if r['example_id'] in empty_ids)} |")

    lines.append("\n## Bölümler arası örtüşme (sonraki bölümdeki kayıt sayısı)\n")
    lines.append("| Bölümler | Kaynak birebir | Kaynak normalize | Çift birebir | Çift normalize |")
    lines.append("|---|---|---|---|---|")
    for (a, b), c in overlap_counts.items():
        lines.append(f"| {a} ∩ {b} | {c['src_exact']} | {c['src_norm']} | {c['pair_exact']} | {c['pair_norm']} |")
    lines.append("\nNormalize kuralı: NFC → dile duyarlı küçük harf (" + ", ".join(sorted(DOTTED_I_LANGS))
                 + ": I→ı, İ→i; diğerleri str.lower) → noktalama yerine boşluk → boşlukları tekleştirme.")

    lines.append("\n## Kontrol kataloğu\n")
    lines.append("| Kod | Kontrol | Düzey | Ne yapılır |")
    lines.append("|---|---|---|---|")
    for code, (desc, level, action) in CHECKS.items():
        lines.append(f"| {code} | {desc} | {level} | {action} |")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Paralel veri kayıt kontrolleri (taslak)")
    ap.add_argument("input", help="JSONL dosyası")
    ap.add_argument("--src-lang", required=True, help="Kaynak dilin NLLB kodu (ör. tur_Latn)")
    ap.add_argument("--tgt-lang", required=True, help="Hedef dilin NLLB kodu (ör. kmr_Latn)")
    ap.add_argument("--final-eval", action="store_true",
                    help="Held-out değerlendirme dosyası: test kaydı yoksa veya test kaynağı/referansı boşsa DURDUR")
    ap.add_argument("--own-splits", action="store_true",
                    help="Bölmeleri biz ürettiysek bölümler arası sızıntı DURDUR olur")
    ap.add_argument("--report", help="Markdown rapor yolu (verilmezse stdout)")
    args = ap.parse_args(argv)
    for opt, code in (("--src-lang", args.src_lang), ("--tgt-lang", args.tgt_lang)):
        try:
            validate_lang(code)
        except ValueError as exc:
            ap.error(f"{opt}: {exc}")
    if args.src_lang == args.tgt_lang:
        ap.error("--src-lang ve --tgt-lang aynı olamaz")

    with open(args.input, "rb") as fh:
        raw = fh.read()
    records, file_findings = load_jsonl(raw)
    findings, valid, overlap = check_records(records, args.src_lang, args.tgt_lang,
                                             args.own_splits, args.final_eval)
    findings = file_findings + findings
    report = render_report(args.input, raw, records, findings, valid, overlap, args)
    if args.report:
        with open(args.report, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(report)
    else:
        sys.stdout.write(report)
    stops = sum(1 for f in findings if f[2] == STOP)
    warns = sum(1 for f in findings if f[2] == WARN)
    print(f"[check_data] {len(records)} JSON kayıt | {stops} DURDUR | {warns} UYARI", file=sys.stderr)
    return 1 if stops else 0


if __name__ == "__main__":
    sys.exit(main())
