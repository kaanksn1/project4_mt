"""Pivot rotası testleri (gerçek model yok; duman testi yalnızca RUN_SLOW=1 ile).

Çalıştırma (repo kökünden):  python -m unittest discover -s mt/tests -t .
"""
import json
import os
import random
import tempfile
import unittest

from mt import diagnose, direct, nllb, pivot

CFG = {"model": "fake", "num_beams": 4, "max_new_tokens": 256, "do_sample": False, "batch_size": 2,
       "device": "cpu", "seed": 42}


class FakeTranslate:
    """Her çağrıyı kaydeden, metne göre belirlenimci sahte çeviri."""

    def __init__(self, pad=False):
        self.calls = []
        self.pad = pad  # True: çıktıya boşluk ekle (strip kontrolü için)

    def __call__(self, texts, src_lang, tgt_lang, cfg, model=None, tokenizer=None, truncated=None):
        texts = list(texts)
        self.calls.append({"texts": texts, "src": src_lang, "tgt": tgt_lang, "model": model, "tokenizer": tokenizer})
        out = [f"{tgt_lang}({t})" for t in texts]
        return [f"  {o} \n" for o in out] if self.pad else out


def rec(eid, src, **extra):
    d = {"example_id": eid, "source_text": src}
    d.update(extra)
    return d


def records(*recs):
    return list(enumerate(recs, start=1))


SAMPLE = records(rec("t-1", "Servis bugün kampüse uğramayacak."), rec("t-2", "Kapı açık."),
                 rec("t-3", "Yarın ders yok.", target_text="ignored", split="test"))


class CallOrderTests(unittest.TestCase):
    def test_two_calls_in_order_with_same_model(self):
        fake = FakeTranslate()
        model, tok = object(), object()
        pivot.run_pivot(SAMPLE, "tur_Latn", "deu_Latn", CFG, model=model, tokenizer=tok, translate_fn=fake)
        self.assertEqual(len(fake.calls), 2)
        self.assertEqual((fake.calls[0]["src"], fake.calls[0]["tgt"]), ("tur_Latn", "eng_Latn"))
        self.assertEqual((fake.calls[1]["src"], fake.calls[1]["tgt"]), ("eng_Latn", "deu_Latn"))
        for call in fake.calls:  # iki adımda aynı nesneler
            self.assertIs(call["model"], model)
            self.assertIs(call["tokenizer"], tok)

    def test_first_call_gets_only_source_text(self):
        fake = FakeTranslate()
        pivot.run_pivot(SAMPLE, "tur_Latn", "deu_Latn", CFG, translate_fn=fake)
        self.assertEqual(fake.calls[0]["texts"], [r["source_text"] for _, r in SAMPLE])

    def test_second_input_is_first_output(self):
        fake = FakeTranslate()
        rows = pivot.run_pivot(SAMPLE, "tur_Latn", "deu_Latn", CFG, translate_fn=fake)
        first_out = [f"eng_Latn({r['source_text']})" for _, r in SAMPLE]
        self.assertEqual(fake.calls[1]["texts"], first_out)
        self.assertEqual([r[pivot.INTERMEDIATE_FIELD] for r in rows], first_out)

    def test_only_strip_between_steps(self):
        fake = FakeTranslate(pad=True)
        rows = pivot.run_pivot(SAMPLE, "tur_Latn", "deu_Latn", CFG, translate_fn=fake)
        self.assertEqual(fake.calls[1]["texts"], [f"eng_Latn({r['source_text']})" for _, r in SAMPLE])
        self.assertEqual(rows[0]["prediction_text"], "deu_Latn(eng_Latn(Servis bugün kampüse uğramayacak.))")


