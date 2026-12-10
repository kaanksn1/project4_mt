"""Kişi 4 — pivot çıktısında dil hatası teşhisi (sezgisel, bağımlılıksız).

Her kayıt için İngilizce ara metnin (adım 1 çıktısı) ve son metnin (adım 2
çıktısı) dilini tahmin eder. Hata varsa 1. adımda mı yoksa 2. adımda mı
başladığını raporlar.

Yöntem ve SINIRLARI:
- Yazı sistemi (Latin, Kiril, Arap, ...) Unicode karakter adlarından bulunur.
  Hedefin yazı sistemi tutmuyorsa bu güçlü bir hata işaretidir.
- Latin yazılı metinlerde yalnızca aşağıdaki STOPWORDS listesindeki dillerin
  (eng, tur, deu, fra, spa, ita, nld, por) sık sözcüklerine bakılır. Listede
  olmayan bir hedef dil için sonuç ya "hayır" (metin listedeki başka bir dile
  açıkça benziyor) ya da "belirsiz" olur, asla "evet" olmaz.
- Çok kısa metinlerde (ör. tek sözcük) karar genellikle "belirsiz"dir.
- Kod karışımı, özel adlar ve yakın diller (ör. nld/deu) yanlış tahmine yol
  açabilir. Bu araç elle incelemeyi yönlendirmek içindir; puan değildir.
- TODO: dil çifti seçilince hedef dilin sözcük listesi eklenmeli veya
  fastText lid.176 / GlotLID gibi bir dil tanıyıcı ekiple değerlendirilmeli.

Kullanım:
  python -m mt.diagnose --pivot-output runs/pivot/x.jsonl --tgt deu_Latn \
      [--input girdi.jsonl] [--report rapor.md]
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from collections import Counter

from mt.pivot import ID_FIELD, INTERMEDIATE_FIELD, PIVOT_LANG, PREDICTION_FIELD, SOURCE_FIELD, read_jsonl

YES, NO, UNSURE = "evet", "hayır", "belirsiz"

STOPWORDS = {
    "eng_Latn": "the a an of to and is are was were be been not no in on at for with this that it you "
                "he she we they will would do does did have has had from by there today".split(),
    "tur_Latn": "ve bir bu da de ile için değil mi ne çok daha gibi ama ben sen o biz siz onlar var "
                "yok olarak bugün ancak her şu ki diye".split(),
    "deu_Latn": "der die das und ist nicht ein eine zu den von mit sich des auf für im dem auch es "
                "sie wir ich heute wird kein keine nach".split(),
    "fra_Latn": "le la les et est pas un une de des du à en que qui pour dans ce il elle nous vous "
                "ne sur au aujourd".split(),
    "spa_Latn": "el la los las y es no un una de del que en por para con se su al hoy está lo "
                "nosotros".split(),
    "ita_Latn": "il lo la gli le e è non un una di del che in per con si al oggi sono della".split(),
    "nld_Latn": "de het een en is niet van in op te dat die met voor zijn er vandaag geen ook "
                "wordt".split(),
    "por_Latn": "o a os as e é não um uma de do da que em para com se no na hoje está".split(),
}
STOPWORDS = {k: set(v) for k, v in STOPWORDS.items()}

# NLLB yazı kodu -> Unicode karakter adındaki ilk sözcük(ler)
SCRIPTS = {
    "Latn": {"LATIN"}, "Cyrl": {"CYRILLIC"}, "Arab": {"ARABIC"}, "Grek": {"GREEK"},
    "Hebr": {"HEBREW"}, "Deva": {"DEVANAGARI"}, "Hang": {"HANGUL"}, "Thai": {"THAI"},
    "Geor": {"GEORGIAN"}, "Armn": {"ARMENIAN"}, "Ethi": {"ETHIOPIC"}, "Beng": {"BENGALI"},
    "Hans": {"CJK"}, "Hant": {"CJK"}, "Jpan": {"CJK", "HIRAGANA", "KATAKANA"},
}

WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)
MIN_TOKENS = 3        # bundan kısa metinde stopword kararı verilmez
MIN_SHARE = 0.15      # en iyi dilin stopword oranı en az bu kadar olmalı
MIN_MARGIN = 0.05     # ikinci dilden en az bu kadar önde olmalı


def dominant_script(text: str) -> str | None:
    counts = Counter()
    for ch in text:
        if ch.isalpha():
            name = unicodedata.name(ch, "")
            if name:
                counts[name.split()[0]] += 1
    return counts.most_common(1)[0][0] if counts else None


def guess_latin_lang(text: str) -> tuple[str | None, dict]:
    """(tahmin veya None, dil -> stopword oranı)."""
    tokens = [t.lower() for t in WORD_RE.findall(text)]
    if len(tokens) < MIN_TOKENS:
        return None, {}
    shares = {lang: sum(t in sw for t in tokens) / len(tokens) for lang, sw in STOPWORDS.items()}
    ranked = sorted(shares.items(), key=lambda kv: kv[1], reverse=True)
    (best, s1), (_, s2) = ranked[0], ranked[1]
    if s1 >= MIN_SHARE and s1 - s2 >= MIN_MARGIN:
        return best, shares
    return None, shares


def guess_lang(text: str) -> str:
    """Okunabilir tahmin: NLLB kodu, 'Latn?' (Latin ama dil belirsiz) veya yazı adı."""
    script = dominant_script(text)
    if script is None:
        return "metin yok"
    if script != "LATIN":
        return script.lower()
    lang, _ = guess_latin_lang(text)
    return lang or "Latn?"


def matches(text: str, expected: str) -> str:
    """Metin beklenen NLLB diline uyuyor mu: evet / hayır / belirsiz."""
    if not text.strip():
        return NO
    script = dominant_script(text)
    exp_script = expected.split("_", 1)[1] if "_" in expected else None
    if script is None:
        return NO
    if exp_script in SCRIPTS and script not in SCRIPTS[exp_script]:
        return NO
    if script != "LATIN":
        return UNSURE  # yazı sistemi tutuyor, dil ayrımı yapılmıyor
    lang, _ = guess_latin_lang(text)
    if lang is None:
        return UNSURE
    if lang == expected:
        return YES
    return NO


def _same(a: str, b: str) -> bool:
    return " ".join(a.casefold().split()) == " ".join(b.casefold().split())


def diagnose_row(row: dict, tgt: str, source: str | None = None) -> dict:
    inter, final = row.get(INTERMEDIATE_FIELD, ""), row.get(PREDICTION_FIELD, "")
    step1, step2 = matches(inter, PIVOT_LANG), matches(final, tgt)
    notes = []
    if source is not None and _same(source, inter):
        step1 = NO
        notes.append("ara metin kaynağın kopyası")
    if inter.strip() and _same(inter, final):
        step2 = NO
        notes.append("son metin ara metnin kopyası")
    if step1 == NO:
        verdict = "hata 1. adımda başladı (kaynak -> eng_Latn)"
    elif step2 == NO:
        verdict = "hata 2. adımda başladı (eng_Latn -> hedef)" + ("" if step1 == YES else "; ara metin belirsiz")
    elif step1 == YES and step2 == YES:
        verdict = "sorun görülmedi"
    else:
        verdict = "belirsiz — elle bakılmalı"
    return {
        ID_FIELD: row.get(ID_FIELD),
        "inter_guess": guess_lang(inter), "step1": step1,
        "final_guess": guess_lang(final), "step2": step2,
        "verdict": verdict, "notes": "; ".join(notes),
    }


def render(results: list[dict], tgt: str) -> str:
    lines = [
        "# Pivot dil teşhisi (sezgisel)\n",
        f"- Ara dil: `{PIVOT_LANG}`, hedef: `{tgt}`, kayıt: {len(results)}",
        "- Yöntem: yazı sistemi + sık sözcük oranı. Sınırlar için `mt/diagnose.py` başlığına bakın.\n",
        f"| {ID_FIELD} | ara tahmin | adım 1 uygun | son tahmin | adım 2 uygun | sonuç | not |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r[ID_FIELD]} | {r['inter_guess']} | {r['step1']} | {r['final_guess']} | "
                     f"{r['step2']} | {r['verdict']} | {r['notes'] or '—'} |")
    counts = Counter(r["verdict"] for r in results)
    lines.append("\n## Özet\n")
    for verdict, n in sorted(counts.items()):
        lines.append(f"- {verdict}: {n}")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pivot çıktısında dil hatası teşhisi (sezgisel)")
    ap.add_argument("--pivot-output", required=True)
    ap.add_argument("--tgt", required=True, help="Beklenen hedef NLLB kodu, ör. deu_Latn")
    ap.add_argument("--input", help="İsteğe bağlı: kaynak JSONL (ara metin kaynağın kopyası mı?)")
    ap.add_argument("--report", help="Markdown rapor yolu (verilmezse stdout)")
    args = ap.parse_args(argv)

    rows = [rec for _, rec in read_jsonl(args.pivot_output)]
    sources = {}
    if args.input:
        sources = {rec.get(ID_FIELD): rec.get(SOURCE_FIELD, "") for _, rec in read_jsonl(args.input)}
    results = [diagnose_row(r, args.tgt, sources.get(r.get(ID_FIELD))) for r in rows]
    report = render(results, args.tgt)
    if args.report:
        with open(args.report, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(report)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
