#!/usr/bin/env python3
"""Kişi 5 — kör A/B formunun Google Forms sürümü.

İki alt komut:

  build    form.xlsx'i (mapping.json ile birlikte üretilmiş, eşlemesi commit
           edilmiş form) okur ve Google Forms'u kuran bir Apps Script dosyası
           yazar. Kodlar, A/B metinleri ve sıra form.xlsx ile birebir aynıdır;
           yalnızca sunum değişir. Kodlar mapping.json ile karşılaştırılır.
           Betiği script.google.com'da yapıştırıp bir kez çalıştırmak formu
           oluşturur; günlükte doldurma bağlantısı yazar.

  convert  Google Forms'un yanıt CSV'sini (Yanıtlar → CSV indir) okur ve
           kararları form.xlsx'in bir kopyasına yazar. Böylece doldurulmuş
           dosya mevcut toplama adımına (run_all.sh form-topla) aynen girer.

Kullanım:
  python eval/gform.py build --form eval/reports/human/form/form.xlsx \\
      --mapping eval/reports/human/form/mapping.json --out eval/reports/human/form/google_form.gs
  python eval/gform.py convert --responses yanitlar.csv \\
      --form eval/reports/human/form/form.xlsx --out eval/reports/human/form_doldurulmus.xlsx
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from human_form import CHOICES, HEADER, FormError, now_iso  # noqa: E402

ALIGN_HEADER = ["Kod", "Almanca", "Türkçe", "Aynı anlam?", "Not"]
ALIGN_CHOICES = ["Evet", "Kısmen", "Hayır"]
NOTES_TITLE = "Notlar (isteğe bağlı)"
CODE_RE = re.compile(r"^\s*([0-9]+-[0-9]{2}|custom-[0-9]{4})\s*\.")

DESCRIPTION = """Merhaba! Bu formda bir kaynak cümle ve onun iki makine çevirisi (A ve B) var. Her soruda kaynak cümlenin ANLAMINI hangi çevirinin daha doğru aktardığını seçin.

• A veya B: biri açıkça daha doğruysa
• Berabere: ikisi de aynı derecede iyi ya da aynı derecede kötüyse
• Emin değilim: cümleyi tam anlayamadıysanız ya da karar veremediyseniz (rahatça kullanın)

Akıcılıktan önce anlama bakın: sayılar, olumsuzluk, kimin kime ne yaptığı, isimler.

Kurallar: cümleleri çeviri araçlarına veya yapay zekâ sohbet botlarına vermeyin. Tek bir kelime için sözlüğe bakabilirsiniz. Formu tek başınıza doldurun.

A ve B'nin hangi sistemden geldiği bilerek gizlenmiştir; sıra her soruda karışıktır.

