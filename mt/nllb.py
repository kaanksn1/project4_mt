"""Ortak NLLB çağrısı (Kişi 3). Direct ve pivot rotaları bu modülü kullanır.

Hocanın baseline tablosuna göre:
- Tek many-to-many checkpoint: facebook/nllb-200-distilled-600M. Model ve
  revision configs/nllb.yaml'dan okunur; iki rota aynı dosyayı kullanır.
- Kaynak dil kodu tokenizer'a verilir (tokenizer.src_lang). Hedef dil kodu
  forced_bos_token_id ile ilk üretilen token olarak zorlanır.
- Dil kodları NLLB dil-yazı biçimindedir (deu_Latn, tur_Latn, eng_Latn).
  Kısa kod eşlemesi (tr -> tur_Latn) bilerek yapılmaz.

Ağırlıklar ve tokenizer, config'teki revision'ın Hugging Face snapshot
klasöründen yüklenir (huggingface_hub.snapshot_download). Yüklenen ağırlık
dosyasının ve tokenizer dosyalarının sha256'sı load_info(cfg) ile koşu kaydına
yazılır.

Pivot rotasının kullandığı arayüz (Kişi 4, PR #2):
  load_config(path), load_model(cfg) -> (model, tokenizer), load_info(cfg),
  translate(texts, src_lang, tgt_lang, cfg, model=None, tokenizer=None, truncated=None),
  check_lang_code_format(code), check_lang_code(tokenizer, code), LanguageCodeError
"""
from __future__ import annotations

import contextlib
import hashlib
import os
import re

# NLLB dil-yazı kodu biçimi: üç küçük harf + "_" + dört harfli yazı kodu.
LANG_CODE_RE = re.compile(r"^[a-z]{3}_[A-Z][a-z]{3}$")
# Revision tam bir commit hash'i olmalı; dal adı (main) zamanla başka ağırlığa işaret edebilir.
REVISION_RE = re.compile(r"^[0-9a-f]{40}$")

WEIGHTS_FILE = {True: "model.safetensors", False: "pytorch_model.bin"}
TOKENIZER_FILES = ("sentencepiece.bpe.model", "tokenizer.json", "tokenizer_config.json",
                   "special_tokens_map.json")
DEVICES = ("auto", "cpu", "cuda", "mps")

_CACHE: dict = {}
_LOAD_INFO: dict = {}


class LanguageCodeError(ValueError):
    """Bilinmeyen veya NLLB biçiminde olmayan dil kodu."""


class ConfigError(ValueError):
    """configs/nllb.yaml eksik veya hatalı."""


# ---------------------------------------------------------------- config

def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_config(cfg) -> dict:
    """Alanları ve türleri denetler; bütün hataları tek mesajda verir."""
    if not isinstance(cfg, dict):
        raise ConfigError("Config bir YAML sözlüğü olmalı")
    errors = []
    required = ("model", "revision", "use_safetensors", "num_beams", "max_new_tokens", "do_sample",
                "batch_size", "device", "seed")
    missing = [k for k in required if k not in cfg]
    if missing:
        errors.append(f"eksik alan: {', '.join(missing)}")
    if "model" in cfg and (not isinstance(cfg["model"], str) or not cfg["model"].strip()):
        errors.append("model boş olamaz")
    if "revision" in cfg and not (isinstance(cfg["revision"], str) and REVISION_RE.match(cfg["revision"])):
        errors.append(f"revision 40 karakterlik commit hash'i olmalı: {cfg['revision']!r}")
    for key in ("use_safetensors", "do_sample"):
        if key in cfg and not isinstance(cfg[key], bool):
            errors.append(f"{key} true/false olmalı: {cfg[key]!r}")
    for key in ("num_beams", "max_new_tokens", "batch_size"):
        if key in cfg and not (_is_int(cfg[key]) and cfg[key] >= 1):
            errors.append(f"{key} pozitif tam sayı olmalı: {cfg[key]!r}")
    if "seed" in cfg and not _is_int(cfg["seed"]):
        errors.append(f"seed tam sayı olmalı: {cfg['seed']!r}")
    if "device" in cfg and not (isinstance(cfg["device"], str)
                                and (cfg["device"] in DEVICES or cfg["device"].startswith("cuda:"))):
        errors.append(f"device şunlardan biri olmalı: {', '.join(DEVICES)}, cuda:N ({cfg['device']!r})")
    if errors:
        raise ConfigError("Config hatalı:\n  " + "\n  ".join(errors))
    return cfg