class IdentityTests(unittest.TestCase):
    def test_shuffled_rows_keep_their_translations(self):
        recs = [rec(f"id-{i}", f"cümle {i}") for i in range(20)]
        base = pivot.run_pivot(records(*recs), "tur_Latn", "deu_Latn", CFG, translate_fn=FakeTranslate())
        shuffled = recs[:]
        random.Random(7).shuffle(shuffled)
        rows = pivot.run_pivot(records(*shuffled), "tur_Latn", "deu_Latn", CFG, translate_fn=FakeTranslate())
        self.assertEqual([r["example_id"] for r in rows], [r["example_id"] for r in shuffled])  # sıra = girdi
        self.assertEqual({r["example_id"]: r for r in rows}, {r["example_id"]: r for r in base})
        for r, src in zip(rows, shuffled):
            self.assertEqual(r["prediction_text"], f"deu_Latn(eng_Latn({src['source_text']}))")

    def test_format_matches_direct_plus_intermediate(self):
        """Kişi 3'ün direct rotasıyla (mt.direct.run_direct) aynı kimlikler, aynı sıra; tek ek alan ara metin."""
        rows = pivot.run_pivot(SAMPLE, "tur_Latn", "deu_Latn", CFG, translate_fn=FakeTranslate())
        direct_rows = direct.run_direct(SAMPLE, "tur_Latn", "deu_Latn", CFG, translate_fn=FakeTranslate())
        self.assertEqual([r["example_id"] for r in rows], [r["example_id"] for r in direct_rows])
        self.assertEqual([r["example_id"] for r in rows], [r["example_id"] for _, r in SAMPLE])
        for p, d in zip(rows, direct_rows):
            self.assertTrue(set(d) <= set(p))
            self.assertEqual(set(p) - set(d), {pivot.INTERMEDIATE_FIELD})


class StopTests(unittest.TestCase):
    def assertStops(self, recs, src="tur_Latn", tgt="deu_Latn", msg=None):
        fake = FakeTranslate()
        with self.assertRaises(pivot.PivotInputError) as ctx:
            pivot.run_pivot(recs, src, tgt, CFG, translate_fn=fake)
        self.assertEqual(fake.calls, [], "hata modelden önce yakalanmalı")
        if msg:
            self.assertIn(msg, str(ctx.exception))

    def test_missing_id(self):
        self.assertStops(records({"source_text": "x"}), msg="eksik")

    def test_blank_id(self):
        self.assertStops(records(rec("  ", "x")), msg="example_id boş")

    def test_non_string_id(self):
        self.assertStops(records({"example_id": 7, "source_text": "x"}), msg="example_id metin değil (int: 7)")

    def test_duplicate_id(self):
        self.assertStops(records(rec("a", "x"), rec("a", "y")), msg="yineleniyor")

    def test_empty_source(self):
        self.assertStops(records(rec("a", "x"), rec("b", "   ")), msg="source_text")

    def test_missing_source(self):
        self.assertStops(records({"example_id": "a"}), msg="source_text")

    def test_english_source(self):
        self.assertStops(SAMPLE, src="eng_Latn", msg="kaynak dil eng_Latn")

    def test_english_target(self):
        self.assertStops(SAMPLE, tgt="eng_Latn", msg="hedef dil eng_Latn")

    def test_same_src_tgt(self):
        self.assertStops(SAMPLE, src="deu_Latn", tgt="deu_Latn", msg="aynı")

    def test_short_code_rejected(self):
        self.assertStops(SAMPLE, src="tr", msg="NLLB biçiminde değil")

    def test_all_errors_reported_together(self):
        with self.assertRaises(pivot.PivotInputError) as ctx:
            pivot.validate_records(records(rec("a", ""), rec("a", "x"), {"source_text": "y"}))
        msg = str(ctx.exception)
        self.assertEqual(len(msg.splitlines()) - 1, 3)  # başlık + her hata için bir satır
        for part in ("satır 1: source_text", "satır 2: example_id 'a' yineleniyor", "satır 3: example_id eksik"):
            self.assertIn(part, msg)


