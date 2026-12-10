#!/usr/bin/env python3
"""Kişi 5 — iki dilli insan değerlendirmesi için kör A/B formu.

Üç alt komut:

  sample   Model çıktısı görülmeden ÖNCE örnekleme planını sabitler:
           her yön için LLM hakemi alt kümesi (varsayılan 200) ve bu alt
           kümenin içinden sıralı kalibrasyon adayları. Kalibrasyon
           cümleleri iki yön arasında örtüşmez (değerlendirici aynı cümleyi
           iki dilde görmesin). Plan commit edilir.

  make     Plan + direct/pivot çıktılarından değerlendirici formunu üretir.
           Her satırda kaynak cümle ve iki aday (A, B) vardır; hangisinin
           hangi rotadan geldiği gizlidir. A/B ataması dengeli ve seed'lidir.
           İngilizce ara çeviri ve referans forma girmez. Gizli eşleme ayrı
           bir dosyaya yazılır ve form gönderilmeden commit edilir.
           Önceden kayıtlı kural: iki adayın metni birebir aynıysa madde
           formdan atlanır (otomatik beraberlik), planın sırasındaki
           bir sonraki aday alınır; atlananlar raporlanır.

  collect  Doldurulmuş formu okur, kararları gizli eşleme ile rota
           etiketlerine çevirir (direct / pivot / tie / review) ve
           human_decisions.jsonl yazar. Zorunlu satırlarda boş ya da
           geçersiz karar varsa durur.

Kullanım:
  python eval/human_form.py sample --test-input data/frozen/flores/<girdi>.jsonl \\
      --direction deu_Latn-tur_Latn --direction tur_Latn-deu_Latn --out eval/plan/flores_plan.json
  python eval/human_form.py make --plan eval/plan/flores_plan.json --manifest eval/manifests/flores.json \\
      --out eval/forms/flores
  python eval/human_form.py collect --form eval/forms/flores/form.xlsx \\
      --mapping eval/forms/flores/mapping.json --out eval/human/flores_human_decisions.jsonl
"""
from __future__ import annotations

import argparse
import csv
import datetime as _dt
import hashlib
import json
import random
import sys
from pathlib import Path

LANG_NAMES_TR = {"deu_Latn": "Almanca", "tur_Latn": "Türkçe", "eng_Latn": "İngilizce"}
ROUTES = ("direct", "pivot")
CHOICES = ("A", "B", "Berabere", "Emin değilim")
CHOICE_TO_LABEL = {"Berabere": "tie", "Emin değilim": "review"}
PLAN_VERSION = 1
FORM_VERSION = 1


class FormError(ValueError):
    """İşlemi durduran hata."""


# ---------------------------------------------------------------- yardımcılar

def read_jsonl(path) -> list[dict]:
    """Yalnızca LF/CRLF ile böler (U+2028 kaydı bölmez)."""
    text = Path(path).read_bytes().decode("utf-8-sig")
    rows = []
    for no, line in enumerate(text.split("\n"), start=1):
        line = line[:-1] if line.endswith("\r") else line
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise FormError(f"{path}: satır {no}: JSON okunamadı ({exc.msg})") from exc
        if not isinstance(obj, dict):
            raise FormError(f"{path}: satır {no}: JSON nesnesi değil")
        rows.append(obj)
    return rows


REF_FIELDS = ("target_text", "reference_text")


def load_references(path) -> dict:
    """Ayrı referans dosyası: example_id + target_text (ya da reference_text). {kimlik: referans}"""
    out = {}
    for r in read_jsonl(path):
        eid = r.get("example_id")
        field = next((f for f in REF_FIELDS if isinstance(r.get(f), str)), None)
        if not isinstance(eid, str) or not eid.strip() or field is None:
            raise FormError(f"{path}: example_id veya referans alanı ({'/'.join(REF_FIELDS)}) eksik: {r!r:.80}")
        if eid in out:
            raise FormError(f"{path}: example_id yineleniyor: {eid}")
        out[eid] = r[field]
    return out