Yıldızlı (*) sorular zorunlu. Sondaki "isteğe bağlı" bölümler vaktiniz kalırsa; dilerseniz onları boş bırakıp gönderebilirsiniz. Gönderdikten sonra yanıtlarınızı düzenleyebilirsiniz."""

NOTES_HELP = "Bir gerekçe yazmak isterseniz soru koduyla yazın, her not ayrı satıra. Örnek:\n1-07: B'de olumsuzluk kaybolmuş"


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_form(path: Path):
    """form.xlsx → ([(yön başlığı, satırlar)], hizalama satırları)."""
    from openpyxl import load_workbook

    wb = load_workbook(path, read_only=True, data_only=True)
    sections, align = [], []
    try:
        for ws in wb.worksheets:
            rows = [list(r) for r in ws.iter_rows(values_only=True)]
            if not rows:
                continue
            head = [str(c).strip() if c is not None else "" for c in rows[0]]
            if head[:len(HEADER)] == HEADER:
                items = [{"code": str(r[0]).strip(), "required": str(r[1]).strip() == "evet",
                          "source": str(r[2]), "A": str(r[3]), "B": str(r[4])}
                         for r in rows[1:] if r and r[0] is not None and str(r[0]).strip()]
                title = ws.title.split(". ", 1)[-1]
                sections.append((title, items))
            elif head[:len(ALIGN_HEADER)] == ALIGN_HEADER:
                align = [{"code": str(r[0]).strip(), "de": str(r[1]), "tr": str(r[2])}
                         for r in rows[1:] if r and r[0] is not None and str(r[0]).strip()]
    finally:
        wb.close()
    if not sections:
        raise FormError(f"{path}: karşılaştırma sayfası bulunamadı")
    return sections, align


def check_against_mapping(sections, mapping) -> None:
    form_codes = [it["code"] for _, items in sections for it in items]
    map_codes = [it["code"] for items in mapping["directions"].values() for it in items]
    if form_codes != map_codes:
        raise FormError("form.xlsx kodları mapping.json ile uyuşmuyor; formu yeniden üretmeyin, eşlemeyi kontrol edin")
    req = {it["code"]: it["required"] for items in mapping["directions"].values() for it in items}
    for _, items in sections:
        for it in items:
            if it["required"] != req[it["code"]]:
                raise FormError(f"{it['code']}: zorunluluk form.xlsx ile mapping.json arasında farklı")


def build_spec(sections, align) -> dict:
    """Form sırası: zorunlu bölümler, hizalama, sonra isteğe bağlı bölümler."""
    def cmp_items(items):
        return [{"title": f"{it['code']}. Kaynak: {it['source']}",
                 "help": f"A)  {it['A']}\n\nB)  {it['B']}",
                 "choices": list(CHOICES), "required": it["required"]} for it in items]

    pages = []
    for k, (title, items) in enumerate(sections, start=1):
        req = [it for it in items if it["required"]]
        pages.append({"title": f"Bölüm {k}: {title}",
                      "help": "Kaynak cümle soru başlığında, iki çeviri altında (A ve B).",
                      "items": cmp_items(req), "notes": True})
    if align:
        pages.append({"title": f"Bölüm {len(sections) + 1}: Cümle eşleşmesi kontrolü",
                      "help": "Her soruda bir Almanca cümle ve onun karşılığı olduğu varsayılan Türkçe cümle var. "
                              "Bu sefer çeviri karşılaştırmıyoruz: iki cümle aynı anlamı taşıyor mu?\n"
                              "Evet: aynı anlam • Kısmen: bir kısmı eksik ya da fazla • Hayır: farklı anlam",
                      "items": [{"title": f"{a['code']}. Almanca: {a['de']}", "help": f"Türkçe:  {a['tr']}",
                                 "choices": ALIGN_CHOICES, "required": True} for a in align],
                      "notes": True})
    for k, (title, items) in enumerate(sections, start=1):
        opt = [it for it in items if not it["required"]]
        if opt:
            pages.append({"title": f"İsteğe bağlı: {title}", "help": "Vaktiniz kalırsa. Boş bırakabilirsiniz.",
                          "items": cmp_items(opt), "notes": True})
    return {"title": "Çeviri karşılaştırma formu", "description": DESCRIPTION,
            "notes_title": NOTES_TITLE, "notes_help": NOTES_HELP, "pages": pages}


APPS_SCRIPT = r"""// Kişi 5 — kör A/B değerlendirme formu (otomatik üretildi: eval/gform.py build).
// Kullanım: script.google.com → Yeni proje → bu dosyanın tamamını yapıştır →
// createForm işlevini seç → Çalıştır → izin ver. Günlükte iki bağlantı çıkar:
// değerlendiriciye yalnızca DOLDURMA bağlantısını gönder.
const SPEC = __SPEC__;