class RunRecordTests(unittest.TestCase):
    """Ağırlık bilgisi koşu kaydına load_info(cfg) üzerinden yazılır (log çözücü yok)."""

    LOAD_INFO = {"weights": {"file": "pytorch_model.bin", "snapshot": "f" * 40,
                             "cache_path": f"snapshots/{'f' * 40}/pytorch_model.bin", "sha256": "a" * 64},
                 "tokenizer_files": {"tokenizer.json": "b" * 64}}

    def test_run_record_has_weights_tokenizer_and_shared_decoding(self):
        with tempfile.TemporaryDirectory() as d:
            inp, out = os.path.join(d, "in.jsonl"), os.path.join(d, "out.jsonl")
            for path in (inp, out):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write("{}\n")

            class Args:
                config, input, output, src, tgt = "configs/nllb.yaml", inp, out, "tur_Latn", "deu_Latn"

            cfg = dict(CFG, revision="f" * 40, use_safetensors=False)
            rec = pivot.build_run_record(Args, cfg, "cpu", 1, "t0", load_info=self.LOAD_INFO,
                                         truncation={"step1_to_eng": [], "step2_to_tgt": []})
        self.assertEqual(rec["weights_loaded"], self.LOAD_INFO["weights"])
        self.assertEqual(rec["tokenizer_files"], self.LOAD_INFO["tokenizer_files"])
        self.assertEqual(rec["model_revision"], "f" * 40)
        self.assertEqual(rec["decoding"], nllb.decoding_settings(cfg))  # direct ile aynı fonksiyon
        self.assertNotIn("max_length", rec["decoding"])

    def test_bad_config_stops_with_message(self):
        with tempfile.TemporaryDirectory() as d:
            cfg_path = os.path.join(d, "bad.yaml")
            with open(cfg_path, "w", encoding="utf-8") as fh:
                fh.write("model: facebook/nllb-200-distilled-600M\nmax_length: 256\n")
            out = os.path.join(d, "out.jsonl")
            code = pivot.main(["--config", cfg_path, "--input", "x.jsonl", "--output", out,
                               "--src", "tur_Latn", "--tgt", "deu_Latn"])
            self.assertEqual(code, 2)
            self.assertFalse(os.path.exists(out))


