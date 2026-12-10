"""eval/score.py testleri (sacrebleu ve numpy gerekir; yoksa atlanır)."""
import json
import tempfile
import unittest
from pathlib import Path

try:
    import numpy  # noqa: F401
    import sacrebleu  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False

from eval import score

REFS = ["Kedi paspasın üzerinde oturuyor.", "Bugün hava çok güzel.", "Başvuru 31 Mart'a kadar yapılmalıdır.",
        "Çocuk parası otomatik olarak ödenmez.", "Kütüphane yarın sabah dokuzda açılıyor."] * 8
GOOD = list(REFS)
BAD = ["Kedi oturuyor.", "Hava güzel.", "Başvuru Mayıs.", "Çocuk parası ödenir.", "Kütüphane açık."] * 8


@unittest.skipUnless(HAVE, "sacrebleu/numpy yok")
class ScoreTests(unittest.TestCase):
    def test_stats_sum_matches_corpus_score(self):
        for name, m in score.make_metrics().items():
            st = score.sentence_stats(m, BAD, REFS)
            self.assertAlmostEqual(score.score_from_stats(m, st.sum(0)), m.corpus_score(BAD, [REFS]).score, places=6)

    def test_bootstrap_detects_clear_difference(self):
        res = score.score_set(REFS, {"direct": BAD, "pivot": GOOD}, ["direct", "pivot"], n_boot=200)
        pb = res["BLEU"]["paired_bootstrap"]
        self.assertAlmostEqual(pb["b"], 100.0)
        self.assertGreater(pb["delta"], 0)
        self.assertGreater(pb["delta_ci95"][0], 0)
        self.assertLess(pb["p_value"], 0.01)
        self.assertIn("tok:13a", res["BLEU"]["signature"])
        self.assertIn("nw:2", res["chrF++"]["signature"])

    def test_identical_systems(self):
        res = score.score_set(REFS, {"direct": BAD, "pivot": BAD}, ["direct", "pivot"], n_boot=50)
        pb = res["chrF++"]["paired_bootstrap"]
        self.assertEqual(pb["delta"], 0)
        self.assertEqual(pb["p_value"], 1.0)

    def test_deterministic(self):
        a = score.score_set(REFS, {"direct": BAD, "pivot": GOOD}, ["direct", "pivot"], n_boot=100)
        b = score.score_set(REFS, {"direct": BAD, "pivot": GOOD}, ["direct", "pivot"], n_boot=100)
        self.assertEqual(a, b)

    def test_cli_and_id_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            ids = [f"x-{i}" for i in range(len(REFS))]

            def w(name, rows):
                (t / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), "utf-8")

            w("in.jsonl", [{"example_id": i, "source_text": "s", "target_text": r} for i, r in zip(ids, REFS)])
            w("direct.jsonl", [{"example_id": i, "prediction_text": h} for i, h in zip(ids, BAD)])
            piv = [{"example_id": i, "pivot_en_text": "e", "prediction_text": h} for i, h in zip(ids, GOOD)]
            piv[3]["prediction_text"] = ""
            w("pivot.jsonl", list(reversed(piv)))  # sıra farklı olabilir
            man = {"sets": [{"dataset": "toy", "direction": "deu_Latn-tur_Latn", "input": "in.jsonl",
                             "direct": "direct.jsonl", "pivot": "pivot.jsonl"}]}
            (t / "m.json").write_text(json.dumps(man), "utf-8")
            self.assertEqual(score.main(["--manifest", str(t / "m.json"), "--out", str(t / "o"), "--n-boot", "50"]), 0)
            doc = json.loads((t / "o" / "scores.json").read_text("utf-8"))
            self.assertEqual(doc["results"][0]["n"], len(REFS))
            self.assertTrue(doc["results"][0]["warnings"])
            self.assertEqual(doc["results"][0]["result_type"], "pretrained_inference")
            self.assertIn("sacrebleu", doc["versions"])
            md = (t / "o" / "scores.md").read_text("utf-8")
            self.assertIn("| toy | deu_Latn-tur_Latn |", md)
            self.assertIn("50 örnek", md)
            w("pivot.jsonl", piv[:-1])  # eksik kimlik
            self.assertEqual(score.main(["--manifest", str(t / "m.json"), "--out", str(t / "o2")]), 2)
            man["systems"] = ["direct", "pivot", "lora"]
            (t / "m.json").write_text(json.dumps(man), "utf-8")
            self.assertEqual(score.main(["--manifest", str(t / "m.json"), "--out", str(t / "o3")]), 2)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(HAVE, "sacrebleu/numpy yok")
class SeparateReferenceTests(unittest.TestCase):
    def test_reference_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            ids = [f"x-{i}" for i in range(len(REFS))]

            def w(name, rows):
                (t / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), "utf-8")

            w("in.jsonl", [{"example_id": i, "source_text": "s"} for i in ids])
            w("ref.jsonl", [{"example_id": i, "target_text": r} for i, r in zip(ids, REFS)])
            w("direct.jsonl", [{"example_id": i, "prediction_text": h} for i, h in zip(ids, BAD)])
            w("pivot.jsonl", [{"example_id": i, "prediction_text": h} for i, h in zip(ids, GOOD)])
            man = {"sets": [{"dataset": "toy", "direction": "deu_Latn-tur_Latn", "input": "in.jsonl",
                             "reference": "ref.jsonl", "direct": "direct.jsonl", "pivot": "pivot.jsonl"}]}
            (t / "m.json").write_text(json.dumps(man), "utf-8")
            self.assertEqual(score.main(["--manifest", str(t / "m.json"), "--out", str(t / "o"), "--n-boot", "20"]), 0)
            doc = json.loads((t / "o" / "scores.json").read_text("utf-8"))
            self.assertAlmostEqual(doc["results"][0]["scores"]["BLEU"]["paired_bootstrap"]["b"], 100.0)
            self.assertIn("reference", doc["results"][0]["files"])
            w("ref.jsonl", [{"example_id": i, "target_text": r} for i, r in zip(ids[:-1], REFS)])
            self.assertEqual(score.main(["--manifest", str(t / "m.json"), "--out", str(t / "o2")]), 2)