function createForm() {
  const form = FormApp.create(SPEC.title);
  form.setDescription(SPEC.description)
      .setProgressBar(true)
      .setCollectEmail(false)
      .setAllowResponseEdits(true)
      .setShuffleQuestions(false)
      .setConfirmationMessage('Teşekkürler! Yanıtlarınız kaydedildi.');
  SPEC.pages.forEach(function (page, i) {
    if (i > 0) form.addPageBreakItem().setTitle(page.title).setHelpText(page.help);
    else form.addSectionHeaderItem().setTitle(page.title).setHelpText(page.help);
    page.items.forEach(function (q) {
      const item = form.addMultipleChoiceItem();
      item.setTitle(q.title).setHelpText(q.help).setRequired(q.required);
      item.setChoices(q.choices.map(function (c) { return item.createChoice(c); }));
    });
    if (page.notes) {
      form.addParagraphTextItem().setTitle(SPEC.notes_title + ' — ' + page.title)
          .setHelpText(SPEC.notes_help).setRequired(false);
    }
  });
  Logger.log('DOLDURMA bağlantısı (değerlendiriciye): ' + form.getPublishedUrl());
  Logger.log('Düzenleme bağlantısı (yalnızca sen): ' + form.getEditUrl());
}
"""


def cmd_build(args) -> int:
    form_path = Path(args.form)
    sections, align = read_form(form_path)
    mapping = json.loads(Path(args.mapping).read_text(encoding="utf-8"))
    check_against_mapping(sections, mapping)
    spec = build_spec(sections, align)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(APPS_SCRIPT.replace("__SPEC__", json.dumps(spec, ensure_ascii=True, indent=1)), encoding="utf-8")
    n_q = sum(len(p["items"]) for p in spec["pages"])
    meta = {"created_at": now_iso(), "form_xlsx_sha256": sha256_file(form_path),
            "mapping_sha256": sha256_file(args.mapping), "apps_script": out.name,
            "apps_script_sha256": sha256_file(out), "pages": [p["title"] for p in spec["pages"]],
            "questions": n_q}
    out.with_name("gform_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[gform] {len(spec['pages'])} bölüm, {n_q} soru -> {out}", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- convert

def parse_notes(text) -> dict:
    """'1-07: gerekçe' satırlarını {kod: gerekçe} yapar; kodsuz satırlar atlanır."""
    out = {}
    for line in str(text or "").splitlines():
        m = re.match(r"^\s*([0-9]+-[0-9]{2}|custom-[0-9]{4})\s*[:.\-–)]\s*(.+)$", line)
        if m:
            out[m.group(1)] = (out.get(m.group(1), "") + " " + m.group(2).strip()).strip()
    return out


def read_responses(path: Path, row: int | None):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    if len(rows) < 2:
        raise FormError(f"{path}: yanıt yok")
    head, data = rows[0], rows[1:]
    if row is None:
        if len(data) > 1:
            print(f"[gform] UYARI: {len(data)} yanıt var, sonuncusu alındı (--row ile seçilebilir)", file=sys.stderr)
        resp = data[-1]
    else:
        resp = data[row - 1]
    choices, notes = {}, {}
    for h, v in zip(head, resp):
        m = CODE_RE.match(h)
        if m:
            choices[m.group(1)] = v.strip()
        elif h.startswith(NOTES_TITLE):
            notes.update(parse_notes(v))
    return choices, notes


def cmd_convert(args) -> int:
    choices, notes = read_responses(Path(args.responses), args.row)
    if not choices:
        raise FormError("yanıt CSV'sinde soru kodu bulunamadı; Google Forms'tan indirilen CSV mi?")
    from openpyxl import load_workbook

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.form, out)
    wb = load_workbook(out)
    seen = set()
    for ws in wb.worksheets:
        head = [str(c.value).strip() if c.value is not None else "" for c in ws[1]]
        if head[:len(HEADER)] == HEADER:
            dcol, ncol = 6, 7
        elif head[:len(ALIGN_HEADER)] == ALIGN_HEADER:
            dcol, ncol = 4, 5
        else:
            continue
        for r in range(2, ws.max_row + 1):
            code = ws.cell(r, 1).value
            code = str(code).strip() if code is not None else ""
            if code in choices:
                ws.cell(r, dcol).value = choices[code] or None
                ws.cell(r, ncol).value = notes.get(code) or None
                seen.add(code)
    wb.save(out)
    missing = sorted(set(choices) - seen)
    if missing:
        raise FormError(f"yanıttaki kodlar formda yok: {', '.join(missing[:5])}")
    answered = sum(1 for c in seen if choices[c])
    print(f"[gform] {len(seen)} soru eşleşti, {answered} yanıtlı, {len(notes)} not -> {out}", file=sys.stderr)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Kör A/B formunun Google Forms sürümü")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="form.xlsx'ten Google Forms Apps Script'i üret")
    b.add_argument("--form", required=True)
    b.add_argument("--mapping", required=True)
    b.add_argument("--out", required=True)
    c = sub.add_parser("convert", help="Google Forms yanıt CSV'sini doldurulmuş form.xlsx'e çevir")
    c.add_argument("--responses", required=True)
    c.add_argument("--form", required=True, help="boş form.xlsx (şablon)")
    c.add_argument("--out", required=True)
    c.add_argument("--row", type=int, default=None, help="birden fazla yanıt varsa kaçıncısı (1'den)")
    args = ap.parse_args(argv)
    try:
        return cmd_build(args) if args.cmd == "build" else cmd_convert(args)
    except FormError as e:
        print(f"[gform] DURDUR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