def load_config(path: str) -> dict:
    import yaml

    try:
        with open(path, "r", encoding="utf-8") as fh:
            cfg = yaml.safe_load(fh)
    except FileNotFoundError:
        raise ConfigError(f"Config dosyası bulunamadı: {path}") from None
    try:
        return validate_config(cfg)
    except ConfigError as exc:
        raise ConfigError(f"{exc} ({path})") from None


def decoding_settings(cfg: dict) -> dict:
    """Koşu kaydına yazılan, iki rotada ortak üretim ayarları."""
    return {"num_beams": cfg["num_beams"], "max_new_tokens": cfg["max_new_tokens"],
            "do_sample": cfg["do_sample"], "batch_size": cfg["batch_size"]}


# ---------------------------------------------------------------- dil kodları

def check_lang_code_format(code) -> None:
    """Model yüklenmeden önce yapılabilen biçim kontrolü."""
    if not isinstance(code, str) or not LANG_CODE_RE.match(code):
        raise LanguageCodeError(
            f"Dil kodu NLLB biçiminde değil: {code!r} (ör. deu_Latn, tur_Latn, eng_Latn). "
            "Kısa kod eşlemesi yapılmaz."
        )


def check_lang_code(tokenizer, code) -> int:
    """Kodu tokenizer'ın tanıdığını doğrular ve token id'sini döndürür."""
    check_lang_code_format(code)
    tok_id = tokenizer.convert_tokens_to_ids(code)
    if tok_id is None or tok_id == tokenizer.unk_token_id:
        raise LanguageCodeError(f"Tokenizer bu dil kodunu tanımıyor: {code!r}")
    return tok_id


# ---------------------------------------------------------------- model yükleme

def resolve_device(cfg: dict) -> str:
    device = cfg.get("device", "auto")
    if device != "auto":
        return device
    import torch

    return "cuda" if torch.cuda.is_available() else "cpu"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_snapshot(cfg: dict) -> str:
    """Config'teki revision'ın snapshot klasörünü indirir (veya önbellekten bulur).

    Yalnızca gereken dosyalar alınır: config/tokenizer JSON'ları, sentencepiece
    modeli ve use_safetensors'a göre tek ağırlık dosyası.
    """
    from huggingface_hub import snapshot_download

    weights = WEIGHTS_FILE[cfg["use_safetensors"]]
    path = snapshot_download(cfg["model"], revision=cfg["revision"],
                             allow_patterns=["*.json", "*.model", weights])
    if os.path.basename(os.path.normpath(path)) != cfg["revision"]:
        raise RuntimeError(f"Snapshot beklenen revision'a ait değil: {path} (beklenen: {cfg['revision']})")
    if not os.path.isfile(os.path.join(path, weights)):
        raise RuntimeError(f"{cfg['revision']} revision'ında {weights} yok "
                           f"(use_safetensors={cfg['use_safetensors']})")
    return path


def _snapshot_info(cfg: dict, snapshot_dir: str) -> dict:
    weights = WEIGHTS_FILE[cfg["use_safetensors"]]
    rev = cfg["revision"]
    return {
        "model": cfg["model"],
        "revision": rev,
        "use_safetensors": cfg["use_safetensors"],
        "weights": {"file": weights, "snapshot": rev, "cache_path": f"snapshots/{rev}/{weights}",
                    "sha256": sha256_file(os.path.join(snapshot_dir, weights))},
        "tokenizer_files": {name: sha256_file(os.path.join(snapshot_dir, name))
                            for name in TOKENIZER_FILES if os.path.isfile(os.path.join(snapshot_dir, name))},
    }


def _key(cfg: dict) -> tuple:
    return (cfg["model"], cfg["revision"], cfg["use_safetensors"])