class SafetyAndRecordTests(unittest.TestCase):
    """İki incelemeden: result_type/donanım, girdi koruması, eksik dosyalar."""

    def _input(self, d):
        inp = os.path.join(d, "in.jsonl")
        original = json.dumps({"example_id": "a", "source_text": "Kapı açık."}, ensure_ascii=False) + "\n"
        with open(inp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(original)
        return inp, original

    def _main(self, *args):
        from contextlib import redirect_stderr
        import io
        from unittest import mock
        err = io.StringIO()
        with mock.patch.object(nllb, "load_model") as lm, redirect_stderr(err):
            code = pivot.main(list(args))
        return code, err.getvalue(), lm

    def test_output_same_as_input_stops_and_keeps_input(self):
        with tempfile.TemporaryDirectory() as d:
            inp, original = self._input(d)
            for out in (inp, os.path.join(d, ".", "in.jsonl")):
                code, err, lm = self._main("--config", "configs/nllb.yaml", "--input", inp, "--output", out,
                                           "--src", "tur_Latn", "--tgt", "deu_Latn")
                self.assertEqual(code, 2)
                self.assertIn("girdiyle aynı dosyayı", err)
                lm.assert_not_called()
                with open(inp, encoding="utf-8") as fh:
                    self.assertEqual(fh.read(), original)

    def test_missing_input_and_config_stop_cleanly(self):
        with tempfile.TemporaryDirectory() as d:
            inp, _ = self._input(d)
            out = os.path.join(d, "o.jsonl")
            code, err, lm = self._main("--config", "configs/nllb.yaml", "--input", os.path.join(d, "yok.jsonl"),
                                       "--output", out, "--src", "tur_Latn", "--tgt", "deu_Latn")
            self.assertEqual(code, 2)
            self.assertIn("Girdi dosyası bulunamadı", err)
            code, err, lm2 = self._main("--config", os.path.join(d, "yok.yaml"), "--input", inp,
                                        "--output", out, "--src", "tur_Latn", "--tgt", "deu_Latn")
            self.assertEqual(code, 2)
            self.assertIn("Config dosyası bulunamadı", err)
            lm.assert_not_called()
            lm2.assert_not_called()

    def test_record_has_result_type_hardware_and_same_versions_as_direct(self):
        with tempfile.TemporaryDirectory() as d:
            inp, out = os.path.join(d, "in.jsonl"), os.path.join(d, "out.jsonl")
            for path in (inp, out):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write("{}\n")

            class Args:
                config, input, output, src, tgt = "configs/nllb.yaml", inp, out, "tur_Latn", "deu_Latn"
                result_type = "pretrained_inference"

            cfg = dict(CFG, revision="f" * 40, use_safetensors=False)
            rec = pivot.build_run_record(Args, cfg, "cpu", 1, "t0", truncation={})
        self.assertEqual(rec["result_type"], "pretrained_inference")
        self.assertIn("platform", rec["hardware"])
        self.assertEqual(set(rec["versions"]), {"python", "torch", "transformers", "huggingface_hub", "sentencepiece"})


class EmptyOutputTests(unittest.TestCase):
    def test_empty_outputs_are_reported_not_dropped(self):
        def blank_step1(texts, src_lang, tgt_lang, cfg, model=None, tokenizer=None, truncated=None):
            if tgt_lang == "eng_Latn":
                return ["  " if t == "Kapı açık." else f"EN({t})" for t in texts]
            return ["" if not t else f"DE({t})" for t in texts]

        rows = pivot.run_pivot(SAMPLE, "tur_Latn", "deu_Latn", CFG, translate_fn=blank_step1)
        self.assertEqual([r["example_id"] for r in rows], ["t-1", "t-2", "t-3"])  # satır atlanmadı
        self.assertEqual(pivot.empty_outputs(rows),
                         [{"example_id": "t-2", "empty_fields": ["pivot_en_text", "prediction_text"]}])


class JsonlTests(unittest.TestCase):
    def test_u2028_inside_text_is_one_record(self):
        line = json.dumps(rec("a", "birinci ikinci"), ensure_ascii=False)
        self.assertIn(" ", line)
        recs = pivot.parse_jsonl((line + "\n").encode("utf-8"))
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0][1]["source_text"], "birinci ikinci")

    def test_crlf_and_no_final_newline(self):
        raw = b'{"example_id":"a","source_text":"x"}\r\n{"example_id":"b","source_text":"y"}'
        self.assertEqual([r["example_id"] for _, r in pivot.parse_jsonl(raw)], ["a", "b"])

    def test_bad_lines_stop_not_skipped(self):
        raw = b'{"example_id":"a","source_text":"x"}\n\n{bozuk\n[1]\n'
        with self.assertRaises(pivot.PivotInputError) as ctx:
            pivot.parse_jsonl(raw)
        for part in ("satır 2", "satır 3", "satır 4"):
            self.assertIn(part, str(ctx.exception))

    def test_empty_file_stops(self):
        with self.assertRaises(pivot.PivotInputError):
            pivot.parse_jsonl(b"")

    def test_write_roundtrip_keeps_unicode(self):
        rows = [{"example_id": "a", "pivot_en_text": "x y", "prediction_text": "Größe ğüşıöç"}]
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "out.jsonl")
            pivot.write_jsonl(path, rows)
            with open(path, "rb") as fh:
                raw = fh.read()
            self.assertIn("Größe ğüşıöç".encode("utf-8"), raw)  # ensure_ascii=False
            self.assertEqual(len(raw.decode("utf-8").splitlines()), 1)  # U+2028 kaçışlı
            self.assertEqual([r for _, r in pivot.parse_jsonl(raw)], rows)

    def test_run_record_path(self):
        self.assertEqual(pivot.run_record_path(os.path.join("runs", "x.jsonl")), os.path.join("runs", "x.run.json"))


class FakeEncoding(dict):
    def to(self, device):
        return self


class FakeTokenizer:
    unk_token_id = 3
    known = {"tur_Latn": 10, "eng_Latn": 11, "deu_Latn": 12}

    def __init__(self):
        self.src_lang = None
        self.seen_src_lang = []

    def convert_tokens_to_ids(self, token):
        return self.known.get(token, self.unk_token_id)

    def __call__(self, batch, return_tensors=None, padding=None):
        self.seen_src_lang.append(self.src_lang)
        return FakeEncoding(texts=list(batch))

    def batch_decode(self, generated, skip_special_tokens=True):
        return generated