def manifest_references(entry, base: Path, inputs: dict, input_path) -> tuple[dict, Path]:
    """Manifestte 'reference' varsa ayrı dosyadan, yoksa girdideki target_text'ten referanslar."""
    if entry.get("reference"):
        path = base / entry["reference"]
        refs = load_references(path)
        missing = [i for i in inputs if i not in refs]
        extra = [i for i in refs if i not in inputs]
        if missing or extra:
            raise FormError(f"{path}: referans ve girdi kimlikleri birebir eşleşmiyor (eksik {len(missing)}, "
                            f"fazla {len(extra)}; ilk: {(missing or extra)[0]})")
        return refs, path
    missing = [i for i, r in inputs.items() if not isinstance(r.get("target_text"), str)]
    if missing:
        raise FormError(f"{input_path}: target_text yok (ilk: {missing[0]}); manifestte 'reference' dosyası verin")
    return {i: r["target_text"] for i, r in inputs.items()}, Path(input_path)


def index_by_id(rows, path, fields) -> dict:
    out = {}
    for r in rows:
        eid = r.get("example_id")
        if not isinstance(eid, str) or not eid.strip():
            raise FormError(f"{path}: example_id eksik veya boş: {r!r:.80}")
        if eid in out:
            raise FormError(f"{path}: example_id yineleniyor: {eid}")
        for f in fields:
            if not isinstance(r.get(f), str):
                raise FormError(f"{path}: {eid}: '{f}' alanı yok veya metin değil")
        out[eid] = r
    return out


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_direction(d: str) -> tuple[str, str]:
    parts = d.split("-")
    if len(parts) != 2 or not all(len(p) == 8 and p[3] == "_" for p in parts) or parts[0] == parts[1]:
        raise FormError(f"yön 'kaynak-hedef' NLLB kodlarıyla verilmeli (ör. deu_Latn-tur_Latn): {d!r}")
    return parts[0], parts[1]


def direction_title(d: str) -> str:
    s, t = parse_direction(d)
    return f"{LANG_NAMES_TR.get(s, s)} → {LANG_NAMES_TR.get(t, t)}"


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def run_info(packages=()) -> dict:
    """Tekrarlanabilirlik kaydı: komut, Python ve paket sürümleri, donanım, git durumu."""
    import platform
    import subprocess

    def git(*a):
        try:
            return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None

    versions = {"python": platform.python_version()}
    for name in packages:
        try:
            versions[name] = __import__(name).__version__
        except Exception:  # noqa: BLE001 - kayıt için en iyi çaba
            versions[name] = None
    status = git("status", "--porcelain", "--untracked-files=no")
    return {"command": " ".join(["python", *sys.argv]), "versions": versions,
            "hardware": {"platform": platform.platform(), "machine": platform.machine(),
                         "processor": platform.processor() or None},
            "git_commit": git("rev-parse", "HEAD"), "git_dirty": None if status is None else bool(status)}


# ---------------------------------------------------------------- sample

