"""Kişi 4 — İngilizce üzerinden pivot çeviri rotası.

Adım 1: kaynak -> eng_Latn
Adım 2: eng_Latn -> hedef (girdi: adım 1'in çıktısı, yalnızca strip edilir)

İki adım aynı checkpoint'i, aynı model/tokenizer nesnesini ve direct rotayla
ortak decoding ayarlarını (configs/nllb.yaml) kullanır.

Kullanım:
  python -m mt.pivot --config configs/nllb.yaml --input IN.jsonl \
      --output runs/pivot/OUT.jsonl --src tur_Latn --tgt deu_Latn
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import subprocess
import sys

from mt import nllb
from mt.records import RESULT_TYPES, InputError, check_paths, hardware
from mt.records import versions as shared_versions

PIVOT_LANG = "eng_Latn"
# Ara çeviri alanının adı; Kişi 5 PR #2 incelemesinde onayladı. Tek yerde tutulur.
INTERMEDIATE_FIELD = "pivot_en_text"
ID_FIELD = "example_id"
SOURCE_FIELD = "source_text"
PREDICTION_FIELD = "prediction_text"


class PivotInputError(ValueError):
    """İşlemi durduran girdi veya dil ayarı hatası."""


# ---------------------------------------------------------------- JSONL

def parse_jsonl(raw: bytes) -> list[tuple[int, dict]]:
    """Kayıtları yalnızca fiziksel LF (veya CRLF) satır sonlarına göre ayırır.

    str.splitlines() bilerek kullanılmaz: U+2028/U+2029 gibi karakterler
    geçerli bir JSON metninin içinde kaydı bölmemelidir.
    Boş satır, bozuk JSON veya nesne olmayan satır işlemi durdurur.
    """
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise PivotInputError(f"Dosya UTF-8 değil: {exc}") from exc
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # dosya sonundaki satır sonu
    records, errors = [], []
    for line_no, line in enumerate(lines, start=1):
        if line.endswith("\r"):
            line = line[:-1]
        if not line.strip():
            errors.append(f"satır {line_no}: boş satır")
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"satır {line_no}: JSON okunamadı ({exc.msg})")
            continue
        if not isinstance(obj, dict):
            errors.append(f"satır {line_no}: JSON nesnesi değil")
            continue
        records.append((line_no, obj))
    if errors:
        raise PivotInputError("Girdi okunamadı:\n  " + "\n  ".join(errors))
    if not records:
        raise PivotInputError("Girdi dosyasında kayıt yok")
    return records


def read_jsonl(path: str) -> list[tuple[int, dict]]:
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except FileNotFoundError:
        raise PivotInputError(f"Girdi dosyası bulunamadı: {path}") from None
    return parse_jsonl(raw)


def dump_jsonl_line(obj: dict) -> str:
    line = json.dumps(obj, ensure_ascii=False)
    # ensure_ascii=False U+2028/U+2029'u ham bırakır; splitlines() kullanan
    # okuyucular kaydı bölmesin diye yalnızca bu ikisi kaçışlı yazılır.
    return line.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def write_jsonl(path: str, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(dump_jsonl_line(row) + "\n")


# ---------------------------------------------------------------- kontroller

def validate_langs(src: str, tgt: str) -> None:
    errors = []
    for name, code in (("kaynak", src), ("hedef", tgt)):
        try:
            nllb.check_lang_code_format(code)
        except nllb.LanguageCodeError as exc:
            errors.append(f"{name}: {exc}")
    if src == PIVOT_LANG:
        errors.append(f"kaynak dil {PIVOT_LANG}: pivot rotası İngilizce kaynakla çalışmaz")
    if tgt == PIVOT_LANG:
        errors.append(f"hedef dil {PIVOT_LANG}: pivot rotası İngilizce hedefle çalışmaz")
    if src == tgt:
        errors.append(f"kaynak ve hedef dil aynı: {src}")
    if errors:
        raise PivotInputError("Dil ayarı hatalı:\n  " + "\n  ".join(errors))


def validate_records(records: list[tuple[int, dict]]) -> None:
    """Eksik/yinelenen kimlik ve boş kaynakta durur; hiçbir satır atlanmaz."""
    errors = []
    seen: dict[str, int] = {}
    for line_no, rec in records:
        eid = rec.get(ID_FIELD)
        if eid is None:
            errors.append(f"satır {line_no}: {ID_FIELD} eksik")
        elif not isinstance(eid, str):
            errors.append(f"satır {line_no}: {ID_FIELD} metin değil ({type(eid).__name__}: {eid!r})")
        elif not eid.strip():
            errors.append(f"satır {line_no}: {ID_FIELD} boş")
        elif eid in seen:
            errors.append(f"satır {line_no}: {ID_FIELD} {eid!r} yineleniyor (ilk: satır {seen[eid]})")
        else:
            seen[eid] = line_no
        src = rec.get(SOURCE_FIELD)
        if not isinstance(src, str) or not src.strip():
            errors.append(f"satır {line_no}: {SOURCE_FIELD} eksik veya boş")
    if errors:
        raise PivotInputError("Girdi kayıtları hatalı:\n  " + "\n  ".join(errors))


# ---------------------------------------------------------------- akış

def run_pivot(records, src, tgt, cfg, model=None, tokenizer=None, translate_fn=None,
              truncation=None) -> list[dict]:
    """Kayıtları girdi sırasıyla pivot rotasından geçirir.

    truncation bir dict verilirse, max_new_tokens sınırına takılan çıktıların
    kimlikleri adım adım yazılır: {"step1_to_eng": [...], "step2_to_tgt": [...]}."""
    validate_langs(src, tgt)
    validate_records(records)
    translate_fn = translate_fn or nllb.translate

    sources = [rec[SOURCE_FIELD] for _, rec in records]
    ids = [rec[ID_FIELD] for _, rec in records]
    cut1, cut2 = [], []
    english = translate_fn(sources, src, PIVOT_LANG, cfg, model=model, tokenizer=tokenizer, truncated=cut1)
    if len(english) != len(sources):
        raise RuntimeError(f"Adım 1: {len(sources)} girdi, {len(english)} çıktı")
    english = [t.strip() for t in english]  # aradaki tek değişiklik: strip

    final = translate_fn(english, PIVOT_LANG, tgt, cfg, model=model, tokenizer=tokenizer, truncated=cut2)
    if len(final) != len(english):
        raise RuntimeError(f"Adım 2: {len(english)} girdi, {len(final)} çıktı")

    if truncation is not None:
        truncation["step1_to_eng"] = [ids[i] for i in sorted(set(cut1))]
        truncation["step2_to_tgt"] = [ids[i] for i in sorted(set(cut2))]

    return [
        {ID_FIELD: rec[ID_FIELD], INTERMEDIATE_FIELD: en, PREDICTION_FIELD: out.strip()}
        for (_, rec), en, out in zip(records, english, final)
    ]


def empty_outputs(rows: list[dict]) -> list[dict]:
    """Boş ara veya son çeviriyi listeler. Satırlar çıktıda kalır, yalnızca raporlanır."""
    found = []
    for row in rows:
        fields = [f for f in (INTERMEDIATE_FIELD, PREDICTION_FIELD) if not row[f].strip()]
        if fields:
            found.append({ID_FIELD: row[ID_FIELD], "empty_fields": fields})
    return found


# ---------------------------------------------------------------- koşu kaydı

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_record_path(output: str) -> str:
    root, _ = os.path.splitext(output)
    return root + ".run.json"


def _git(*args) -> str | None:
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


CODE_FILES = ("mt/nllb.py", "mt/pivot.py", "mt/records.py")


def _git_state(config_path: str) -> dict:
    """Commit, commit'lenmemiş değişiklik ve koşuda kullanılan dosyaların git blob id'leri.

    Blob id (git hash-object) satır sonu dönüşümünden sonra hesaplanır; bir commit'teki
    dosyayla aynı olup olmadığı `git ls-tree <commit> <yol>` ile doğrulanabilir.
    """
    status = _git("status", "--porcelain", "--untracked-files=no")
    files = [*CODE_FILES, config_path.replace("\\", "/")]
    return {
        "git_commit": _git("rev-parse", "HEAD"),
        "git_dirty": None if status is None else bool(status),
        "code_blobs": {path: _git("hash-object", path) for path in files},
    }


def _versions() -> dict:
    # Direct ile aynı paket listesi (huggingface_hub dahil).
    return shared_versions()


def build_run_record(args, cfg, device, n_records, started, empties=(), load_info=None,
                     truncation=None) -> dict:
    load_info = load_info or {}
    return {
        "route": "pivot",
        "result_type": getattr(args, "result_type", "pretrained_inference"),
        "model": cfg["model"],
        "model_revision": cfg.get("revision"),
        "use_safetensors": cfg.get("use_safetensors"),
        "weights_loaded": load_info.get("weights"),
        "tokenizer_files": load_info.get("tokenizer_files"),
        # Direct rotayla aynı fonksiyon: iki rotanın kaydında decoding alanı birebir aynı olur.
        "decoding": nllb.decoding_settings(cfg),
        "src_lang": args.src,
        "pivot_lang": PIVOT_LANG,
        "tgt_lang": args.tgt,
        "intermediate_field": INTERMEDIATE_FIELD,
        "seed": cfg["seed"],
        "device": device,
        "hardware": hardware(device),
        "started_at": started,
        "finished_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "command": " ".join([os.path.basename(sys.executable), "-m", "mt.pivot", *sys.argv[1:]]),
        "config": args.config,
        "input": args.input,
        "input_sha256": sha256_file(args.input),
        "output": args.output,
        "output_sha256": sha256_file(args.output),
        "n_records": n_records,
        "empty_outputs": list(empties),
        "truncated": truncation or {},
        **_git_state(args.config),
        "versions": _versions(),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pivot çeviri: kaynak -> eng_Latn -> hedef")
    ap.add_argument("--config", required=True)
    ap.add_argument("--input", required=True, help="JSONL: example_id, source_text")
    ap.add_argument("--output", required=True, help="JSONL çıktı yolu (ör. runs/pivot/x.jsonl)")
    ap.add_argument("--src", required=True, help="NLLB kodu, ör. tur_Latn")
    ap.add_argument("--tgt", required=True, help="NLLB kodu, ör. deu_Latn")
    ap.add_argument("--result-type", choices=RESULT_TYPES, default="pretrained_inference",
                    help="koşu kaydındaki sonuç türü (varsayılan: pretrained_inference)")
    args = ap.parse_args(argv)

    started = _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")
    try:
        check_paths(args.input, args.output, run_record_path(args.output))
        cfg = nllb.load_config(args.config)
        records = read_jsonl(args.input)
        # Model yüklenmeden önce ucuz kontroller
        validate_langs(args.src, args.tgt)
        validate_records(records)
        model, tokenizer = nllb.load_model(cfg)
        truncation: dict = {}
        rows = run_pivot(records, args.src, args.tgt, cfg, model=model, tokenizer=tokenizer,
                         truncation=truncation)
    except (PivotInputError, InputError, nllb.LanguageCodeError, nllb.ConfigError) as exc:
        print(f"[pivot] DURDUR: {exc}", file=sys.stderr)
        return 2

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    write_jsonl(args.output, rows)
    empties = empty_outputs(rows)
    for item in empties:
        print(f"[pivot] UYARI: {item[ID_FIELD]} boş çıktı: {', '.join(item['empty_fields'])}", file=sys.stderr)
    for step, cut in truncation.items():
        if cut:
            print(f"[pivot] UYARI: {step}: {len(cut)} çıktı max_new_tokens sınırına takıldı "
                  f"(ilk: {', '.join(cut[:5])})", file=sys.stderr)
    record = build_run_record(args, cfg, str(model.device), len(rows), started,
                              empties=empties, load_info=nllb.load_info(cfg), truncation=truncation)
    with open(run_record_path(args.output), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(record, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"[pivot] {len(rows)} kayıt -> {args.output} (+ {run_record_path(args.output)})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