class FakeModel:
    device = "cpu"

    def __init__(self):
        self.kwargs = []

    def generate(self, texts, **kwargs):
        self.kwargs.append(kwargs)
        return [f"<{kwargs['forced_bos_token_id']}>{t}" for t in texts]


class NllbCallTests(unittest.TestCase):
    """Geçici ortak çağrının sahte model/tokenizer ile davranışı."""

    def test_batching_keeps_order_and_sets_langs(self):
        model, tok = FakeModel(), FakeTokenizer()
        texts = [f"s{i}" for i in range(5)]
        out = nllb.translate(texts, "tur_Latn", "eng_Latn", CFG, model=model, tokenizer=tok)
        self.assertEqual(out, [f"<11>s{i}" for i in range(5)])
        self.assertEqual(len(model.kwargs), 3)  # batch_size=2
        self.assertEqual(tok.seen_src_lang, ["tur_Latn"] * 3)
        for kw in model.kwargs:
            self.assertEqual((kw["forced_bos_token_id"], kw["num_beams"], kw["max_new_tokens"], kw["do_sample"]),
                             (11, 4, 256, False))
            self.assertNotIn("max_length", kw)

    def test_truncated_outputs_are_reported_by_input_index(self):
        class Rows(list):
            def tolist(self):
                return [list(r) for r in self]

        class TokModel(FakeModel):
            # Satır: [decoder_start(=eos 2), dil, ...]; EOS yoksa sınıra takılmıştır.
            def generate(self, texts, **kwargs):
                self.kwargs.append(kwargs)
                return Rows([2, 11, 50, 2] if "ok" in t else [2, 11, 50, 51] for t in texts)

        class EosTok(FakeTokenizer):
            eos_token_id = 2

            def batch_decode(self, generated, skip_special_tokens=True):
                return ["x"] * len(generated)

        cut = []
        nllb.translate(["ok1", "long1", "ok2", "long2", "long3"], "tur_Latn", "eng_Latn", CFG,
                       model=TokModel(), tokenizer=EosTok(), truncated=cut)
        self.assertEqual(cut, [1, 3, 4])  # batch_size=2: indeksler batch sınırında doğru kayıyor

    def test_run_pivot_records_truncation_per_step(self):
        class Cutting(FakeTranslate):
            def __call__(self, texts, src_lang, tgt_lang, cfg, model=None, tokenizer=None, truncated=None):
                out = super().__call__(texts, src_lang, tgt_lang, cfg, model, tokenizer)
                if truncated is not None:
                    truncated.extend([0] if tgt_lang == "eng_Latn" else [2])
                return out

        info = {}
        pivot.run_pivot(SAMPLE, "tur_Latn", "deu_Latn", CFG, translate_fn=Cutting(), truncation=info)
        self.assertEqual(info, {"step1_to_eng": ["t-1"], "step2_to_tgt": ["t-3"]})

    def test_unknown_code_raises(self):
        with self.assertRaises(nllb.LanguageCodeError):
            nllb.translate(["x"], "tur_Latn", "xxx_Latn", CFG, model=FakeModel(), tokenizer=FakeTokenizer())

    def test_short_code_raises(self):
        with self.assertRaises(nllb.LanguageCodeError):
            nllb.translate(["x"], "tr", "eng_Latn", CFG, model=FakeModel(), tokenizer=FakeTokenizer())