def load_model(cfg: dict):
    """(model, tokenizer) döndürür. Aynı model/revision/cihaz için bir kez yükler."""
    device = resolve_device(cfg)
    key = (*_key(cfg), device)
    if key not in _CACHE:
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        torch.manual_seed(cfg["seed"])
        snapshot_dir = fetch_snapshot(cfg)
        tokenizer = AutoTokenizer.from_pretrained(snapshot_dir)
        model = AutoModelForSeq2SeqLM.from_pretrained(snapshot_dir, use_safetensors=cfg["use_safetensors"])
        model.to(device)
        model.eval()
        _CACHE[key] = (model, tokenizer)
        _LOAD_INFO[_key(cfg)] = _snapshot_info(cfg, snapshot_dir)
    return _CACHE[key]


def load_info(cfg: dict) -> dict | None:
    """load_model(cfg) ile yüklenen modelin revision, ağırlık ve tokenizer dosyası bilgisi."""
    return _LOAD_INFO.get(_key(cfg))


# ---------------------------------------------------------------- çeviri

def _no_grad():
    try:
        import torch
    except ImportError:  # testlerde sahte model/tokenizer ile torch gerekmez
        return contextlib.nullcontext()
    return torch.inference_mode()


def _check_source_tag(enc, src_id: int, src_lang: str) -> None:
    """Gerçek tokenizer'da her girdi satırının ilk token'ı kaynak dil kodu olmalı."""
    ids = enc.get("input_ids") if hasattr(enc, "get") else None
    if ids is None or not hasattr(ids, "tolist"):
        return  # sahte tokenizer
    bad = [i for i, row in enumerate(ids.tolist()) if not row or row[0] != src_id]
    if bad:
        raise RuntimeError(f"Tokenizer kaynak dil kodunu ({src_lang}) girdinin başına koymadı; "
                           f"batch içi satırlar: {bad}")


def translate(texts, src_lang, tgt_lang, cfg, model=None, tokenizer=None, truncated=None) -> list[str]:
    """texts listesini src_lang -> tgt_lang çevirir; sıra korunur.

    Her batch için tek model.generate çağrısı yapılır. Girdi kesilmez.
    truncated bir liste verilirse, max_new_tokens sınırına takılan (EOS üretmeden
    biten) çıktıların girdi sırasındaki indeksleri bu listeye eklenir.
    """
    texts = list(texts)
    for i, text in enumerate(texts):
        if not isinstance(text, str):
            raise TypeError(f"{i}. girdi metin değil: {type(text).__name__}")
    if model is None or tokenizer is None:
        model, tokenizer = load_model(cfg)
    src_id = check_lang_code(tokenizer, src_lang)
    forced_bos = check_lang_code(tokenizer, tgt_lang)
    if not texts:
        return []

    batch_size = cfg["batch_size"]
    eos_id = getattr(tokenizer, "eos_token_id", None)
    outputs: list[str] = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]
        tokenizer.src_lang = src_lang  # her batch'te yeniden ayarlanır
        # truncation yok: kaynak metnin bir kısmı sessizce kaybolmasın.
        enc = tokenizer(batch, return_tensors="pt", padding=True)
        _check_source_tag(enc, src_id, src_lang)
        enc = enc.to(model.device)
        with _no_grad():
            generated = model.generate(
                **enc,
                forced_bos_token_id=forced_bos,
                num_beams=cfg["num_beams"],
                max_new_tokens=cfg["max_new_tokens"],
                do_sample=cfg["do_sample"],
            )
        if truncated is not None and eos_id is not None and hasattr(generated, "tolist"):
            # NLLB'de decoder_start_token_id == eos_token_id; ilk token atlanır.
            for k, row in enumerate(generated.tolist()):
                if eos_id not in row[1:]:
                    truncated.append(start + k)
        decoded = tokenizer.batch_decode(generated, skip_special_tokens=True)
        if len(decoded) != len(batch):
            raise RuntimeError(f"Model {len(batch)} girdi için {len(decoded)} çıktı döndürdü")
        outputs.extend(decoded)
    return outputs
