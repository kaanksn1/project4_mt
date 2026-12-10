#!/usr/bin/env python3
"""FLORES+ (openlanguagedata/flores_plus) -> proje biçimi, DE<->TR.

Ne yapar:
  1. Veri setinin güncel commit'ini (revizyon) alır ve o revizyonu indirir
     (deu_Latn, tur_Latn, eng_Latn). Ham dosyalar data/raw/flores/ altına iner.
  2. Ham dosyaların SHA-256 değerlerini hesaplar.
  3. Sayıları ve kimlik eşleşmesini doğrular (dev 997, devtest 1012).
  4. data/processed/flores/ altına yön başına bir dosya yazar:
       flores_deu_Latn-tur_Latn.jsonl, flores_tur_Latn-deu_Latn.jsonl
     Şema: example_id, source_text, target_text, split
     devtest -> split=test, dev -> split=validation.
  5. data/frozen/flores/ altına (yalnızca devtest = test) yazar:
       <yön>.input.jsonl  (example_id, source_text)
       <yön>.ref.jsonl    (example_id, target_text)
     ve SHA-256 değerleriyle README.md üretir.
  6. data_prep/reports/flores_spotcheck.md: 10 rastgele devtest cümlesi
     (DE / TR / EN) elle anlam kontrolü için.

Gereken: pip install huggingface_hub   (parquet gelirse ayrıca: pip install pyarrow)
Önce: Hugging Face'te veri setinin koşullarını kabul et ve giriş yap:
      hf auth login     (eski sürümde: huggingface-cli login)

Kullanım (repo kökünden):
  python data_prep/flores/prepare_flores.py
  python data_prep/flores/prepare_flores.py --revision <sha>   # belirli revizyon
  python data_prep/flores/prepare_flores.py --skip-download --revision <sha>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
from pathlib import Path

REPO_ID = "openlanguagedata/flores_plus"
LANGS = ("deu_Latn", "tur_Latn", "eng_Latn")
PAIR = ("deu_Latn", "tur_Latn")
SPLIT_MAP = {"devtest": "test", "dev": "validation"}
EXPECTED = {"dev": 997, "devtest": 1012}
SPOTCHECK_N = 10
SPOTCHECK_SEED = 42


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def die(msg: str) -> None:
    print(f"[HATA] {msg}", file=sys.stderr)
    sys.exit(1)


def resolve_revision(revision: str | None) -> str:
    from huggingface_hub import HfApi

    try:
        info = HfApi().dataset_info(REPO_ID, revision=revision)
    except Exception as exc:  # noqa: BLE001
        die(
            "Veri setine erişilemedi. Hugging Face'te giriş yaptın mı (hf auth login) ve "
            f"https://huggingface.co/datasets/{REPO_ID} sayfasında koşulları kabul ettin mi?\n"
            f"Ayrıntı: {exc}"
        )
    return info.sha


def download(revision: str, raw_dir: Path) -> None:
    from huggingface_hub import snapshot_download

    patterns = []
    for lang in LANGS:
        patterns += [f"*{lang}*", f"*/{lang}/*"]
    snapshot_download(
        repo_id=REPO_ID,
        repo_type="dataset",
        revision=revision,
        allow_patterns=patterns,
        local_dir=str(raw_dir),
    )


def split_of(path: Path) -> str | None:
    """Yol parçalarında 'devtest' veya 'dev' sözcüğünü arar
    (dev/deu_Latn.jsonl, deu_Latn/dev-00000-of-00001.parquet, ...)."""
    import re

    tokens = set()
    for part in path.with_suffix("").parts:
        tokens.update(t for t in re.split(r"[-_.]", part.lower()) if t)
    if "devtest" in tokens:
        return "devtest"
    if "dev" in tokens:
        return "dev"
    return None


def lang_of(path: Path) -> str | None:
    p = path.as_posix()
    for lang in LANGS:
        if lang in p:
            return lang
    return None


def read_rows(path: Path) -> list[dict]:
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        with open(path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]
    if suffix == ".parquet":
        try:
            import pyarrow.parquet as pq
        except ImportError:
            die("Ham dosyalar parquet biçiminde. Önce: pip install pyarrow")
        return pq.read_table(path).to_pylist()
    return []


def load_raw(raw_dir: Path):
    """{(lang, split): {flores_id: text}} ve kullanılan ham dosyaların listesi."""
    data: dict[tuple[str, str], dict[int, str]] = {}
    used: list[Path] = []
    for path in sorted(raw_dir.rglob("*")):
        if not path.is_file() or ".cache" in path.parts:
            continue
        if path.suffix.lower() not in (".jsonl", ".parquet"):
            continue
        lang, split = lang_of(path), split_of(path)
        if not lang or not split:
            continue
        rows = read_rows(path)
        if not rows:
            continue
        used.append(path)
        bucket = data.setdefault((lang, split), {})
        for row in rows:
            if row.get("split") and row["split"] != split:
                continue
            code = f"{row.get('iso_639_3')}_{row.get('iso_15924')}"
            if row.get("iso_639_3") and code != lang:
                continue
            if row.get("variant"):
                die(f"{path}: '{row['variant']}' varyantı var; hangi varyantın kullanılacağı ekipçe seçilmeli.")
            fid = int(row["id"])
            if fid in bucket and bucket[fid] != row["text"]:
                die(f"{path}: id {fid} iki farklı metinle geçiyor.")
            bucket[fid] = row["text"]
    return data, used


def validate(data) -> None:
    for split, n in EXPECTED.items():
        ids = None
        for lang in LANGS:
            bucket = data.get((lang, split))
            if bucket is None:
                die(f"{lang} / {split} bulunamadı. data/raw/flores altındaki dosyaları kontrol et.")
            if len(bucket) != n:
                die(f"{lang} / {split}: {len(bucket)} cümle var, {n} bekleniyordu.")
            empty = [i for i, t in bucket.items() if not t or not t.strip()]
            if empty:
                die(f"{lang} / {split}: boş cümle(ler) var, id: {empty[:5]}")
            if ids is None:
                ids = set(bucket)
            elif set(bucket) != ids:
                die(f"{split}: dillerin id kümeleri farklı ({lang}).")


def make_ids(data, split: str) -> list[tuple[str, int]]:
    """(example_id, flores_id). Numara: FLORES id sırasına göre 1'den başlar."""
    flores_ids = sorted(data[(PAIR[0], split)])
    return [(f"flores-{split}-{i:04d}", fid) for i, fid in enumerate(flores_ids, start=1)]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="FLORES+ DE<->TR hazırlığı")
    ap.add_argument("--revision", help="Veri seti commit SHA'sı (verilmezse güncel olan alınır)")
    ap.add_argument("--skip-download", action="store_true", help="İndirmeyi atla, data/raw/flores'u kullan")
    ap.add_argument("--root", default=".", help="Repo kökü")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    raw_dir = root / "data" / "raw" / "flores"
    proc_dir = root / "data" / "processed" / "flores"
    frozen_dir = root / "data" / "frozen" / "flores"
    report_dir = root / "data_prep" / "reports"

    if args.skip_download:
        if not args.revision:
            die("--skip-download ile birlikte --revision vermelisin (README'ye yazılacak).")
        revision = args.revision
    else:
        revision = resolve_revision(args.revision)
        print(f"[1/6] Revizyon: {revision}")
        download(revision, raw_dir)
    print("[2/6] Ham dosyalar okunuyor")
    data, used = load_raw(raw_dir)
    raw_hashes = [(p.relative_to(root).as_posix(), sha256_file(p)) for p in used]

    print("[3/6] Doğrulama")
    validate(data)

    print("[4/6] Yön dosyaları (data/processed/flores)")
    directions = [PAIR, (PAIR[1], PAIR[0])]
    counts = {}
    for src, tgt in directions:
        rows = []
        for split in ("devtest", "dev"):
            for eid, fid in make_ids(data, split):
                rows.append({
                    "example_id": eid,
                    "source_text": data[(src, split)][fid],
                    "target_text": data[(tgt, split)][fid],
                    "split": SPLIT_MAP[split],
                })
        write_jsonl(proc_dir / f"flores_{src}-{tgt}.jsonl", rows)
        counts[f"{src}-{tgt}"] = len(rows)

    print("[5/6] Dondurulmuş test dosyaları (data/frozen/flores)")
    frozen = []
    test_ids = make_ids(data, "devtest")
    for src, tgt in directions:
        name = f"{src}-{tgt}"
        inp = frozen_dir / f"{name}.input.jsonl"
        ref = frozen_dir / f"{name}.ref.jsonl"
        write_jsonl(inp, [{"example_id": e, "source_text": data[(src, "devtest")][f]} for e, f in test_ids])
        write_jsonl(ref, [{"example_id": e, "target_text": data[(tgt, "devtest")][f]} for e, f in test_ids])
        frozen += [inp, ref]
    # Windows'ta git satır sonlarını değiştirmesin; yoksa SHA-256 tutmaz.
    attrs = root / "data" / "frozen" / ".gitattributes"
    if not attrs.exists():
        attrs.write_text("*.jsonl -text\n*.csv -text\n*.md -text\n", encoding="utf-8", newline="\n")
    frozen_hashes = [(p.relative_to(root).as_posix(), sha256_file(p)) for p in frozen]

    print("[6/6] Rapor ve README")
    rng = random.Random(SPOTCHECK_SEED)
    sample = sorted(rng.sample(test_ids, SPOTCHECK_N))
    lines = [
        "# FLORES+ devtest — 10 cümlelik anlam kontrolü",
        "",
        f"Revizyon `{revision}`, seed {SPOTCHECK_SEED}. Her satırda DE ve TR metnin EN aslıyla "
        "aynı anlamı taşıyıp taşımadığına bakılır.",
        "",
    ]
    for eid, fid in sample:
        lines += [
            f"## {eid} (FLORES id {fid})",
            "",
            f"- **EN:** {data[('eng_Latn', 'devtest')][fid]}",
            f"- **DE:** {data[('deu_Latn', 'devtest')][fid]}",
            f"- **TR:** {data[('tur_Latn', 'devtest')][fid]}",
            "- **Sonuç:** _(doldurulacak)_",
            "",
        ]
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "flores_spotcheck.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")

    readme = [
        "# FLORES+ — dondurulmuş test dosyaları (DE ↔ TR)",
        "",
        "Bu dosyalar model çıktısı görülmeden üretildi ve commit edildi. Değiştirilmez.",
        "",
        "## Kaynak",
        "",
        f"- Veri seti: [`{REPO_ID}`](https://huggingface.co/datasets/{REPO_ID}) (FLORES+)",
        f"- Revizyon (commit): `{revision}`",
        "- Lisans: CC BY-SA 4.0. Atıf: FLORES+ / Open Language Data Initiative; NLLB Team (2022); "
        "Goyal vd. (2022). Türetilmiş dosyalar aynı lisansla paylaşılır.",
        "- Diller: `deu_Latn`, `tur_Latn` (+ anlam kontrolü için `eng_Latn`)",
        "- Bölümler: devtest (1.012) → `test`, dev (997) → `validation`",
        "",
        "## Kimlik kuralı",
        "",
        "`flores-<bölüm>-<NNNN>`: FLORES id sırasına göre 1'den başlayan numara. "
        "Aynı cümle iki yönde de aynı kimliği taşır.",
        "",
        "## Ham dosyalar (data/raw/flores, repoda yok)",
        "",
        "| Dosya | SHA-256 |",
        "|---|---|",
    ]
    readme += [f"| `{p}` | `{h}` |" for p, h in raw_hashes]
    readme += [
        "",
        "## Dondurulmuş dosyalar (yalnızca devtest = test)",
        "",
        "| Dosya | Satır | SHA-256 |",
        "|---|---|---|",
    ]
    readme += [f"| `{p}` | {len(test_ids)} | `{h}` |" for p, h in frozen_hashes]
    readme += [
        "",
        "`*.input.jsonl`: `example_id`, `source_text` (modele verilen tek girdi). "
        "`*.ref.jsonl`: `example_id`, `target_text` (yalnızca puanlamada kullanılır).",
        "",
        "## İşlenmiş yön dosyaları (data/processed/flores, gitignore'da)",
        "",
        "| Dosya | Kayıt (test + validation) |",
        "|---|---|",
    ]
    readme += [f"| `data/processed/flores/flores_{k}.jsonl` | {v} |" for k, v in counts.items()]
    readme += [
        "",
        "## Veri raporu notları",
        "",
        "- FLORES+'ta Almanca ve Türkçe metinlerin ikisi de İngilizce asıldan çevrilmiştir; "
        "bu durum İngilizce üzerinden giden pivot rotayı kayırabilir.",
        "- 10 cümlelik anlam kontrolü: `data_prep/reports/flores_spotcheck.md`.",
        "",
        "## Yeniden üretme",
        "",
        "```bash",
        f"python data_prep/flores/prepare_flores.py --revision {revision}",
        "```",
        "",
    ]
    (frozen_dir / "README.md").write_text("\n".join(readme), encoding="utf-8", newline="\n")

    print()
    print(f"Revizyon : {revision}")
    for k, v in counts.items():
        print(f"processed: flores_{k}.jsonl  {v} kayıt")
    for p, h in frozen_hashes:
        print(f"frozen   : {p}  {h[:16]}…")
    print("Tamam.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
