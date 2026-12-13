"""eval/llm_judge.py testleri (gerçek hakem yok; sahte komut kullanılır)."""
import json
import shlex
import sys
import tempfile
import unittest
from pathlib import Path

from eval import human_form as hf
from eval import llm_judge as lj

D1, D2 = "deu_Latn-tur_Latn", "tur_Latn-deu_Latn"
IDS = [f"flores-{i:04d}" for i in range(300)]

# Sahte hakem: stdin'deki isteme bakar; metni "DIRECT" olan adayı seçer.
# JUDGE_MODE=a -> her zaman A (konum yanlılığı); =bad -> VERDICT satırı yok.
FAKE = r'''
import os, re, sys
p = sys.stdin.read() if len(sys.argv) < 2 else open(sys.argv[1], encoding="utf-8").read()
mode = os.environ.get("JUDGE_MODE", "smart")
if mode == "bad":
    print("I think A is better."); sys.exit(0)
if mode == "a":
    print("VERDICT: A"); sys.exit(0)
a = re.search(r"Candidate A \(.*?\):\n(.*)\n", p).group(1)
b = re.search(r"Candidate B \(.*?\):\n(.*)\n", p).group(1)
v = "TIE" if a == b else ("A" if a.startswith("DIRECT") else "B")
print("Reasoning.\nVERDICT: " + v)
'''


def runs(identical=()):
    out = {}
    for d in (D1, D2):
        src = {i: {"example_id": i, "source_text": f"S {i}", "target_text": f"R {i}"} for i in IDS}
        direct = {i: {"example_id": i, "prediction_text": f"DIRECT {i}"} for i in IDS}
        pivot = {i: {"example_id": i, "prediction_text": f"DIRECT {i}" if i in identical else f"PIVOT {i}"}
                 for i in IDS}
        out[d] = (src, direct, pivot)
    return out


class PromptTests(unittest.TestCase):
    def test_prompt_contents(self):
        p = lj.build_prompt(D1, "Hallo Welt.", "Merhaba dünya.", "Selam dünya.")
        self.assertIn("German source sentence", p)
        self.assertIn("Turkish translations", p)
        self.assertNotIn("Reference", p)
        self.assertNotIn("direct", p.lower().replace("directly", ""))
        p3 = lj.build_prompt(D1, "x", "a", "b", reference="ref metni")
        self.assertIn("Reference translation (Turkish):\nref metni", p3)

    def test_parse_verdict(self):
        self.assertEqual(lj.parse_verdict("blah\nVERDICT: b"), "B")
        self.assertEqual(lj.parse_verdict("VERDICT: A\n...\n**VERDICT:** TIE"), "TIE")
        self.assertEqual(lj.parse_verdict("Verdict = review"), "REVIEW")
        self.assertIsNone(lj.parse_verdict("A is better"))
        self.assertIsNone(lj.parse_verdict("VERDICT: C"))


class JobTests(unittest.TestCase):
    def setUp(self):
        self.plan = hf.build_plan(IDS, [D1, D2])

    def test_three_rounds_swap_and_balance(self):
        jobs = lj.build_jobs(self.plan, runs())
        self.assertEqual(len(jobs), 2 * 200 * 3)
        by = {}
        for j in jobs:
            by.setdefault((j["direction"], j["example_id"]), {})[j["round"]] = j
        for rs in by.values():
            self.assertEqual((rs[1]["A"], rs[1]["B"]), (rs[2]["B"], rs[2]["A"]))
            self.assertEqual((rs[1]["A"], rs[1]["B"]), (rs[3]["A"], rs[3]["B"]))
            self.assertNotIn("Reference", rs[1]["prompt"])
            self.assertIn("Reference", rs[3]["prompt"])
        for d in (D1, D2):
            r1 = [j for j in jobs if j["direction"] == d and j["round"] == 1]
            self.assertEqual(sum(j["A"] == "direct" for j in r1), 100)

    def test_judge_ids_match_plan(self):
        jobs = lj.build_jobs(self.plan, runs())
        self.assertEqual({j["example_id"] for j in jobs if j["direction"] == D1},
                         set(self.plan["directions"][D1]["judge_ids"]))

    def test_missing_reference_stops(self):
        r = runs()
        eid = self.plan["directions"][D1]["judge_ids"][0]
        r[D1][0][eid]["target_text"] = " "
        with self.assertRaises(hf.FormError):
            lj.build_jobs(self.plan, r)