def build_plan(ids, directions, judge_n=200, calib_n=40, calib_pool=None, required=30, seed=20261211):
    """Model çıktısından bağımsız, belirlenimci örnekleme planı.

    - Her yön için hakem alt kümesi: tüm kimliklerden seed'li judge_n kimlik.
    - Kalibrasyon adayları: hakem alt kümesinin seed'li sırası; önceki
      yönlerin kalibrasyon adaylarıyla örtüşenler çıkarılır. Sıralı
      calib_pool aday tutulur (birebir aynı aday çıkarsa atlamak için yedek).
    """
    ids = sorted(set(ids))
    if not ids:
        raise FormError("kimlik listesi boş")
    if calib_n > judge_n:
        raise FormError("kalibrasyon sayısı hakem alt kümesinden büyük olamaz")
    if required > calib_n:
        raise FormError("zorunlu satır sayısı kalibrasyon sayısından büyük olamaz")
    calib_pool = calib_pool or calib_n * 2
    used_calib: set[str] = set()
    plan_dirs = {}
    for k, d in enumerate(directions):
        parse_direction(d)
        if d in plan_dirs:
            raise FormError(f"yön iki kez verildi: {d}")
        rng = random.Random(f"{seed}:{d}:judge")
        judge = sorted(rng.sample(ids, min(judge_n, len(ids))))
        order = judge[:]
        random.Random(f"{seed}:{d}:calib").shuffle(order)
        candidates = [i for i in order if i not in used_calib][:calib_pool]
        if len(candidates) < calib_n:
            raise FormError(f"{d}: örtüşmeyen kalibrasyon adayı yetersiz ({len(candidates)} < {calib_n})")
        # Bu yönün olası tüm kalibrasyon adayları sonraki yönlerden dışlanır;
        # böylece atlama olsa bile iki yönün form cümleleri örtüşmez.
        used_calib.update(candidates)
        plan_dirs[d] = {"judge_ids": judge, "calibration_candidates": candidates}
    return {
        "plan_version": PLAN_VERSION,
        "seed": seed,
        "judge_n": judge_n,
        "calibration_n": calib_n,
        "required_n": required,
        "calibration_pool": calib_pool,
        "n_test_ids": len(ids),
        "skip_rule": "iki adayın metni birebir aynıysa madde atlanır (otomatik beraberlik), sıradaki aday alınır",
        "directions": plan_dirs,
    }


