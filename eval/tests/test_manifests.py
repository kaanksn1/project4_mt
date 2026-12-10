"""eval/manifests/ hazır manifestleri: yol kuralı ve gerçek dondurulmuş dosyalarla uçtan uca deneme."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from eval import human_form as hf
from eval import llm_judge as lj

ROOT = Path(__file__).resolve().parents[2]
MAN = ROOT / "eval" / "manifests"
DIRS = ("deu_Latn-tur_Latn", "tur_Latn-deu_Latn")


class ManifestTests(unittest.TestCase):
    def test_naming_convention(self):
        for ds in ("flores", "custom"):
            m = json.loads((MAN / f"{ds}.json").read_text(encoding="utf-8"))
            self.assertEqual([e["name"] for e in m["directions"]], list(DIRS))
            for e in m["directions"]:
                d = e["name"]
                self.assertEqual(e["input"], f"../../data/frozen/{ds}/{d}.input.jsonl")
                self.assertEqual(e["reference"], f"../../data/frozen/{ds}/{d}.ref.jsonl")
                self.assertEqual(e["direct"], f"../../runs/direct/{ds}_{d}.jsonl")
                self.assertEqual(e["pivot"], f"../../runs/pivot/{ds}_{d}.jsonl")
        s = json.loads((MAN / "score.json").read_text(encoding="utf-8"))
        self.assertEqual(len(s["sets"]), 4)

    def test_real_frozen_flores_end_to_end(self):
        frozen = ROOT / "data" / "frozen" / "flores"
        if not (frozen / f"{DIRS[0]}.input.jsonl").exists():
            self.skipTest("FLORES dondurulmuş dosyaları yok")
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "eval" / "manifests").mkdir(parents=True)
            shutil.copy(MAN / "flores.json", t / "eval" / "manifests" / "flores.json")
            shutil.copytree(frozen, t / "data" / "frozen" / "flores")
            for route in ("direct", "pivot"):
                (t / "runs" / route).mkdir(parents=True)
                for d in DIRS:
                    rows = hf.read_jsonl(frozen / f"{d}.input.jsonl")
                    (t / "runs" / route / f"flores_{d}.jsonl").write_text(
                        "".join(json.dumps({"example_id": r["example_id"],
                                            "prediction_text": f"{route} {r['example_id']}"}) + "\n" for r in rows),
                        encoding="utf-8")
            plan = ROOT / "eval" / "plan" / "flores_plan.json"
            self.assertEqual(json.loads(plan.read_text())["test_input_sha256"],
                             hf.sha256_file(frozen / f"{DIRS[0]}.input.jsonl"))
            self.assertEqual(lj.main(["prepare", "--plan", str(plan), "--manifest",
                                      str(t / "eval" / "manifests" / "flores.json"), "--out", str(t / "jobs.jsonl")]), 0)
            self.assertEqual(len(hf.read_jsonl(t / "jobs.jsonl")), 2 * 200 * 3)
            self.assertEqual(hf.main(["make", "--plan", str(plan), "--manifest",
                                      str(t / "eval" / "manifests" / "flores.json"), "--out", str(t / "form")]), 0)


if __name__ == "__main__":
    unittest.main()