class AggregateLogicTests(unittest.TestCase):
    def job(self, rnd, a="direct", b="pivot"):
        return {"job_id": f"{D1}|x|r{rnd}", "direction": D1, "example_id": "x", "round": rnd, "A": a, "B": b,
                "identical": False}

    def decide(self, v1, v2, v3):
        jobs = [self.job(1), self.job(2, "pivot", "direct"), self.job(3)]
        res = [{"job_id": j["job_id"], "verdict": v} for j, v in zip(jobs, (v1, v2, v3)) if v]
        return lj.per_judge_decisions(jobs, res)[(D1, "x")]

    def test_consistent_and_confirmed(self):
        it = self.decide("A", "B", "A")  # R1 A=direct, R2 B=direct, R3 A=direct
        self.assertEqual((it["blind"], it["final"]), ("direct", "direct"))

    def test_position_bias_becomes_review(self):
        it = self.decide("A", "A", "A")
        self.assertEqual((it["r1"], it["r2"], it["blind"], it["final"]), ("direct", "pivot", "review", "review"))
        self.assertIn("R1≠R2 (konum)", it["reasons"])

    def test_reference_conflict_flagged(self):
        it = self.decide("A", "B", "B")
        self.assertEqual((it["blind"], it["r3"], it["final"]), ("direct", "pivot", "review"))
        self.assertIn("R3 referansla farklı", it["reasons"])

    def test_missing_round_is_review(self):
        it = self.decide("TIE", "TIE", None)
        self.assertEqual(it["final"], "review")
        self.assertTrue(any(r.startswith("koşulmamış_tur") for r in it["reasons"]))

    def test_council(self):
        self.assertEqual(lj.council(["direct", "direct", "direct"]), "direct")
        self.assertEqual(lj.council(["direct", "direct", "pivot"], "unanimous"), "review")
        self.assertEqual(lj.council(["direct", "direct", "pivot"]), "direct")
        self.assertEqual(lj.council(["direct", "direct", "pivot"], "majority"), "direct")
        self.assertEqual(lj.council(["direct", "pivot"]), "review")
        self.assertEqual(lj.council(["direct", "direct", "review"]), "direct")
        self.assertEqual(lj.council(["review", "review", "direct"], "majority"), "review")

    def test_kappa_and_agreement(self):
        self.assertEqual(lj.cohen_kappa([("direct", "direct"), ("pivot", "pivot")]), 1.0)
        self.assertAlmostEqual(lj.cohen_kappa([("direct", "direct"), ("direct", "pivot"),
                                               ("pivot", "direct"), ("pivot", "pivot")]), 0.0)
        pred = {1: "direct", 2: "review", 3: "pivot", 4: "tie"}
        human = {1: "direct", 2: "pivot", 3: "direct", 4: "review"}
        s = lj.agreement_stats(pred, human)
        self.assertEqual((s["n"], s["decided"]), (3, 2))
        self.assertAlmostEqual(s["coverage"], 2 / 3)
        self.assertAlmostEqual(s["accuracy_on_decided"], 0.5)
        self.assertAlmostEqual(s["correct_over_all"], 1 / 3)