def cmd_sample(args) -> int:
    rows = read_jsonl(args.test_input)
    ids = list(index_by_id(rows, args.test_input, ["source_text"]).keys())
    plan = build_plan(ids, args.direction, args.judge_n, args.calib_n, args.calib_pool, args.required, args.seed)
    plan["created_at"] = now_iso()
    plan["test_input"] = str(args.test_input)
    plan["test_input_sha256"] = sha256_file(args.test_input)
    plan["run_info"] = run_info()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for d, p in plan["directions"].items():
        print(f"[sample] {d}: hakem {len(p['judge_ids'])}, kalibrasyon adayı {len(p['calibration_candidates'])}",
              file=sys.stderr)
    print(f"[sample] plan: {out}  (model çıktısı görülmeden commit edin)", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- make

def load_direction_runs(entry, base: Path):
    """Bir yönün girdi, direct ve pivot dosyalarını okuyup doğrular."""
    paths = {k: base / entry[k] for k in ("input", "direct", "pivot")}
    src = index_by_id(read_jsonl(paths["input"]), paths["input"], ["source_text"])
    direct = index_by_id(read_jsonl(paths["direct"]), paths["direct"], ["prediction_text"])
    pivot = index_by_id(read_jsonl(paths["pivot"]), paths["pivot"], ["prediction_text"])
    return src, direct, pivot, paths


def build_form(plan, runs, seed=None):
    """runs: {yön: (src, direct, pivot)}. (form_rows, mapping_items, skipped) döndürür."""
    seed = plan["seed"] if seed is None else seed
    n, required = plan["calibration_n"], plan["required_n"]
    form, mapping, skipped = {}, {}, {}
    for k, (d, p) in enumerate(plan["directions"].items(), start=1):
        if d not in runs:
            raise FormError(f"manifestte yön yok: {d}")
        src, direct, pivot = runs[d]
        missing = [i for i in p["judge_ids"] if i not in src or i not in direct or i not in pivot]
        if missing:
            raise FormError(f"{d}: {len(missing)} hakem kimliği girdi/direct/pivot dosyalarında eksik "
                            f"(ilk: {', '.join(missing[:5])})")
        chosen, skip = [], []
        for eid in p["calibration_candidates"]:
            if len(chosen) == n:
                break
            if direct[eid]["prediction_text"].strip() == pivot[eid]["prediction_text"].strip():
                skip.append(eid)
            else:
                chosen.append(eid)
        if len(chosen) < n:
            raise FormError(f"{d}: aynı çıktılar atlandıktan sonra yalnızca {len(chosen)} madde kaldı "
                            f"(gereken {n}); calibration_pool büyütülüp plan yeniden yapılmalı")
        firsts = ["direct"] * ((n + 1) // 2) + ["pivot"] * (n // 2)
        random.Random(f"{seed}:{d}:ab").shuffle(firsts)
        rows, items = [], []
        for j, (eid, a_route) in enumerate(zip(chosen, firsts), start=1):
            b_route = "pivot" if a_route == "direct" else "direct"
            cand = {"direct": direct[eid]["prediction_text"], "pivot": pivot[eid]["prediction_text"]}
            code = f"{k}-{j:02d}"
            rows.append({"code": code, "required": j <= required, "source": src[eid]["source_text"],
                         "A": cand[a_route], "B": cand[b_route]})
            items.append({"code": code, "example_id": eid, "A": a_route, "B": b_route, "required": j <= required})
        form[d] = rows
        mapping[d] = items
        skipped[d] = skip
    return form, mapping, skipped


INSTRUCTIONS = [
    "Merhaba! Her satırda bir kaynak cümle ve onun iki makine çevirisi (A ve B) var.",
    "Hangi çevirinin kaynak cümlenin ANLAMINI daha doğru aktardığını seçin:",
    "  A veya B: biri açıkça daha doğruysa",
    "  Berabere: ikisi de aynı derecede iyi ya da aynı derecede kötüyse",
    "  Emin değilim: cümleyi tam anlayamadıysanız ya da karar veremediyseniz (rahatça kullanın)",
    "Akıcılıktan önce anlama bakın: sayılar, olumsuzluk, kimin kime ne yaptığı, isimler.",
    "İsterseniz Not sütununa kısa bir gerekçe yazın (ör. 'B'de olumsuzluk kaybolmuş').",
    "Zorunlu sütununda 'evet' yazan satırlar zorunlu; 'isteğe bağlı' satırlar vaktiniz kalırsa.",
    "Kurallar: cümleleri çeviri araçlarına veya yapay zekâ sohbet botlarına vermeyin.",
    "Tek bir kelime için sözlüğe bakabilirsiniz. Formu tek başınıza doldurun.",
    "A ve B'nin hangi sistemden geldiği bilerek gizlenmiştir; sıra her satırda karışıktır.",
]
HEADER = ["Kod", "Zorunlu", "Kaynak cümle", "Çeviri A", "Çeviri B", "Karar", "Not"]


def write_csv_forms(out: Path, form) -> list[str]:
    files = []
    for k, (d, rows) in enumerate(form.items(), start=1):
        p = out / f"form_{k}_{d}.csv"
        with open(p, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(HEADER)
            for r in rows:
                w.writerow([r["code"], "evet" if r["required"] else "isteğe bağlı", r["source"], r["A"], r["B"], "", ""])
        files.append(p.name)
    return files


def write_xlsx_form(path: Path, form, alignment_rows=None) -> bool:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.worksheet.datavalidation import DataValidation
    except ImportError:
        return False
    wb = Workbook()
    ws = wb.active
    ws.title = "Açıklama"
    ws.column_dimensions["A"].width = 110
    for i, line in enumerate(INSTRUCTIONS, start=1):
        ws.cell(row=i, column=1, value=line).alignment = Alignment(wrap_text=True)
    ws["A1"].font = Font(bold=True)
    for k, (d, rows) in enumerate(form.items(), start=1):
        title = f"{k}. {direction_title(d)}"[:31]
        sh = wb.create_sheet(title)
        sh.append(HEADER)
        for c in sh[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="DDEBF7")
        for r in rows:
            sh.append([r["code"], "evet" if r["required"] else "isteğe bağlı", r["source"], r["A"], r["B"], "", ""])
        for col, width in zip("ABCDEFG", (7, 12, 55, 55, 55, 15, 35)):
            sh.column_dimensions[col].width = width
        for row in sh.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        dv = DataValidation(type="list", formula1='"' + ",".join(CHOICES) + '"', allow_blank=True,
                            showErrorMessage=True, errorTitle="Geçersiz karar",
                            error="Lütfen listeden seçin: " + ", ".join(CHOICES))
        sh.add_data_validation(dv)
        dv.add(f"F2:F{len(rows) + 1}")
        sh.freeze_panes = "C2"
    if alignment_rows:
        sh = wb.create_sheet("Hizalama kontrolü")
        sh.append(["Kod", "Almanca", "Türkçe", "Aynı anlam?", "Not"])
        for c in sh[1]:
            c.font = Font(bold=True)
        for r in alignment_rows:
            sh.append([r[0], r[1], r[2], "", ""])
        for col, width in zip("ABCDE", (14, 60, 60, 14, 35)):
            sh.column_dimensions[col].width = width
        for row in sh.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        dv = DataValidation(type="list", formula1='"Evet,Kısmen,Hayır"', allow_blank=True)
        sh.add_data_validation(dv)
        dv.add(f"D2:D{len(alignment_rows) + 1}")
    wb.save(path)
    return True


def read_alignment_sample(path) -> list[list[str]]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    return [r[:3] for r in rows[1:] if r]


def cmd_make(args) -> int:
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    base = manifest_path.parent
    runs, files = {}, {}
    for entry in manifest["directions"]:
        src, direct, pivot, paths = load_direction_runs(entry, base)
        runs[entry["name"]] = (src, direct, pivot)
        files[entry["name"]] = {k: {"path": str(v), "sha256": sha256_file(v)} for k, v in paths.items()}
    form, mapping, skipped = build_form(plan, runs)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    csv_files = write_csv_forms(out, form)
    align = read_alignment_sample(args.alignment_sample) if args.alignment_sample else None
    has_xlsx = write_xlsx_form(out / "form.xlsx", form, align)
    mapping_doc = {
        "form_version": FORM_VERSION,
        "created_at": now_iso(),
        "plan": str(args.plan),
        "plan_sha256": sha256_file(args.plan),
        "files": files,
        "directions": mapping,
        "skipped_identical": skipped,
    }
    (out / "mapping.json").write_text(json.dumps(mapping_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    meta = {
        "mapping_sha256": sha256_file(out / "mapping.json"),
        "forms": csv_files + (["form.xlsx"] if has_xlsx else []),
        "rows_per_direction": {d: len(r) for d, r in form.items()},
        "skipped_identical": {d: len(s) for d, s in skipped.items()},
        "alignment_rows": len(align) if align else 0,
        **run_info(("openpyxl",)),
    }
    (out / "form_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for d, rows in form.items():
        print(f"[make] {d}: {len(rows)} madde ({sum(r['required'] for r in rows)} zorunlu), "
              f"aynı olduğu için atlanan {len(skipped[d])}", file=sys.stderr)
    if not has_xlsx:
        print("[make] UYARI: openpyxl yok, yalnızca CSV üretildi (pip install openpyxl)", file=sys.stderr)
    print(f"[make] çıktı: {out}  — mapping.json'ı formu göndermeden commit edin, değerlendiriciye göndermeyin",
          file=sys.stderr)
    return 0


# ---------------------------------------------------------------- collect

def normalize_choice(value) -> str | None:
    if value is None:
        return None
    v = " ".join(str(value).split())
    if not v:
        return None
    for c in CHOICES:
        if v.casefold() == c.casefold():
            return c
    aliases = {"tie": "Berabere", "berabere.": "Berabere", "review": "Emin değilim",
               "emin degilim": "Emin değilim", "a.": "A", "b.": "B"}
    return aliases.get(v.casefold(), "GEÇERSİZ:" + v)


def read_filled_rows(form_path: Path) -> dict:
    """{kod: (karar, not)} döndürür. XLSX veya CSV (yön başına dosya) okur."""
    out = {}
    if form_path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook

        wb = load_workbook(form_path, read_only=True, data_only=True)
        try:
            for ws in wb.worksheets:
                rows = list(ws.iter_rows(values_only=True))
                if not rows or [str(c).strip() if c is not None else "" for c in rows[0][:len(HEADER)]] != HEADER:
                    continue
                for r in rows[1:]:
                    r = list(r) + [None] * (len(HEADER) - len(r))  # sondaki boş sütunlar kırpılmış olabilir
                    if r[0] is not None and str(r[0]).strip():
                        out[str(r[0]).strip()] = (r[5], r[6])
        finally:
            wb.close()
    else:
        paths = [form_path] if form_path.is_file() else sorted(form_path.glob("form_*.csv"))
        for p in paths:
            with open(p, encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.reader(fh))
            if not rows or rows[0][:len(HEADER)] != HEADER:
                raise FormError(f"{p}: beklenmeyen başlık")
            for r in rows[1:]:
                if r and r[0].strip():
                    out[r[0].strip()] = (r[5] if len(r) > 5 else "", r[6] if len(r) > 6 else "")
    return out


def collect(mapping, filled) -> tuple[list[dict], list[str]]:
    decisions, errors = [], []
    for d, items in mapping["directions"].items():
        for it in items:
            raw, note = filled.get(it["code"], (None, None))
            if it["code"] not in filled:
                errors.append(f"{it['code']}: formda satır yok")
                continue
            choice = normalize_choice(raw)
            if choice is not None and choice.startswith("GEÇERSİZ:"):
                errors.append(f"{it['code']}: geçersiz karar {choice.split(':', 1)[1]!r}")
                continue
            if choice is None:
                if it["required"]:
                    errors.append(f"{it['code']}: zorunlu satırda karar boş")
                continue
            label = it[choice] if choice in ("A", "B") else CHOICE_TO_LABEL[choice]
            decisions.append({"direction": d, "code": it["code"], "example_id": it["example_id"],
                              "raw_choice": choice, "label": label, "required": it["required"],
                              "note": (str(note).strip() if note else "")})
    return decisions, errors


def cmd_collect(args) -> int:
    mapping = json.loads(Path(args.mapping).read_text(encoding="utf-8"))
    filled = read_filled_rows(Path(args.form))
    decisions, errors = collect(mapping, filled)
    if errors:
        print("[collect] DURDUR:\n  " + "\n  ".join(errors), file=sys.stderr)
        return 1
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        for r in decisions:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    summary = {}
    for r in decisions:
        summary.setdefault(r["direction"], {}).setdefault(r["label"], 0)
        summary[r["direction"]][r["label"]] += 1
    for d, s in summary.items():
        print(f"[collect] {d}: " + ", ".join(f"{k} {v}" for k, v in sorted(s.items())), file=sys.stderr)
    print(f"[collect] {len(decisions)} karar -> {out}", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Kör A/B insan değerlendirme formu")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sample", help="örnekleme planını model çıktısından önce sabitle")
    s.add_argument("--test-input", required=True, help="sabit test girdisi JSONL (example_id, source_text)")
    s.add_argument("--direction", action="append", required=True, help="ör. deu_Latn-tur_Latn (tekrarlanabilir)")
    s.add_argument("--judge-n", type=int, default=200)
    s.add_argument("--calib-n", type=int, default=40)
    s.add_argument("--required", type=int, default=30)
    s.add_argument("--calib-pool", type=int, default=None, help="yedekli aday sayısı (varsayılan 2 × calib-n)")
    s.add_argument("--seed", type=int, default=20261211)
    s.add_argument("--out", required=True)

    m = sub.add_parser("make", help="planla ve çıktılarla formu üret")
    m.add_argument("--plan", required=True)
    m.add_argument("--manifest", required=True, help="JSON: {directions: [{name, input, direct, pivot}]}")
    m.add_argument("--alignment-sample", help="kendi setin alignment_check_sample.csv dosyası (isteğe bağlı sayfa)")
    m.add_argument("--out", required=True)

    c = sub.add_parser("collect", help="doldurulmuş formu oku")
    c.add_argument("--form", required=True, help="form.xlsx, bir form CSV'si veya CSV klasörü")
    c.add_argument("--mapping", required=True)
    c.add_argument("--out", required=True)

    args = ap.parse_args(argv)
    try:
        return {"sample": cmd_sample, "make": cmd_make, "collect": cmd_collect}[args.cmd](args)
    except FormError as exc:
        print(f"[{args.cmd}] DURDUR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
