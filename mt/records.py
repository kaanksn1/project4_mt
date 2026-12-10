"""Rotaların ortak girdi/çıktı ve koşu kaydı yardımcıları (Kişi 3).

Kurallar PR #2'deki pivot rotasıyla aynıdır, böylece iki rota aynı girdiyi
aynı şekilde kabul eder veya reddeder:
- JSONL kayıtları yalnızca fiziksel LF (veya CRLF) satır sonlarına göre ayrılır;
  str.splitlines() kullanılmaz, metindeki U+2028/U+2029 kaydı bölmez.
- Boş satır, bozuk JSON, nesne olmayan satır, boş dosya işlemi durdurur.
- example_id eksik, metin olmayan, boş veya yinelenen; source_text eksik veya boş
  ise işlem durur. Hiçbir satır atlanmaz, bütün hatalar tek mesajda listelenir.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess

RESULT_TYPES = ("pretrained_inference", "fine_tuned", "from_scratch")
ID_FIELD = "example_id"
SOURCE_FIELD = "source_text"
PREDICTION_FIELD = "prediction_text"


class InputError(ValueError):
    """İşlemi durduran girdi hatası."""


def parse_jsonl(raw: bytes) -> list[tuple[int, dict]]:
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise InputError(f"Dosya UTF-8 değil: {exc}") from exc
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
        raise InputError("Girdi okunamadı:\n  " + "\n  ".join(errors))
    if not records:
        raise InputError("Girdi dosyasında kayıt yok")
    return records


def read_jsonl(path: str) -> list[tuple[int, dict]]:
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except FileNotFoundError:
        raise InputError(f"Girdi dosyası bulunamadı: {path}") from None
    return parse_jsonl(raw)


def validate_records(records: list[tuple[int, dict]]) -> None:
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
        raise InputError("Girdi kayıtları hatalı:\n  " + "\n  ".join(errors))


def dump_jsonl_line(obj: dict) -> str:
    line = json.dumps(obj, ensure_ascii=False)
    # ensure_ascii=False U+2028/U+2029'u ham bırakır; splitlines() kullanan
    # okuyucular kaydı bölmesin diye yalnızca bu ikisi kaçışlı yazılır.
    return line.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def write_jsonl(path: str, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(dump_jsonl_line(row) + "\n")


def _git(*args) -> str | None:
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def git_state(files) -> dict:
    """Commit, commit'lenmemiş değişiklik ve koşuda kullanılan dosyaların git blob id'leri.

    Blob id'nin bir commit'teki dosyayla aynı olduğu `git ls-tree <commit> <yol>` ile
    doğrulanabilir.
    """
    status = _git("status", "--porcelain", "--untracked-files=no")
    return {
        "git_commit": _git("rev-parse", "HEAD"),
        "git_dirty": None if status is None else bool(status),
        "code_blobs": {path: _git("hash-object", path) for path in (p.replace("\\", "/") for p in files)},
    }


def check_paths(input_path: str, output_path: str, run_record: str) -> None:
    """Çıktı veya koşu kaydı girdinin üzerine yazacaksa model yüklenmeden durur."""
    src = os.path.realpath(input_path)
    for name, path in (("--output", output_path), ("koşu kaydı", run_record)):
        same = os.path.realpath(path) == src
        if not same and os.path.exists(path) and os.path.exists(input_path):
            same = os.path.samefile(path, input_path)
        if same:
            raise InputError(f"{name} girdiyle aynı dosyayı gösteriyor: {path} (girdi korunur, koşu yapılmadı)")


def hardware(device: str | None = None) -> dict:
    """Koşu kaydı için donanım: platform, CPU, torch'un gördüğü GPU ve CUDA/ROCm sürümü."""
    info = {"platform": platform.platform(), "machine": platform.machine(),
            "processor": platform.processor() or None, "device": device}
    try:
        import torch
    except ImportError:
        return info
    info["torch_cuda"] = getattr(torch.version, "cuda", None)
    info["torch_hip"] = getattr(torch.version, "hip", None)  # ROCm sürümü (ROCm wheel'inde dolu)
    try:
        info["gpu_count"] = torch.cuda.device_count() if torch.cuda.is_available() else 0
        # gpu: koşunun KULLANDIĞI GPU; cihaz cpu ise GPU olsa bile None.
        if info["gpu_count"] and device and str(device).startswith("cuda"):
            idx = torch.device(device).index
            info["gpu"] = torch.cuda.get_device_name(torch.cuda.current_device() if idx is None else idx)
        else:
            info["gpu"] = None
    except Exception:  # noqa: BLE001 - kayıt için en iyi çaba
        info["gpu"] = None
    return info


def versions() -> dict:
    out = {"python": platform.python_version()}
    for name in ("torch", "transformers", "huggingface_hub", "sentencepiece"):
        try:
            out[name] = __import__(name).__version__
        except Exception:  # noqa: BLE001 - kayıt için en iyi çaba
            out[name] = None
    return out
