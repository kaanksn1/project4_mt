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


def run(records, **kw):
    findings, valid, overlap = cd.check_records(list(enumerate(records, start=1)), **kw)
    return findings, valid, overlap


def codes(findings, eid=None):
    return {(f[1], f[2]) for f in findings if eid is None or f[0] == eid}


class NormalizeTests(unittest.TestCase):
    def test_turkish_casing(self):
        self.assertEqual(cd.normalize("İZMİR SERVİSİ", "tr"), "izmir servisi")
        self.assertEqual(cd.normalize("ISPARTA", "tr"), "ısparta")
        # str.lower() Türkçede yanlış anahtar üretir; bu yüzden özel kural var.
        self.assertNotEqual("İZMİR".lower(), "izmir")

    def test_english_casing_unchanged(self):
        self.assertEqual(cd.normalize("I am here.", "en"), "i am here")

    def test_punctuation_and_spaces(self):
        self.assertEqual(cd.normalize("  Servis,   gecikti! ", "tr"), "servis gecikti")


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


class SampleFileTests(unittest.TestCase):
    def _report(self, name):
        path = os.path.join(SAMPLES, name)
        with open(path, "rb") as fh:
            raw = fh.read()
        records, ff = cd.load_jsonl(raw)
        f, valid, ov = cd.check_records(records)

        class A:  # rapor için gereken argümanlar
            src_lang, tgt_lang, own_splits = "tr", "en", False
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