class EndToEndTests(unittest.TestCase):
    def test_prepare_run_resume_aggregate(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            fake = t / "fake_judge.py"
            fake.write_text(FAKE, encoding="utf-8")
            ids = IDS[:120]
            src_rows = [{"example_id": i, "source_text": f"S {i}", "target_text": f"R {i}"} for i in ids]
            hf_path = t / "in.jsonl"
            hf_path.write_text("".join(json.dumps(r) + "\n" for r in src_rows), encoding="utf-8")
            self.assertEqual(hf.main(["sample", "--test-input", str(hf_path), "--direction", D1, "--direction", D2,
                                      "--judge-n", "12", "--calib-n", "4", "--required", "3",
                                      "--out", str(t / "plan.json")]), 0)
            plan0 = json.loads((t / "plan.json").read_text())
            entries = []
            for d in (D1, D2):
                for route, txt in (("direct", "DIRECT"), ("pivot", "PIVOT")):
                    rows = [{"example_id": i, "prediction_text": f"{txt} {i}"} for i in ids]
                    same_id = plan0["directions"][d]["judge_ids"][0]
                    if route == "pivot":  # hakem alt kümesinde bir aynı çıktı
                        rows[ids.index(same_id)]["prediction_text"] = f"DIRECT {same_id}"
                    (t / f"{route}_{d}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows),
                                                          encoding="utf-8")
                entries.append({"name": d, "input": "in.jsonl", "direct": f"direct_{d}.jsonl",
                                "pivot": f"pivot_{d}.jsonl"})
            (t / "manifest.json").write_text(json.dumps({"directions": entries}), encoding="utf-8")
            self.assertEqual(lj.main(["prepare", "--plan", str(t / "plan.json"), "--manifest",
                                      str(t / "manifest.json"), "--out", str(t / "jobs.jsonl")]), 0)
            cmd = f"{shlex.quote(sys.executable)} {shlex.quote(str(fake))}"
            res = t / "smart.jsonl"
            # önce 2 madde, sonra tamamı: devam ettirme
            self.assertEqual(lj.main(["run", "--jobs", str(t / "jobs.jsonl"), "--judge", "smart", "--cmd", cmd,
                                      "--out", str(res), "--limit", "2", "--workers", "2"]), 0)
            self.assertEqual(len(hf.read_jsonl(res)), 2 * 3)
            self.assertEqual(lj.main(["run", "--jobs", str(t / "jobs.jsonl"), "--judge", "smart", "--cmd", cmd,
                                      "--out", str(res), "--workers", "3"]), 0)
            self.assertEqual(len(hf.read_jsonl(res)), 2 * 12 * 3)
            # konum yanlısı ikinci hakem, {prompt_file} ile
            import os
            os.environ["JUDGE_MODE"] = "a"
            try:
                self.assertEqual(lj.main(["run", "--jobs", str(t / "jobs.jsonl"), "--judge", "biased",
                                          "--cmd", f"{cmd} {{prompt_file}}",
                                          "--out", str(t / "biased.jsonl")]), 0)
                os.environ["JUDGE_MODE"] = "bad"
                self.assertEqual(lj.main(["run", "--jobs", str(t / "jobs.jsonl"), "--judge", "bad", "--cmd", cmd,
                                          "--out", str(t / "bad.jsonl"), "--limit", "1", "--retries", "0"]), 1)
            finally:
                del os.environ["JUDGE_MODE"]

            plan = json.loads((t / "plan.json").read_text())
            human = t / "human.jsonl"
            hrows = []
            for d in (D1, D2):
                for k, eid in enumerate(plan["directions"][d]["calibration_candidates"][:4]):
                    hrows.append({"direction": d, "example_id": eid, "label": "direct" if k < 3 else "review"})
            human.write_text("".join(json.dumps(r) + "\n" for r in hrows), encoding="utf-8")

            out = t / "rep"
            self.assertEqual(lj.main(["aggregate", "--jobs", str(t / "jobs.jsonl"), "--results", str(res),
                                      "--human", str(human), "--out", str(out)]), 0)
            dec = hf.read_jsonl(out / "judge_decisions.jsonl")
            self.assertEqual(len(dec), 24)
            same = [r for r in dec if r["identical"]]
            for r in dec:
                expected = "tie" if r["identical"] else "direct"
                self.assertEqual(r["council"], expected)
            report = (out / "report.md").read_text(encoding="utf-8")
            self.assertIn("Cohen κ", report)

            out2 = t / "rep2"
            self.assertEqual(lj.main(["aggregate", "--jobs", str(t / "jobs.jsonl"), "--results", str(res),
                                      str(t / "biased.jsonl"), "--council", "unanimous", "--out", str(out2)]), 0)
            dec2 = hf.read_jsonl(out2 / "judge_decisions.jsonl")
            self.assertTrue(all(r["judges"]["biased"]["final"] == "review" for r in dec2))
            self.assertTrue(all(r["council"] == ("tie" if r["identical"] else "review") for r in dec2))
            queue = (out2 / "review_queue.csv").read_text(encoding="utf-8-sig").splitlines()
            self.assertEqual(len(queue) - 1, sum(not r["identical"] for r in dec2))
            self.assertTrue(same)


if __name__ == "__main__":
    unittest.main()


class ReviewFixTests(unittest.TestCase):
    """PR #3 incelemesi sonrası eklenen davranışlar."""

    def test_kappa_undefined_for_single_label(self):
        self.assertIsNone(lj.cohen_kappa([("direct", "direct"), ("direct", "direct")]))

    def test_limit_counts_direction_and_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            jobs = [{"job_id": f"{d}|x{i}|r{r}", "direction": d, "example_id": f"x{i}", "round": r,
                     "A": "direct", "B": "pivot", "identical": False, "prompt": "VERDICT: A"}
                    for d in (D1, D2) for i in range(3) for r in (1, 2, 3)]
            (t / "jobs.jsonl").write_text("".join(json.dumps(j) + "\n" for j in jobs), encoding="utf-8")
            cmd = f"{shlex.quote(sys.executable)} -c \"import sys; sys.stdin.read(); print('VERDICT: TIE')\""
            self.assertEqual(lj.main(["run", "--jobs", str(t / "jobs.jsonl"), "--judge", "x", "--cmd", cmd,
                                      "--out", str(t / "r.jsonl"), "--limit", "2", "--workers", "4"]), 0)
            rows = hf.read_jsonl(t / "r.jsonl")
            self.assertEqual(len(rows), 2 * 3)  # 2 madde (aynı yön) × 3 tur, 2 × 2 değil
            meta = hf.read_jsonl(t / "r.jsonl.runs.jsonl")
            self.assertEqual(meta[0]["template"], cmd)
            self.assertIn("versions", meta[0])

    def test_resume_skips_truncated_last_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "r.jsonl"
            p.write_text(json.dumps({"job_id": "a", "verdict": "A"}) + "\n" + '{"job_id": "b", "verd', encoding="utf-8")
            self.assertEqual(set(lj.load_done(p)), {"a"})

    def test_unreadable_vs_missing_reason(self):
        jobs = [{"job_id": f"{D1}|x|r{r}", "direction": D1, "example_id": "x", "round": r, "A": "direct",
                 "B": "pivot", "identical": False} for r in (1, 2, 3)]
        res = [{"job_id": jobs[0]["job_id"], "verdict": "A"}, {"job_id": jobs[1]["job_id"], "verdict": None}]
        it = lj.per_judge_decisions(jobs, res)[(D1, "x")]
        self.assertEqual(it["final"], "review")
        self.assertTrue(any(r.startswith("okunamayan_tur") for r in it["reasons"]))
        self.assertTrue(any(r.startswith("koşulmamış_tur") for r in it["reasons"]))

    def test_consistency_ignores_double_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            jobs = []
            for eid in ("p", "q"):
                for r, (a, b) in ((1, ("direct", "pivot")), (2, ("pivot", "direct")), (3, ("direct", "pivot"))):
                    jobs.append({"job_id": f"{D1}|{eid}|r{r}", "direction": D1, "example_id": eid, "round": r,
                                 "A": a, "B": b, "identical": False, "prompt": ""})
            verdicts = {"p": ("A", "B", "A"), "q": ("REVIEW", "REVIEW", "REVIEW")}
            res = [{"job_id": j["job_id"], "judge": "x", "verdict": verdicts[j["example_id"]][j["round"] - 1]}
                   for j in jobs]
            (t / "jobs.jsonl").write_text("".join(json.dumps(j) + "\n" for j in jobs), encoding="utf-8")
            (t / "res.jsonl").write_text("".join(json.dumps(r) + "\n" for r in res), encoding="utf-8")
            self.assertEqual(lj.main(["aggregate", "--jobs", str(t / "jobs.jsonl"), "--results", str(t / "res.jsonl"),
                                      "--out", str(t / "o")]), 0)
            row = [l for l in (t / "o" / "report.md").read_text(encoding="utf-8").splitlines() if "| x |" in l][0]
            self.assertIn("| 1.000 |", row)  # q (iki tur da review) tutarlılığa girmez; p tutarlı


class Kisi1ReviewTests(unittest.TestCase):
    """Kişi 1 incelemesi: ayrı referans, güvenli devam, R3 çelişkileri."""

    def _setup(self, t, with_ref_in_input=False):
        ids = [f"x{i}" for i in range(6)]
        D = D1
        def w(name, rows):
            (t / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        w("in.jsonl", [dict({"example_id": i, "source_text": f"S {i}"},
                            **({"target_text": f"R {i}"} if with_ref_in_input else {})) for i in ids])
        w("ref.jsonl", [{"example_id": i, "target_text": f"REF {i}"} for i in ids])
        w("direct.jsonl", [{"example_id": i, "prediction_text": f"DIRECT {i}"} for i in ids])
        w("pivot.jsonl", [{"example_id": i, "prediction_text": f"PIVOT {i}"} for i in ids])
        plan = hf.build_plan(ids, [D], judge_n=6, calib_n=2, required=1)
        (t / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        man = {"directions": [{"name": D, "input": "in.jsonl", "reference": "ref.jsonl",
                               "direct": "direct.jsonl", "pivot": "pivot.jsonl"}]}
        (t / "m.json").write_text(json.dumps(man), encoding="utf-8")
        return ids

    def test_prepare_reads_separate_reference_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            self._setup(t)
            self.assertEqual(lj.main(["prepare", "--plan", str(t / "plan.json"), "--manifest", str(t / "m.json"),
                                      "--out", str(t / "jobs.jsonl")]), 0)
            jobs = hf.read_jsonl(t / "jobs.jsonl")
            r3 = [j for j in jobs if j["round"] == 3]
            self.assertTrue(all(f"REF {j['example_id']}" in j["prompt"] for j in r3))
            self.assertTrue(all("Reference" not in j["prompt"] for j in jobs if j["round"] != 3))

    def test_prepare_without_any_reference_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            self._setup(t)
            man = json.loads((t / "m.json").read_text())
            del man["directions"][0]["reference"]
            (t / "m.json").write_text(json.dumps(man), encoding="utf-8")
            self.assertEqual(lj.main(["prepare", "--plan", str(t / "plan.json"), "--manifest", str(t / "m.json"),
                                      "--out", str(t / "jobs.jsonl")]), 2)

    def test_resume_refuses_other_judge_and_repairs_partial_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            self._setup(t)
            lj.main(["prepare", "--plan", str(t / "plan.json"), "--manifest", str(t / "m.json"),
                     "--out", str(t / "jobs.jsonl")])
            q = shlex.quote(sys.executable)
            cmd_a = f"{q} -c \"import sys; sys.stdin.read(); print('VERDICT: A')\""
            cmd_b = f"{q} -c \"import sys; sys.stdin.read(); print('VERDICT: B')\""
            out = t / "r.jsonl"
            base = ["run", "--jobs", str(t / "jobs.jsonl"), "--out", str(out)]
            self.assertEqual(lj.main(base + ["--judge", "x", "--cmd", cmd_a, "--limit", "1"]), 0)
            # farklı hakem ya da komut aynı dosyaya yazamaz
            self.assertEqual(lj.main(base + ["--judge", "y", "--cmd", cmd_a]), 2)
            self.assertEqual(lj.main(base + ["--judge", "x", "--cmd", cmd_b]), 2)
            # yarım satır: devam ederken silinir, aggregate okuyabilir
            with open(out, "a", encoding="utf-8") as fh:
                fh.write('{"job_id": "yarim", "verd')
            self.assertEqual(lj.main(["aggregate", "--jobs", str(t / "jobs.jsonl"), "--results", str(out),
                                      "--out", str(t / "o1")]), 0)
            self.assertEqual(lj.main(base + ["--judge", "x", "--cmd", cmd_a]), 0)
            rows = lj.read_results(out)
            self.assertEqual(len(rows), 6 * 3)
            self.assertNotIn("yarim", {r["job_id"] for r in rows})
            self.assertEqual(lj.main(["aggregate", "--jobs", str(t / "jobs.jsonl"), "--results", str(out),
                                      "--out", str(t / "o2")]), 0)
            # başka iş dosyasının sonuçları reddedilir
            (t / "jobs2.jsonl").write_text((t / "jobs.jsonl").read_text() + "\n", encoding="utf-8")
            self.assertEqual(lj.main(["aggregate", "--jobs", str(t / "jobs2.jsonl"), "--results", str(out),
                                      "--out", str(t / "o3")]), 2)

    def test_r3_conflict_goes_to_bilingual_review_under_majority(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            jobs = []
            for r, (a, b) in ((1, ("direct", "pivot")), (2, ("pivot", "direct")), (3, ("direct", "pivot"))):
                jobs.append({"job_id": f"{D1}|z|r{r}", "direction": D1, "example_id": "z", "round": r,
                             "A": a, "B": b, "identical": False, "prompt": ""})
            (t / "jobs.jsonl").write_text("".join(json.dumps(j) + "\n" for j in jobs), encoding="utf-8")
            verdicts = {"h1": ("A", "B", "B"), "h2": ("A", "B", "A"), "h3": ("A", "B", "A")}  # h1 R3'te döner
            paths = []
            for h, vs in verdicts.items():
                p = t / f"{h}.jsonl"
                p.write_text("".join(json.dumps({"job_id": j["job_id"], "judge": h, "verdict": v}) + "\n"
                                     for j, v in zip(jobs, vs)), encoding="utf-8")
                paths.append(str(p))
            for mode, council in (("unanimous", "review"), ("majority", "direct")):
                o = t / mode
                self.assertEqual(lj.main(["aggregate", "--jobs", str(t / "jobs.jsonl"), "--results", *paths,
                                          "--council", mode, "--out", str(o)]), 0)
                dec = hf.read_jsonl(o / "judge_decisions.jsonl")[0]
                self.assertEqual(dec["council"], council)
                self.assertTrue(dec["bilingual_review"])
                queue = (o / "review_queue.csv").read_text(encoding="utf-8-sig").splitlines()
                self.assertEqual(len(queue), 2)


class Kisi1SecondRoundTests(unittest.TestCase):
    def test_partial_line_cut_inside_utf8_char(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "r.jsonl"
            whole = json.dumps({"job_id": "a", "verdict": "A", "output": "ğüşıöç"}, ensure_ascii=False) + "\n"
            partial = json.dumps({"job_id": "b", "verdict": "B", "output": "çeviri ğ"}, ensure_ascii=False).encode()
            cut = partial[:partial.index("ğ".encode()) + 1]  # ğ'nin iki baytından yalnızca biri
            p.write_bytes(whole.encode() + cut)
            self.assertEqual([r["job_id"] for r in lj.read_results(p)], ["a"])
            self.assertEqual(set(lj.load_done(p)), {"a"})
            lj.repair_tail(p)
            self.assertEqual(p.read_bytes(), whole.encode())

    def test_corrupt_middle_line_still_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "r.jsonl"
            p.write_bytes(b'{"job_id": "a"\n{"job_id": "b", "verdict": "A"}\n')
            with self.assertRaises(hf.FormError):
                lj.read_results(p)

    def test_prepare_rejects_extra_reference_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            Kisi1ReviewTests._setup(None, t)
            with open(t / "ref.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"example_id": "fazla", "target_text": "x"}) + "\n")
            self.assertEqual(lj.main(["prepare", "--plan", str(t / "plan.json"), "--manifest", str(t / "m.json"),
                                      "--out", str(t / "jobs.jsonl")]), 2)
