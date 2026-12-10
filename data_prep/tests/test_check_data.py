"""check_data.py için küçük birim testleri.

Çalıştırma (repo kökünden):  python -m unittest discover -s data_prep/tests -v
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import check_data as cd  # noqa: E402

SAMPLES = os.path.join(os.path.dirname(__file__), "..", "samples")


def rec(eid, src, tgt, split, **extra):
    d = {"example_id": eid, "source_text": src, "target_text": tgt, "split": split}
    d.update(extra)
    return d


TR, EN = "tur_Latn", "eng_Latn"


def run(records, src_lang=TR, tgt_lang=EN, **kw):
    findings, valid, overlap = cd.check_records(list(enumerate(records, start=1)), src_lang, tgt_lang, **kw)
    return findings, valid, overlap


def codes(findings, eid=None):
    return {(f[1], f[2]) for f in findings if eid is None or f[0] == eid}


class NormalizeTests(unittest.TestCase):
    def test_turkish_casing(self):
        self.assertEqual(cd.normalize("İZMİR SERVİSİ", TR), "izmir servisi")
        self.assertEqual(cd.normalize("ISPARTA", TR), "ısparta")
        # str.lower() Türkçede yanlış anahtar üretir; bu yüzden özel kural var.
        self.assertNotEqual("İZMİR".lower(), "izmir")

    def test_english_casing_unchanged(self):
        self.assertEqual(cd.normalize("I am here.", EN), "i am here")

    def test_punctuation_and_spaces(self):
        self.assertEqual(cd.normalize("  Servis,   gecikti! ", TR), "servis gecikti")


class SchemaTests(unittest.TestCase):
    def test_duplicate_id_stops(self):
        f, valid, _ = run([rec("a", "x", "y", "train"), rec("a", "z", "w", "train")])
        self.assertIn(("S04", cd.STOP), codes(f, "a"))
        self.assertEqual(valid, [])

    def test_missing_field_stops(self):
        f, _, _ = run([{"example_id": "a", "source_text": "x", "split": "train"}])
        self.assertIn(("S02", cd.STOP), codes(f))

    def test_bad_split_stops(self):
        f, _, _ = run([rec("a", "x", "y", "dev")])
        self.assertIn(("S03", cd.STOP), codes(f))

    def test_invalid_json_line_stops(self):
        records, findings = cd.load_jsonl(b'{"example_id": "a"\n')
        self.assertEqual(records, [])
        self.assertEqual(findings[0][1:3], ("S01", cd.STOP))


class QualityTests(unittest.TestCase):
    def test_empty_target_warns_not_stops(self):
        f, _, _ = run([rec("a", "Kapı açık.", "  ", "train")])
        self.assertEqual(codes(f), {("C01", cd.WARN)})

    def test_number_mismatch_warns(self):
        f, _, _ = run([rec("a", "Saat 08:30", "At 8:30", "train"), rec("b", "Saat 08:30", "At 9:15", "train")])
        self.assertNotIn(("C05", cd.WARN), codes(f, "a"))  # 08 ile 8 aynı sayı
        self.assertIn(("C05", cd.WARN), codes(f, "b"))

    def test_same_source_different_target(self):
        f, _, _ = run([rec("a", "Servis yok.", "No shuttle.", "train"),
                       rec("b", "Servis yok.", "There is no shuttle.", "train")])
        self.assertIn(("C07", cd.WARN), codes(f, "b"))


class CopyTests(unittest.TestCase):
    def test_normalized_copy_in_same_split(self):
        f, _, _ = run([rec("a", "Servis gecikti.", "The shuttle was delayed.", "validation", group_id="web-1"),
                       rec("b", "Servis gecikti!", "The shuttle was delayed!", "validation", group_id="eposta-1")])
        self.assertIn(("C06", cd.WARN), codes(f, "b"))


class LeakageTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            rec("train-1", "İzmir servisi iptal edildi.", "The Izmir shuttle was cancelled.", "train"),
            rec("test-1", "İZMİR SERVİSİ İPTAL EDİLDİ", "THE IZMIR SHUTTLE WAS CANCELLED", "test"),
        ]

    def test_normalized_overlap_found(self):
        f, _, overlap = run(self.records)
        self.assertIn(("C08", cd.WARN), codes(f, "test-1"))
        c = overlap[("train", "test")]
        self.assertEqual((c["src_exact"], c["src_norm"], c["pair_norm"]), (0, 1, 1))

    def test_own_splits_makes_leak_stop(self):
        f, _, _ = run(self.records, own_splits=True)
        self.assertIn(("C08", cd.STOP), codes(f, "test-1"))

    def test_group_across_splits(self):
        f, _, _ = run([rec("a", "x y", "p q", "train", group_id="g1"),
                       rec("b", "z w", "r s", "validation", group_id="g1")])
        self.assertIn(("C09", cd.WARN), codes(f, "b"))


class EmptyAndFinalEvalTests(unittest.TestCase):
    """Düzeltme 1: boş dosya, test kaydı olmayan dosya ve boş test kaydı."""

    def test_empty_file_stops(self):
        for raw in (b"", b"\n  \n"):
            records, ff = cd.load_jsonl(raw)
            f, _, _ = cd.check_records(records, TR, EN)
            self.assertIn(("F01", cd.STOP), codes(ff + f), raw)

    def test_only_broken_lines_stops_with_no_records(self):
        records, ff = cd.load_jsonl(b"{bozuk\n")
        f, _, _ = cd.check_records(records, TR, EN)
        self.assertIn(("F01", cd.STOP), codes(ff + f))

    def test_final_eval_without_test_records_stops(self):
        f, _, _ = run([rec("a", "Kapı açık.", "The door is open.", "train")], final_eval=True)
        self.assertIn(("F02", cd.STOP), codes(f))

    def test_without_final_eval_missing_test_is_fine(self):
        f, _, _ = run([rec("a", "Kapı açık.", "The door is open.", "train")])
        self.assertNotIn("F02", {c for c, _ in codes(f)})

    def test_final_eval_empty_test_source_or_reference_stops_and_keeps_record(self):
        f, valid, _ = run([rec("t1", "  ", "The door is open.", "test"),
                           rec("t2", "Kapı açık.", "", "test"),
                           rec("t3", "Kapı kapalı.", "The door is closed.", "test")], final_eval=True)
        self.assertIn(("F03", cd.STOP), codes(f, "t1"))
        self.assertIn(("F03", cd.STOP), codes(f, "t2"))
        self.assertEqual(codes(f, "t3"), set())
        # Resmî test satırı sessizce çıkarılmaz.
        self.assertEqual({r["example_id"] for r in valid}, {"t1", "t2", "t3"})

    def test_empty_train_record_still_only_warns_in_final_eval(self):
        f, _, _ = run([rec("a", "", "x", "train"), rec("t", "Kapı açık.", "The door is open.", "test")],
                      final_eval=True)
        self.assertEqual(codes(f, "a"), {("C01", cd.WARN)})

    def test_main_final_eval_exit_code(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "empty.jsonl")
            open(path, "wb").close()
            rc = cd.main([path, "--src-lang", TR, "--tgt-lang", EN, "--final-eval",
                          "--report", os.path.join(d, "r.md")])
        self.assertEqual(rc, 1)


class LanguageCodeTests(unittest.TestCase):
    """Düzeltme 2: dil kodu açıkça verilir ve NLLB koduna göre normalize edilir."""

    def test_nllb_turkish_code_uses_turkish_casing(self):
        self.assertEqual(cd.normalize("İZMİR ISPARTA", "tur_Latn"), "izmir ısparta")

    def test_azerbaijani_uses_dotted_i_rule(self):
        self.assertEqual(cd.normalize("İLHAM", "azj_Latn"), "ilham")

    def test_overlap_found_with_nllb_code(self):
        records = [rec("train-1", "İzmir servisi iptal edildi.", "x y", "train"),
                   rec("test-1", "İZMİR SERVİSİ İPTAL EDİLDİ", "z w", "test")]
        f, _, overlap = run(records, src_lang="tur_Latn", tgt_lang="eng_Latn")
        self.assertEqual(overlap[("train", "test")]["src_norm"], 1)

    def test_turkish_as_target_side_also_normalized(self):
        records = [rec("train-1", "a b", "İzmir servisi iptal.", "train"),
                   rec("test-1", "a b", "İZMİR SERVİSİ İPTAL", "test")]
        _, _, overlap = run(records, src_lang="kmr_Latn", tgt_lang="tur_Latn")
        self.assertEqual(overlap[("train", "test")]["pair_norm"], 1)

    def test_non_nllb_code_rejected(self):
        for bad in ("tr", "en", "tur", "tur_latn", "TUR_Latn", ""):
            with self.assertRaises(ValueError, msg=bad):
                cd.validate_lang(bad)

    def test_check_records_requires_languages(self):
        with self.assertRaises(TypeError):
            cd.check_records([])  # varsayılan tr → en yok

    def test_main_requires_explicit_languages(self):
        import contextlib, io
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                cd.main([os.path.join(SAMPLES, "sample_records.jsonl")])
        self.assertEqual(cm.exception.code, 2)

    def test_main_rejects_short_code(self):
        import contextlib, io
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                cd.main([os.path.join(SAMPLES, "sample_records.jsonl"), "--src-lang", "tr", "--tgt-lang", "en"])
        self.assertEqual(cm.exception.code, 2)

    def test_same_language_both_sides_rejected(self):
        import contextlib, io
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                cd.main([os.path.join(SAMPLES, "sample_records.jsonl"), "--src-lang", TR, "--tgt-lang", TR])


class LineSplittingTests(unittest.TestCase):
    """Düzeltme 3: kayıtlar yalnızca fiziksel LF/CRLF satırlarıyla ayrılır."""

    def test_u2028_inside_text_is_one_record(self):
        line = json.dumps(rec("a", "Birinci\u2028ikinci", "First\u2029second", "train"), ensure_ascii=False)
        self.assertIn("\u2028", line)  # karakter ham olarak dosyada
        records, ff = cd.load_jsonl((line + "\n").encode("utf-8"))
        self.assertEqual(ff, [])
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0][1]["source_text"], "Birinci\u2028ikinci")

    def test_other_unicode_breaks_do_not_split(self):
        line = json.dumps(rec("a", "x\x85y\x0cz\x1cw", "t", "train"), ensure_ascii=False)
        records, ff = cd.load_jsonl(line.encode("utf-8"))
        self.assertEqual((len(records), ff), (1, []))

    def test_crlf_and_line_numbers(self):
        raw = (json.dumps(rec("a", "x", "y", "train")) + "\r\n\r\n" +
               json.dumps(rec("b", "z", "w", "train")) + "\r\n").encode("utf-8")
        records, ff = cd.load_jsonl(raw)
        self.assertEqual(ff, [])
        self.assertEqual([(n, r["example_id"]) for n, r in records], [(1, "a"), (3, "b")])

    def test_report_line_count_matches_physical_lines(self):
        line = json.dumps(rec("a", "x\u2028y", "t", "train"), ensure_ascii=False)
        raw = (line + "\n").encode("utf-8")
        records, ff = cd.load_jsonl(raw)
        f, valid, ov = cd.check_records(records, TR, EN)

        class A:
            src_lang, tgt_lang, own_splits, final_eval = TR, EN, False, False
        report = cd.render_report("x.jsonl", raw, records, ff + f, valid, ov, A)
        self.assertIn("Dolu satır: 1;", report)


class SampleFileTests(unittest.TestCase):
    def _report(self, name):
        path = os.path.join(SAMPLES, name)
        with open(path, "rb") as fh:
            raw = fh.read()
        records, ff = cd.load_jsonl(raw)
        f, valid, ov = cd.check_records(records, TR, EN)

        class A:  # rapor için gereken argümanlar
            src_lang, tgt_lang, own_splits, final_eval = TR, EN, False, False
        return cd.render_report(name, raw, records, ff + f, valid, ov, A), ff + f

    def test_sample_records_has_no_stop_and_is_deterministic(self):
        r1, f = self._report("sample_records.jsonl")
        r2, _ = self._report("sample_records.jsonl")
        self.assertEqual(r1, r2)
        self.assertFalse(any(x[2] == cd.STOP for x in f))

    def test_sample_broken_stops(self):
        _, f = self._report("sample_broken.jsonl")
        self.assertEqual({x[1] for x in f if x[2] == cd.STOP}, {"S01", "S02", "S03", "S04"})


if __name__ == "__main__":
    unittest.main()
