"""Ortak NLLB çağrısı ve direct rota testleri.

Gerçek model gerekmez; gerçek modelle duman testi yalnızca RUN_SLOW=1 ile çalışır.
Çalıştırma (repo kökünden):  python -m unittest discover -s mt/tests -t .
"""
import io
import json
import os
import random
import tempfile
import unittest
from contextlib import redirect_stderr
from unittest import mock

from mt import direct, nllb, records

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG = os.path.join(ROOT, "configs", "nllb.yaml")
CFG = {"model": "fake", "revision": "0" * 40, "use_safetensors": False, "num_beams": 4,
       "max_new_tokens": 256, "do_sample": False, "batch_size": 2, "device": "cpu", "seed": 42}


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def read_jsonl_rows(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def rec(eid, src, **extra):
    d = {"example_id": eid, "source_text": src}
    d.update(extra)
    return d


def recs(*items):
    return list(enumerate(items, start=1))


SAMPLE = recs(rec("d-1", "Der Bus hält heute nicht am Campus."), rec("d-2", "Die Tür ist offen."),
              rec("d-3", "Morgen gibt es keinen Unterricht.", target_text="gizli referans", split="test"))


class FakeTranslate:
    """Her çağrıyı kaydeden, metne göre belirlenimci sahte çeviri."""

    def __init__(self, pad=False, cut=()):
        self.calls = []
        self.pad = pad
        self.cut = list(cut)

    def __call__(self, texts, src_lang, tgt_lang, cfg, model=None, tokenizer=None, truncated=None):
        texts = list(texts)
        self.calls.append({"texts": texts, "src": src_lang, "tgt": tgt_lang, "model": model,
                           "tokenizer": tokenizer})
        if truncated is not None:
            truncated.extend(self.cut)
        out = [f"{tgt_lang}({t})" for t in texts]
        return [f"  {o} \n" for o in out] if self.pad else out


# ---------------------------------------------------------------- sahte model / tokenizer

class Ids(list):
    """torch tensörünün .tolist()'ini taklit eder."""

    def tolist(self):
        return [list(r) for r in self]


class FakeEncoding(dict):
    def to(self, device):
        return self


class FakeTokenizer:
    """Gerçek NLLB tokenizer gibi: girdinin başına src_lang kodunu koyar."""
    unk_token_id = 3
    eos_token_id = 2
    known = {"tur_Latn": 10, "eng_Latn": 11, "deu_Latn": 12}

    def __init__(self, add_src_tag=True):
        self.src_lang = None
        self.seen_src_lang = []
        self.add_src_tag = add_src_tag

    def convert_tokens_to_ids(self, token):
        return self.known.get(token, self.unk_token_id)

    def __call__(self, batch, return_tensors=None, padding=None, **kwargs):
        assert "truncation" not in kwargs, "girdi kesilmemeli"
        self.seen_src_lang.append(self.src_lang)
        tag = [self.known[self.src_lang]] if self.add_src_tag else []
        return FakeEncoding(input_ids=Ids(tag + [100 + len(t), 2] for t in batch), texts=list(batch))

    def batch_decode(self, generated, skip_special_tokens=True):
        return [row["text"] for row in generated]


class FakeModel:
    device = "cpu"

    def __init__(self, long_words=()):
        self.kwargs = []
        self.long_words = long_words

    def generate(self, input_ids=None, texts=None, **kwargs):
        self.kwargs.append(kwargs)
        out = []
        for t in texts:
            # [decoder_start(=eos 2), hedef dil, ..., eos]; sınıra takılırsa eos yok
            eos = [] if any(w in t for w in self.long_words) else [2]
            out.append({"text": f"<{kwargs['forced_bos_token_id']}>{t}",
                        "ids": [2, kwargs["forced_bos_token_id"], 50, *eos]})
        return Rows(out)


class Rows(list):
    def tolist(self):
        return [r["ids"] for r in self]


# ---------------------------------------------------------------- config

class ConfigTests(unittest.TestCase):
    def test_repo_config_is_valid_and_matches_baseline(self):
        cfg = nllb.load_config(CONFIG)
        self.assertEqual(cfg["model"], "facebook/nllb-200-distilled-600M")
        self.assertEqual(cfg["num_beams"], 4)
        self.assertIs(cfg["do_sample"], False)
        self.assertRegex(cfg["revision"], r"^[0-9a-f]{40}$")

    def test_all_errors_reported_together(self):
        bad = dict(CFG, revision="main", num_beams=0, do_sample="no", device="gpu")
        del bad["seed"]
        with self.assertRaises(nllb.ConfigError) as ctx:
            nllb.validate_config(bad)
        msg = str(ctx.exception)
        for part in ("seed", "revision", "num_beams", "do_sample", "device"):
            self.assertIn(part, msg)

    def test_bool_is_not_an_int(self):
        with self.assertRaises(nllb.ConfigError):
            nllb.validate_config(dict(CFG, batch_size=True))

    def test_cuda_index_allowed(self):
        nllb.validate_config(dict(CFG, device="cuda:0"))

    def test_decoding_settings(self):
        self.assertEqual(nllb.decoding_settings(CFG),
                         {"num_beams": 4, "max_new_tokens": 256, "do_sample": False, "batch_size": 2})


# ---------------------------------------------------------------- ortak NLLB çağrısı

class TranslateTests(unittest.TestCase):
    def test_tags_decoding_and_order(self):
        model, tok = FakeModel(), FakeTokenizer()
        texts = [f"s{i}" for i in range(5)]
        out = nllb.translate(texts, "deu_Latn", "tur_Latn", CFG, model=model, tokenizer=tok)
        self.assertEqual(out, [f"<10>s{i}" for i in range(5)])
        self.assertEqual(len(model.kwargs), 3)  # batch_size=2 -> 3 generate çağrısı
        self.assertEqual(tok.seen_src_lang, ["deu_Latn"] * 3)  # kaynak kod tokenizer'a
        for kw in model.kwargs:
            self.assertEqual((kw["forced_bos_token_id"], kw["num_beams"], kw["max_new_tokens"], kw["do_sample"]),
                             (10, 4, 256, False))  # hedef kod forced_bos_token_id ile
            self.assertNotIn("max_length", kw)

    def test_truncated_indices_across_batches(self):
        cut = []
        nllb.translate(["ok1", "long1", "ok2", "long2", "long3"], "deu_Latn", "tur_Latn", CFG,
                       model=FakeModel(long_words=("long",)), tokenizer=FakeTokenizer(), truncated=cut)
        self.assertEqual(cut, [1, 3, 4])

    def test_source_tag_missing_is_an_error(self):
        with self.assertRaisesRegex(RuntimeError, "kaynak dil kodunu"):
            nllb.translate(["x"], "deu_Latn", "tur_Latn", CFG, model=FakeModel(),
                           tokenizer=FakeTokenizer(add_src_tag=False))

    def test_unknown_and_short_codes(self):
        for src, tgt in (("deu_Latn", "xxx_Latn"), ("de", "tur_Latn"), ("deu_Latn", "TUR_latn")):
            with self.subTest(src=src, tgt=tgt), self.assertRaises(nllb.LanguageCodeError):
                nllb.translate(["x"], src, tgt, CFG, model=FakeModel(), tokenizer=FakeTokenizer())

    def test_non_string_input(self):
        with self.assertRaises(TypeError):
            nllb.translate(["ok", None], "deu_Latn", "tur_Latn", CFG, model=FakeModel(), tokenizer=FakeTokenizer())

    def test_empty_list(self):
        model = FakeModel()
        self.assertEqual(nllb.translate([], "deu_Latn", "tur_Latn", CFG, model=model, tokenizer=FakeTokenizer()), [])
        self.assertEqual(model.kwargs, [])


# ---------------------------------------------------------------- direct rota

class DirectRouteTests(unittest.TestCase):
    def test_single_call_with_source_text_only(self):
        fake = FakeTranslate()
        info = {}
        sentinel_model, sentinel_tok = object(), object()
        direct.run_direct(SAMPLE, "deu_Latn", "tur_Latn", CFG, model=sentinel_model, tokenizer=sentinel_tok,
                          translate_fn=fake, info=info)
        self.assertEqual(len(fake.calls), 1)
        call = fake.calls[0]
        self.assertEqual((call["src"], call["tgt"]), ("deu_Latn", "tur_Latn"))
        self.assertEqual(call["texts"], [r["source_text"] for _, r in SAMPLE])
        self.assertNotIn("gizli referans", " ".join(call["texts"]))
        self.assertIs(call["model"], sentinel_model)
        self.assertIs(call["tokenizer"], sentinel_tok)
        self.assertEqual(info["translate_calls"], 1)

    def test_output_fields_and_strip(self):
        rows = direct.run_direct(SAMPLE, "deu_Latn", "tur_Latn", CFG, translate_fn=FakeTranslate(pad=True))
        for row in rows:
            self.assertEqual(set(row), {"example_id", "prediction_text"})
            self.assertEqual(row["prediction_text"], row["prediction_text"].strip())
        self.assertEqual(rows[1]["prediction_text"], "tur_Latn(Die Tür ist offen.)")

    def test_shuffled_rows_keep_their_translations(self):
        items = [rec(f"x-{i}", f"Satz {i}") for i in range(20)]
        random.Random(7).shuffle(items)
        rows = direct.run_direct(recs(*items), "deu_Latn", "tur_Latn", CFG, translate_fn=FakeTranslate())
        self.assertEqual([r["example_id"] for r in rows], [r["example_id"] for r in items])
        for row in rows:
            self.assertEqual(row["prediction_text"], f"tur_Latn(Satz {row['example_id'][2:]})")

    def test_both_directions(self):
        for src, tgt in (("deu_Latn", "tur_Latn"), ("tur_Latn", "deu_Latn")):
            fake = FakeTranslate()
            direct.run_direct(SAMPLE, src, tgt, CFG, translate_fn=fake)
            self.assertEqual((fake.calls[0]["src"], fake.calls[0]["tgt"]), (src, tgt))

    def test_truncated_ids(self):
        info = {}
        direct.run_direct(SAMPLE, "deu_Latn", "tur_Latn", CFG, translate_fn=FakeTranslate(cut=[2, 0]), info=info)
        self.assertEqual(info["truncated"], ["d-1", "d-3"])

    def test_end_to_end_with_fake_model(self):
        rows = direct.run_direct(SAMPLE, "deu_Latn", "tur_Latn", CFG, model=FakeModel(), tokenizer=FakeTokenizer())
        self.assertEqual([r["prediction_text"] for r in rows], [f"<10>{r['source_text']}" for _, r in SAMPLE])

    def test_empty_outputs_reported_not_dropped(self):
        def blank_second(texts, *a, **k):
            return ["a", " ", "c"]

        rows = direct.run_direct(SAMPLE, "deu_Latn", "tur_Latn", CFG, translate_fn=blank_second)
        self.assertEqual(len(rows), 3)
        self.assertEqual(direct.empty_outputs(rows), ["d-2"])

    def test_wrong_output_count_stops(self):
        with self.assertRaises(RuntimeError):
            direct.run_direct(SAMPLE, "deu_Latn", "tur_Latn", CFG, translate_fn=lambda t, *a, **k: ["x"])


class DirectStopTests(unittest.TestCase):
    def assertStops(self, items, src="deu_Latn", tgt="tur_Latn", msg=None):
        fake = FakeTranslate()
        with self.assertRaises(records.InputError) as ctx:
            direct.run_direct(items, src, tgt, CFG, translate_fn=fake)
        self.assertEqual(fake.calls, [], "hata varken çeviri çağrılmamalı")
        if msg:
            self.assertIn(msg, str(ctx.exception))

    def test_missing_blank_nonstring_duplicate_id(self):
        self.assertStops(recs({"source_text": "a"}), msg="example_id eksik")
        self.assertStops(recs(rec(" ", "a")), msg="example_id boş")
        self.assertStops(recs(rec(5, "a")), msg="metin değil")
        self.assertStops(recs(rec("a", "x"), rec("a", "y")), msg="yineleniyor")

    def test_missing_or_empty_source(self):
        self.assertStops(recs({"example_id": "a"}), msg="source_text")
        self.assertStops(recs(rec("a", "  ")), msg="source_text")

    def test_language_settings(self):
        self.assertStops(SAMPLE, src="de", msg="kaynak")
        self.assertStops(SAMPLE, tgt="tr", msg="hedef")
        self.assertStops(SAMPLE, src="tur_Latn", tgt="tur_Latn", msg="aynı")

    def test_all_errors_reported_together(self):
        with self.assertRaises(records.InputError) as ctx:
            records.validate_records(recs({"source_text": "a"}, rec("b", ""), rec("c", "x"), rec("c", "y")))
        msg = str(ctx.exception)
        for part in ("satır 1", "satır 2", "satır 4"):
            self.assertIn(part, msg)


class JsonlTests(unittest.TestCase):
    def test_u2028_inside_text_is_one_record(self):
        raw = json.dumps(rec("a", "satır ayırıcı"), ensure_ascii=False).encode() + b"\n"
        self.assertEqual(len(records.parse_jsonl(raw)), 1)

    def test_crlf_and_no_final_newline(self):
        raw = b'{"example_id": "a", "source_text": "x"}\r\n{"example_id": "b", "source_text": "y"}'
        self.assertEqual([r["example_id"] for _, r in records.parse_jsonl(raw)], ["a", "b"])

    def test_bad_lines_stop(self):
        with self.assertRaises(records.InputError) as ctx:
            records.parse_jsonl(b'{"example_id": "a", "source_text": "x"}\n\n{bozuk\n[1]\n')
        for part in ("satır 2", "satır 3", "satır 4"):
            self.assertIn(part, str(ctx.exception))

    def test_empty_file_and_missing_file(self):
        with self.assertRaises(records.InputError):
            records.parse_jsonl(b"")
        with self.assertRaisesRegex(records.InputError, "bulunamadı"):
            records.read_jsonl(os.path.join(ROOT, "yok", "girdi.jsonl"))

    def test_write_roundtrip_keeps_unicode(self):
        rows = [{"example_id": "a", "prediction_text": "Çocuk parası başvurusu"}]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.jsonl")
            records.write_jsonl(path, rows)
            raw = read_bytes(path)
        self.assertIn("Çocuk".encode(), raw)
        self.assertEqual(len(raw.splitlines()), 1)
        self.assertEqual(json.loads(raw)["prediction_text"], rows[0]["prediction_text"])


class MainTests(unittest.TestCase):
    """CLI: girdi -> çıktı + koşu kaydı (load_model sahte modelle değiştirilir)."""

    def run_main(self, tmp, lines, src="deu_Latn", tgt="tur_Latn"):
        inp = os.path.join(tmp, "in.jsonl")
        with open(inp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines))
        out = os.path.join(tmp, "runs", "out.jsonl")
        err = io.StringIO()
        with mock.patch.object(nllb, "load_model", return_value=(FakeModel(), FakeTokenizer())) as lm, \
                mock.patch.object(nllb, "load_info", return_value={"weights": {"file": "pytorch_model.bin"}}), \
                redirect_stderr(err):
            code = direct.main(["--config", CONFIG, "--input", inp, "--output", out, "--src", src, "--tgt", tgt])
        return code, out, err.getvalue(), lm

    def test_writes_output_and_run_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _, _ = self.run_main(tmp, [rec("b", "Zwei."), rec("a", "Eins.")])
            self.assertEqual(code, 0)
            rows = read_jsonl_rows(out)
            run = read_json(direct.run_record_path(out))
        self.assertEqual(rows, [{"example_id": "b", "prediction_text": "<10>Zwei."},
                                {"example_id": "a", "prediction_text": "<10>Eins."}])
        self.assertEqual((run["route"], run["src_lang"], run["tgt_lang"]), ("direct", "deu_Latn", "tur_Latn"))
        self.assertEqual(run["translate_calls"], 1)
        self.assertEqual(run["n_records"], 2)
        self.assertEqual(run["decoding"]["num_beams"], 4)
        self.assertEqual(run["model"], "facebook/nllb-200-distilled-600M")
        self.assertEqual(run["weights_loaded"], {"file": "pytorch_model.bin"})
        for key in ("seed", "started_at", "finished_at", "command", "input_sha256", "output_sha256",
                    "git_commit", "code_blobs", "versions", "truncated", "empty_outputs"):
            self.assertIn(key, run)

    def test_bad_input_stops_before_model_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, err, lm = self.run_main(tmp, [rec("a", "x"), rec("a", "y")])
            self.assertEqual(code, 2)
            self.assertFalse(os.path.exists(out))
        self.assertIn("DURDUR", err)
        lm.assert_not_called()

    def test_run_record_has_result_type_and_hardware(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _, _ = self.run_main(tmp, [rec("a", "Eins.")])
            run = read_json(direct.run_record_path(out))
        self.assertEqual(code, 0)
        self.assertEqual(run["result_type"], "pretrained_inference")
        for key in ("platform", "machine", "device"):
            self.assertIn(key, run["hardware"])

    def test_hardware_gpu_only_when_used(self):
        import sys
        import types

        class Cuda:
            is_available = staticmethod(lambda: True)
            device_count = staticmethod(lambda: 1)
            current_device = staticmethod(lambda: 0)
            get_device_name = staticmethod(lambda i: "AMD Radeon RX 7900 XTX")

        class Dev:
            def __init__(self, d):
                self.index = int(d.split(":")[1]) if ":" in d else None

        fake = types.SimpleNamespace(cuda=Cuda, device=Dev,
                                     version=types.SimpleNamespace(cuda=None, hip="7.2.1"))
        with mock.patch.dict(sys.modules, {"torch": fake}):
            gpu = records.hardware("cuda:0")
            cpu = records.hardware("cpu")
        self.assertEqual((gpu["gpu"], gpu["torch_hip"], gpu["gpu_count"]), ("AMD Radeon RX 7900 XTX", "7.2.1", 1))
        self.assertEqual((cpu["gpu"], cpu["gpu_count"]), (None, 1))

    def test_output_same_as_input_stops_and_keeps_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            inp = os.path.join(tmp, "in.jsonl")
            original = json.dumps(rec("a", "Eins."), ensure_ascii=False) + "\n"
            with open(inp, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(original)
            err = io.StringIO()
            for out in (inp, os.path.join(tmp, ".", "in.jsonl"), os.path.join(tmp, "in.run.json")):
                if out.endswith(".run.json"):  # koşu kaydı girdinin üstüne yazılacaksa
                    os.rename(inp, out)
                    inp_now, out_now = out, os.path.join(tmp, "in.jsonl")
                else:
                    inp_now, out_now = inp, out
                with mock.patch.object(nllb, "load_model") as lm, redirect_stderr(err):
                    code = direct.main(["--config", CONFIG, "--input", inp_now, "--output", out_now,
                                        "--src", "deu_Latn", "--tgt", "tur_Latn"])
                self.assertEqual(code, 2)
                lm.assert_not_called()
                with open(inp_now, encoding="utf-8") as fh:
                    self.assertEqual(fh.read(), original)
        self.assertIn("girdiyle aynı dosyayı", err.getvalue())

    def test_missing_config_stops_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            inp = os.path.join(tmp, "in.jsonl")
            with open(inp, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(rec("a", "x")) + "\n")
            err = io.StringIO()
            with mock.patch.object(nllb, "load_model") as lm, redirect_stderr(err):
                code = direct.main(["--config", os.path.join(tmp, "yok.yaml"), "--input", inp,
                                    "--output", os.path.join(tmp, "o.jsonl"), "--src", "deu_Latn", "--tgt", "tur_Latn"])
        self.assertEqual(code, 2)
        self.assertIn("Config dosyası bulunamadı", err.getvalue())
        lm.assert_not_called()

    def test_bad_language_code_stops_before_model_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _, err, lm = self.run_main(tmp, [rec("a", "x")], tgt="tr")
        self.assertEqual(code, 2)
        self.assertIn("hedef", err)
        lm.assert_not_called()


# ---------------------------------------------------------------- gerçek model

class GenerateSpy:
    """Gerçek modeli sarar; generate çağrılarının girdi ve çıktı token'larını kaydeder."""

    def __init__(self, model):
        self.model = model
        self.device = model.device
        self.calls = []

    def generate(self, **kwargs):
        out = self.model.generate(**kwargs)
        self.calls.append({"input_ids": kwargs["input_ids"].tolist(), "output_ids": out.tolist(),
                           "forced_bos_token_id": kwargs["forced_bos_token_id"]})
        return out


# Hugging Face'teki pytorch_model.bin'in LFS sha256'sı (revision f8d333a0).
HUB_WEIGHTS_SHA256 = "c266c2cfd19758b6d09c1fc31ecdf1e485509035f6b51dfe84f1ada83eefcc42"


@unittest.skipUnless(os.environ.get("RUN_SLOW") == "1", "gerçek model duman testi: RUN_SLOW=1 ile çalışır")
class SmokeTest(unittest.TestCase):
    def test_real_model_both_directions(self):
        cfg = nllb.load_config(CONFIG)
        model, tok = nllb.load_model(cfg)
        info = nllb.load_info(cfg)
        self.assertEqual(info["weights"]["snapshot"], cfg["revision"])
        self.assertEqual(info["weights"]["file"], "pytorch_model.bin")
        self.assertEqual(info["weights"]["sha256"], HUB_WEIGHTS_SHA256)

        tid = tok.convert_tokens_to_ids
        cases = [("deu_Latn", "tur_Latn", ["Die Tür ist offen.", "Der Bus hält heute nicht am Campus."]),
                 ("tur_Latn", "deu_Latn", ["Kapı açık.", "Servis bugün kampüse uğramayacak."])]
        for src, tgt, texts in cases:
            with self.subTest(src=src, tgt=tgt):
                spy = GenerateSpy(model)
                items = recs(*(rec(f"s-{i}", t) for i, t in enumerate(texts)))
                info_run = {}
                rows = direct.run_direct(items, src, tgt, cfg, model=spy, tokenizer=tok, info=info_run)
                self.assertEqual([r["example_id"] for r in rows], ["s-0", "s-1"])
                self.assertTrue(all(r["prediction_text"] for r in rows))
                self.assertEqual(len(spy.calls), 1, "iki cümle tek generate çağrısında (batch_size >= 2)")
                call = spy.calls[0]
                self.assertEqual({ids[0] for ids in call["input_ids"]}, {tid(src)}, "ilk girdi token'ı kaynak dil")
                self.assertEqual(call["forced_bos_token_id"], tid(tgt))
                self.assertEqual({ids[1] for ids in call["output_ids"]}, {tid(tgt)}, "ilk üretilen token hedef dil")
                self.assertEqual(info_run["truncated"], [])


if __name__ == "__main__":
    unittest.main()
