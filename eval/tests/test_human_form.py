"""eval/human_form.py testleri.  Çalıştırma (repo kökünden):  python -m unittest discover -s eval/tests -t ."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from eval import human_form as hf

D1, D2 = "deu_Latn-tur_Latn", "tur_Latn-deu_Latn"
IDS = [f"flores-{i:04d}" for i in range(1012)]


def write_jsonl(path, rows):
    Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


class PlanTests(unittest.TestCase):
    def test_deterministic_and_order_independent(self):
        a = hf.build_plan(IDS, [D1, D2])
        b = hf.build_plan(list(reversed(IDS)), [D1, D2])
        self.assertEqual(a, b)

    def test_sizes_and_subset(self):
        p = hf.build_plan(IDS, [D1, D2])
        for d in (D1, D2):
            judge = p["directions"][d]["judge_ids"]
            cand = p["directions"][d]["calibration_candidates"]
            self.assertEqual(len(judge), 200)
            self.assertEqual(len(set(judge)), 200)
            self.assertEqual(len(cand), 80)
            self.assertTrue(set(cand) <= set(judge))

    def test_calibration_disjoint_across_directions(self):
        p = hf.build_plan(IDS, [D1, D2])
        c1 = set(p["directions"][D1]["calibration_candidates"])
        c2 = set(p["directions"][D2]["calibration_candidates"])
        self.assertFalse(c1 & c2)

    def test_seed_changes_sample(self):
        a = hf.build_plan(IDS, [D1])["directions"][D1]["judge_ids"]
        b = hf.build_plan(IDS, [D1], seed=1)["directions"][D1]["judge_ids"]
        self.assertNotEqual(a, b)

    def test_bad_inputs(self):
        with self.assertRaises(hf.FormError):
            hf.build_plan([], [D1])
        with self.assertRaises(hf.FormError):
            hf.build_plan(IDS, ["de-tr"])
        with self.assertRaises(hf.FormError):
            hf.build_plan(IDS, [D1, D1])
        with self.assertRaises(hf.FormError):
            hf.build_plan(IDS, [D1], judge_n=20, calib_n=40)
        with self.assertRaises(hf.FormError):  # 2. yön için örtüşmeyen aday kalmaz
            hf.build_plan(IDS[:50], [D1, D2], judge_n=50, calib_n=30, calib_pool=50)


def fake_runs(plan, identical=()):
    runs = {}
    for d, p in plan["directions"].items():
        src = {i: {"example_id": i, "source_text": f"SRC {d} {i}"} for i in IDS}
        direct = {i: {"example_id": i, "prediction_text": f"DIRECT {i}"} for i in IDS}
        pivot = {i: {"example_id": i, "prediction_text": (f"DIRECT {i}" if i in identical else f"PIVOT {i}")}
                 for i in IDS}
        runs[d] = (src, direct, pivot)
    return runs


class FormTests(unittest.TestCase):
    def setUp(self):
        self.plan = hf.build_plan(IDS, [D1, D2])

    def test_balanced_ab_and_required(self):
        form, mapping, skipped = hf.build_form(self.plan, fake_runs(self.plan))
        for d in (D1, D2):
            items = mapping[d]
            self.assertEqual(len(items), 40)
            self.assertEqual(sum(it["A"] == "direct" for it in items), 20)
            self.assertEqual(sum(it["required"] for it in items), 30)
            self.assertTrue(all(it["required"] for it in items[:30]))
            for row, it in zip(form[d], items):
                self.assertEqual(row["code"], it["code"])
                self.assertTrue(row["A"].startswith(it["A"].upper()))
                self.assertTrue(row["B"].startswith(it["B"].upper()))
            self.assertEqual(skipped[d], [])

    def test_form_hides_route_reference_and_pivot_text(self):
        form, _, _ = hf.build_form(self.plan, fake_runs(self.plan))
        self.assertEqual(set(form[D1][0]), {"code", "required", "source", "A", "B"})

    def test_identical_outputs_skipped_and_replaced(self):
        first = self.plan["directions"][D1]["calibration_candidates"][0]
        form, mapping, skipped = hf.build_form(self.plan, fake_runs(self.plan, identical={first}))
        self.assertEqual(skipped[D1], [first])
        self.assertNotIn(first, [it["example_id"] for it in mapping[D1]])
        self.assertEqual(len(mapping[D1]), 40)

    def test_too_many_identical_stops(self):
        cand = set(self.plan["directions"][D1]["calibration_candidates"][:45])
        with self.assertRaises(hf.FormError):
            hf.build_form(self.plan, fake_runs(self.plan, identical=cand))

    def test_missing_judge_id_stops(self):
        runs = fake_runs(self.plan)
        gone = self.plan["directions"][D1]["judge_ids"][5]
        del runs[D1][2][gone]
        with self.assertRaises(hf.FormError):
            hf.build_form(self.plan, runs)

    def test_ab_assignment_reproducible(self):
        a = hf.build_form(self.plan, fake_runs(self.plan))[1]
        b = hf.build_form(self.plan, fake_runs(self.plan))[1]
        self.assertEqual(a, b)


class CollectTests(unittest.TestCase):
    def setUp(self):
        plan = hf.build_plan(IDS, [D1, D2])
        _, items, _ = hf.build_form(plan, fake_runs(plan))
        self.mapping = {"directions": items}

    def filled_all(self, choice="A"):
        return {it["code"]: (choice, "") for its in self.mapping["directions"].values() for it in its}

    def test_letters_map_to_routes(self):
        dec, err = hf.collect(self.mapping, self.filled_all("A"))
        self.assertEqual(err, [])
        self.assertEqual(len(dec), 80)
        by_code = {it["code"]: it for its in self.mapping["directions"].values() for it in its}
        for r in dec:
            self.assertEqual(r["label"], by_code[r["code"]]["A"])

    def test_tie_review_and_aliases(self):
        f = self.filled_all("berabere")
        code = self.mapping["directions"][D1][0]["code"]
        f[code] = ("  Emin   değilim ", "zor")
        dec, err = hf.collect(self.mapping, f)
        self.assertEqual(err, [])
        labels = {r["code"]: r for r in dec}
        self.assertEqual(labels[code]["label"], "review")
        self.assertEqual(labels[code]["note"], "zor")
        self.assertEqual(dec[-1]["label"], "tie")

    def test_optional_blank_ok_required_blank_stops(self):
        f = self.filled_all("B")
        opt = self.mapping["directions"][D1][35]["code"]
        f[opt] = ("", "")
        dec, err = hf.collect(self.mapping, f)
        self.assertEqual(err, [])
        self.assertEqual(len(dec), 79)
        req = self.mapping["directions"][D1][0]["code"]
        f[req] = (None, None)
        _, err = hf.collect(self.mapping, f)
        self.assertEqual(len(err), 1)
        self.assertIn("zorunlu", err[0])

    def test_invalid_and_missing_rows(self):
        f = self.filled_all("A")
        codes = [it["code"] for it in self.mapping["directions"][D2]]
        f[codes[0]] = ("C", "")
        del f[codes[1]]
        _, err = hf.collect(self.mapping, f)
        self.assertEqual(len(err), 2)


class EndToEndTests(unittest.TestCase):
    def test_cli_sample_make_collect_csv_and_xlsx(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            rows = [{"example_id": i, "source_text": f"Satz {i} Zeile"} for i in IDS]
            write_jsonl(t / "in.jsonl", rows)
            self.assertEqual(hf.main(["sample", "--test-input", str(t / "in.jsonl"), "--direction", D1,
                                      "--direction", D2, "--out", str(t / "plan.json")]), 0)
            entries = []
            for d in (D1, D2):
                write_jsonl(t / f"direct_{d}.jsonl", [{"example_id": i, "prediction_text": f"D {i}"} for i in IDS])
                write_jsonl(t / f"pivot_{d}.jsonl", [{"example_id": i, "pivot_en_text": "x",
                                                      "prediction_text": f"P {i}"} for i in IDS])
                entries.append({"name": d, "input": "in.jsonl", "direct": f"direct_{d}.jsonl",
                                "pivot": f"pivot_{d}.jsonl"})
            (t / "manifest.json").write_text(json.dumps({"directions": entries}), encoding="utf-8")
            with open(t / "align.csv", "w", encoding="utf-8-sig", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["example_id", "Almanca", "Türkçe", "Aynı anlam?", "Not"])
                w.writerow(["custom-0001", "Hallo.", "Merhaba.", "", ""])
            out = t / "form"
            self.assertEqual(hf.main(["make", "--plan", str(t / "plan.json"), "--manifest", str(t / "manifest.json"),
                                      "--alignment-sample", str(t / "align.csv"), "--out", str(out)]), 0)
            mapping = json.loads((out / "mapping.json").read_text(encoding="utf-8"))
            self.assertNotIn("pivot_en_text", (out / f"form_1_{D1}.csv").read_text(encoding="utf-8-sig"))

            # CSV formunu doldur: zorunlu satırlara "A"
            for k, d in enumerate((D1, D2), start=1):
                p = out / f"form_{k}_{d}.csv"
                with open(p, encoding="utf-8-sig", newline="") as fh:
                    data = list(csv.reader(fh))
                for r in data[1:]:
                    r[5] = "A" if r[1] == "evet" else ""
                with open(p, "w", encoding="utf-8-sig", newline="") as fh:
                    csv.writer(fh).writerows(data)
            self.assertEqual(hf.main(["collect", "--form", str(out), "--mapping", str(out / "mapping.json"),
                                      "--out", str(t / "dec.jsonl")]), 0)
            dec = hf.read_jsonl(t / "dec.jsonl")
            self.assertEqual(len(dec), 60)
            self.assertEqual(sum(r["label"] == "direct" for r in dec) + sum(r["label"] == "pivot" for r in dec), 60)

            try:
                from openpyxl import load_workbook
            except ImportError:
                return
            wb = load_workbook(out / "form.xlsx")
            self.assertEqual(wb.sheetnames[0], "Açıklama")
            self.assertIn("Hizalama kontrolü", wb.sheetnames)
            for ws in wb.worksheets[1:3]:
                for row in ws.iter_rows(min_row=2):
                    row[5].value = "Berabere"
            wb.save(out / "filled.xlsx")
            self.assertEqual(hf.main(["collect", "--form", str(out / "filled.xlsx"), "--mapping",
                                      str(out / "mapping.json"), "--out", str(t / "dec2.jsonl")]), 0)
            dec2 = hf.read_jsonl(t / "dec2.jsonl")
            self.assertEqual(len(dec2), 80)
            self.assertTrue(all(r["label"] == "tie" for r in dec2))
            self.assertEqual(len(mapping["directions"][D1]), 40)


if __name__ == "__main__":
    unittest.main()


class XlsxTrimmedColumnsTests(unittest.TestCase):
    def test_short_rows_do_not_crash(self):
        try:
            from openpyxl import Workbook
        except ImportError:
            self.skipTest("openpyxl yok")
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "f.xlsx"
            wb = Workbook()
            ws = wb.active
            ws.append(hf.HEADER)
            ws.append(["1-01", "evet", "s", "a", "b", "A"])  # Not sütunu yok
            wb.save(p)
            self.assertEqual(hf.read_filled_rows(p), {"1-01": ("A", None)})