class DiagnoseTests(unittest.TestCase):
    def test_ok(self):
        r = diagnose.diagnose_row({"example_id": "a", "pivot_en_text": "The shuttle will not stop at the campus today.",
                                   "prediction_text": "Der Bus hält heute nicht auf dem Campus."}, "deu_Latn")
        self.assertEqual((r["step1"], r["step2"]), ("evet", "evet"))
        self.assertEqual(r["verdict"], "sorun görülmedi")

    def test_error_starts_in_step1(self):
        r = diagnose.diagnose_row({"example_id": "a", "pivot_en_text": "Servis bugün kampüse uğramayacak ve bu çok kötü.",
                                   "prediction_text": "Der Bus hält heute nicht auf dem Campus."}, "deu_Latn")
        self.assertEqual(r["step1"], "hayır")
        self.assertIn("1. adımda", r["verdict"])

    def test_error_starts_in_step2(self):
        r = diagnose.diagnose_row({"example_id": "a", "pivot_en_text": "The shuttle will not stop at the campus today.",
                                   "prediction_text": "The bus is not at the campus today."}, "deu_Latn")
        self.assertIn("2. adımda", r["verdict"])

    def test_wrong_script_is_error(self):
        r = diagnose.diagnose_row({"example_id": "a", "pivot_en_text": "The door is open.",
                                   "prediction_text": "Дверь открыта."}, "deu_Latn")
        self.assertEqual(r["step2"], "hayır")

    def test_copy_of_source_flags_step1(self):
        r = diagnose.diagnose_row({"example_id": "a", "pivot_en_text": "Kapı açık.", "prediction_text": "Die Tür ist offen."},
                                  "deu_Latn", source="Kapı açık.")
        self.assertIn("1. adımda", r["verdict"])

    def test_short_text_is_unsure(self):
        self.assertEqual(diagnose.matches("Ja.", "deu_Latn"), "belirsiz")


class GenerateSpy:
    """Gerçek modeli sarar; her generate çağrısının girdi ve çıktı token'larını kaydeder."""

    def __init__(self, model):
        self.model = model
        self.device = model.device
        self.calls = []

    def generate(self, **kwargs):
        out = self.model.generate(**kwargs)
        self.calls.append({"input_ids": kwargs["input_ids"].tolist(), "output_ids": out.tolist(),
                           "forced_bos_token_id": kwargs["forced_bos_token_id"]})
        return out


@unittest.skipUnless(os.environ.get("RUN_SLOW") == "1", "gerçek model duman testi: RUN_SLOW=1 ile çalışır")
class SmokeTest(unittest.TestCase):
    def test_real_model_two_sentences(self):
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        cfg = nllb.load_config(os.path.join(root, "configs", "nllb.yaml"))
        model, tok = nllb.load_model(cfg)
        info = nllb.load_info(cfg)
        self.assertEqual(info["weights"]["snapshot"], cfg["revision"])
        self.assertEqual(info["weights"]["file"], "pytorch_model.bin")

        spy = GenerateSpy(model)
        recs = records(rec("s-1", "Kapı açık."), rec("s-2", "Servis bugün kampüse uğramayacak."))
        rows = pivot.run_pivot(recs, "tur_Latn", "deu_Latn", cfg, model=spy, tokenizer=tok)
        self.assertEqual([r["example_id"] for r in rows], ["s-1", "s-2"])
        for r in rows:
            self.assertTrue(r[pivot.INTERMEDIATE_FIELD])
            self.assertTrue(r["prediction_text"])

        # Gerçek tokenizer ve modelde etiketler: iki generate çağrısı (batch_size >= 2).
        tid = tok.convert_tokens_to_ids
        self.assertEqual(len(spy.calls), 2)
        for call, (src, tgt) in zip(spy.calls, [("tur_Latn", "eng_Latn"), ("eng_Latn", "deu_Latn")]):
            self.assertEqual({ids[0] for ids in call["input_ids"]}, {tid(src)}, "ilk girdi token'ı kaynak dil")
            self.assertEqual(call["forced_bos_token_id"], tid(tgt))
            self.assertEqual({ids[1] for ids in call["output_ids"]}, {tid(tgt)}, "ilk üretilen token hedef dil")
        # Ara metin ikinci çağrıya aynen gitti: ikinci çağrının girdisi ara metnin token'ları.
        tok.src_lang = "eng_Latn"
        expected = tok([r[pivot.INTERMEDIATE_FIELD] for r in rows], padding=True)["input_ids"]
        self.assertEqual(spy.calls[1]["input_ids"], expected)

        with self.assertRaises(nllb.LanguageCodeError):
            nllb.check_lang_code(tok, "xxx_Latn")


if __name__ == "__main__":
    unittest.main()
