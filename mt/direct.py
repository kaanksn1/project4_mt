"""Kişi 3 — direct çeviri rotası: kaynak -> hedef, tek NLLB çağrısı.

Bütün kaynak cümleler tek bir nllb.translate çağrısıyla çevrilir (model içeride
batch'ler hâlinde çalışır). Checkpoint ve üretim ayarları pivot rotasıyla ortak
olan configs/nllb.yaml'dan gelir. Modele yalnızca source_text verilir; girdideki
target_text gibi diğer alanlar okunmaz.

Çıktı: JSONL, girdiyle aynı sırada {example_id, prediction_text}. Yanına
<çıktı>.run.json koşu kaydı yazılır.

Kullanım (repo kökünden):
  python -m mt.direct --config configs/nllb.yaml \
      --input data/frozen/flores/deu_Latn-tur_Latn.input.jsonl \
      --output runs/direct/flores_deu_Latn-tur_Latn.jsonl --src deu_Latn --tgt tur_Latn
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import sys

from mt import nllb, records
from mt.records import ID_FIELD, PREDICTION_FIELD, SOURCE_FIELD, InputError

ROUTE = "direct"
CODE_FILES = ("mt/nllb.py", "mt/direct.py", "mt/records.py")


def validate_langs(src: str, tgt: str) -> None:
    """Model yüklenmeden yapılan dil ayarı kontrolü; hatalar tek mesajda."""
    errors = []
    for name, code in (("kaynak", src), ("hedef", tgt)):
        try:
            nllb.check_lang_code_format(code)
        except nllb.LanguageCodeError as exc:
            errors.append(f"{name}: {exc}")
    if src == tgt:
        errors.append(f"kaynak ve hedef dil aynı: {src}")
    if errors:
        raise InputError("Dil ayarı hatalı:\n  " + "\n  ".join(errors))


def run_direct(recs, src, tgt, cfg, model=None, tokenizer=None, translate_fn=None, info=None) -> list[dict]:
    """Kayıtları girdi sırasıyla tek çağrıda src -> tgt çevirir.

    info bir dict verilirse çağrı sayısı ve max_new_tokens sınırına takılan
    kimlikler yazılır: {"translate_calls": 1, "truncated": [...]}.
    """
    validate_langs(src, tgt)
    records.validate_records(recs)
    translate_fn = translate_fn or nllb.translate

    ids = [rec[ID_FIELD] for _, rec in recs]
    sources = [rec[SOURCE_FIELD] for _, rec in recs]
    cut: list[int] = []
    outputs = translate_fn(sources, src, tgt, cfg, model=model, tokenizer=tokenizer, truncated=cut)
    if len(outputs) != len(sources):
        raise RuntimeError(f"{len(sources)} girdi için {len(outputs)} çıktı döndü")
    if info is not None:
        info["translate_calls"] = 1
        info["truncated"] = [ids[i] for i in sorted(set(cut))]
    return [{ID_FIELD: eid, PREDICTION_FIELD: out.strip()} for eid, out in zip(ids, outputs)]


def empty_outputs(rows: list[dict]) -> list[str]:
    """Boş çeviri üreten kimlikler. Satırlar çıktıda kalır, yalnızca raporlanır."""
    return [row[ID_FIELD] for row in rows if not row[PREDICTION_FIELD]]


def run_record_path(output: str) -> str:
    root, _ = os.path.splitext(output)
    return root + ".run.json"


def build_run_record(args, cfg, device, n_records, started, info, empties, load_info=None) -> dict:
    load_info = load_info or {}
    return {
        "route": ROUTE,
        "result_type": args.result_type,
        "model": cfg["model"],
        "model_revision": cfg["revision"],
        "use_safetensors": cfg["use_safetensors"],
        "weights_loaded": load_info.get("weights"),
        "tokenizer_files": load_info.get("tokenizer_files"),
        "decoding": nllb.decoding_settings(cfg),
        "src_lang": args.src,
        "tgt_lang": args.tgt,
        "seed": cfg["seed"],
        "device": device,
        "hardware": records.hardware(device),
        "started_at": started,
        "finished_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "command": " ".join([os.path.basename(sys.executable), "-m", "mt.direct", *sys.argv[1:]]),
        "config": args.config,
        "input": args.input,
        "input_sha256": nllb.sha256_file(args.input),
        "output": args.output,
        "output_sha256": nllb.sha256_file(args.output),
        "n_records": n_records,
        "translate_calls": info.get("translate_calls"),
        "empty_outputs": list(empties),
        "truncated": info.get("truncated", []),
        **records.git_state([*CODE_FILES, args.config]),
        "versions": records.versions(),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Direct çeviri: kaynak -> hedef (tek NLLB çağrısı)")
    ap.add_argument("--config", required=True)
    ap.add_argument("--input", required=True, help="JSONL: example_id, source_text")
    ap.add_argument("--output", required=True, help="JSONL çıktı yolu (ör. runs/direct/x.jsonl)")
    ap.add_argument("--src", required=True, help="NLLB kodu, ör. deu_Latn")
    ap.add_argument("--tgt", required=True, help="NLLB kodu, ör. tur_Latn")
    ap.add_argument("--result-type", choices=records.RESULT_TYPES, default="pretrained_inference",
                    help="koşu kaydındaki sonuç türü (varsayılan: pretrained_inference)")
    args = ap.parse_args(argv)

    started = _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")
    try:
        records.check_paths(args.input, args.output, run_record_path(args.output))
        cfg = nllb.load_config(args.config)
        recs = records.read_jsonl(args.input)
        # Model yüklenmeden önce ucuz kontroller
        validate_langs(args.src, args.tgt)
        records.validate_records(recs)
        model, tokenizer = nllb.load_model(cfg)
        info: dict = {}
        rows = run_direct(recs, args.src, args.tgt, cfg, model=model, tokenizer=tokenizer, info=info)
    except (InputError, nllb.LanguageCodeError, nllb.ConfigError) as exc:
        print(f"[direct] DURDUR: {exc}", file=sys.stderr)
        return 2

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    records.write_jsonl(args.output, rows)
    empties = empty_outputs(rows)
    for eid in empties:
        print(f"[direct] UYARI: {eid} boş çıktı", file=sys.stderr)
    if info["truncated"]:
        print(f"[direct] UYARI: {len(info['truncated'])} çıktı max_new_tokens sınırına takıldı "
              f"(ilk: {', '.join(info['truncated'][:5])})", file=sys.stderr)
    record = build_run_record(args, cfg, str(model.device), len(rows), started, info, empties,
                              load_info=nllb.load_info(cfg))
    with open(run_record_path(args.output), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(record, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"[direct] {len(rows)} kayıt -> {args.output} (+ {run_record_path(args.output)})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
