#!/usr/bin/env python3
"""Kişi 5 — üç turlu LLM hakemi (direct vs pivot).

  prepare    Plan (human_form.py sample) + çıktılardan hakem işlerini yazar.
             Her yön × hakem alt kümesi maddesi için üç iş:
               R1  kör: kaynak + A + B
               R2  kör, A/B yer değiştirmiş (her iş ayrı süreç = yeni oturum)
               R3  R1 sırası + referans çeviri açık
             A/B ataması yön başına dengeli ve seed'li. İşler hakemden
             bağımsızdır; aynı jobs.jsonl her hakemde (Claude, Gemini, Codex)
             kullanılır.

  run        İşleri bir hakem komutuyla çalıştırır. Her iş ayrı bir süreçtir
             (önceki turu görmez). Sonuçlar satır satır yazılır; yarıda
             kalırsa aynı komut kaldığı yerden devam eder.

  aggregate  Sonuçları birleştirir:
               blind  = R1 ve R2 aynı rota etiketini veriyorsa o, yoksa review
               final  = blind ile R3 aynıysa o, yoksa review (iki dilli incelemeye)
               konsey = hakemlerin final kararlarında çoğunluk (>½) varsa o, yoksa review
                        (review oy sayılmaz; --council unanimous ile oy birliği)
             İnsan kararları verilirse yön başına kapsama, karar verilenlerde
             doğruluk, doğru/tümü ve Cohen kappa hesaplar (review = çekimser).

Kullanım:
  python eval/llm_judge.py prepare --plan eval/plan/flores_plan.json \\
      --manifest eval/manifests/flores.json --out eval/judge/flores_jobs.jsonl
  python eval/llm_judge.py run --jobs eval/judge/flores_jobs.jsonl --judge claude \\
      --out eval/judge/results/flores_claude.jsonl --workers 3
  python eval/llm_judge.py run --jobs ... --judge gemini --cmd 'agy -p {prompt} --model MODEL' --out ...
  python eval/llm_judge.py aggregate --jobs eval/judge/flores_jobs.jsonl \\
      --results eval/judge/results/flores_*.jsonl --human eval/human/flores_human_decisions.jsonl \\
      --out eval/judge/report_flores
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import random
import re
import shlex
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval.human_form import (FormError, index_by_id, manifest_references, now_iso, parse_direction,  # noqa: E402
                             read_jsonl, run_info, sha256_file)

LANG_NAMES_EN = {"deu_Latn": "German", "tur_Latn": "Turkish", "eng_Latn": "English"}
VERDICTS = ("A", "B", "TIE", "REVIEW")
LABELS = ("direct", "pivot", "tie")
VERDICT_RE = re.compile(r"VERDICT\s*[:=]\s*\**\s*(A|B|TIE|REVIEW)\b", re.IGNORECASE)
PROMPT_VERSION = "v1"

# Önceden ayarlı hakem komutları. Komutta {prompt} varsa istem argüman olarak,
# {prompt_file} varsa dosya yolu olarak verilir; ikisi de yoksa stdin'den gider.
# Her komut boş bir geçici klasörde çalışır (proje dosyası / CLAUDE.md görmez).
PRESETS = {
    "claude": "claude -p --model claude-sonnet-5-5 --tools '' --strict-mcp-config --no-session-persistence",
}

# ---------------------------------------------------------------- istem

PROMPT_HEAD = """You are an expert {src_name}-{tgt_name} translation evaluator.

Below is a {src_name} source sentence and two candidate {tgt_name} translations, A and B. \
The candidates come from two machine translation systems; their order is random and carries no information.

Decide which candidate conveys the MEANING of the source more accurately and completely.
- Check meaning first: numbers, dates, names, negation, tense/modality, who does what to whom, omissions and additions.
- Use fluency and grammar only to break ties between candidates of equal accuracy.
- Do not prefer a candidate because it is longer, more literal or more formal.
- TIE: both are equally good, or equally flawed.
- REVIEW: you cannot judge reliably (e.g. the source is ambiguous or you are unsure of a word's meaning).
"""

PROMPT_REF = """
A human reference translation is also given. Use it as evidence of the intended meaning; \
a candidate can be fully correct even if it is worded differently from the reference.
"""

PROMPT_TAIL = """
Source ({src_name}):
{source}
{reference_block}
Candidate A ({tgt_name}):
{a}

Candidate B ({tgt_name}):
{b}

Briefly explain the key difference (at most 3 sentences), then end with exactly one final line:
VERDICT: A
or VERDICT: B
or VERDICT: TIE
or VERDICT: REVIEW
"""


def build_prompt(direction, source, a, b, reference=None) -> str:
    s, t = parse_direction(direction)
    names = {"src_name": LANG_NAMES_EN.get(s, s), "tgt_name": LANG_NAMES_EN.get(t, t)}
    head = PROMPT_HEAD.format(**names) + (PROMPT_REF if reference is not None else "")
    ref_block = f"\nReference translation ({names['tgt_name']}):\n{reference}\n" if reference is not None else ""
    return head + PROMPT_TAIL.format(source=source, a=a, b=b, reference_block=ref_block, **names)


def parse_verdict(text: str) -> str | None:
    """Cevaptaki SON 'VERDICT: ...' ifadesi (istem bunu son satır olarak ister; modeller bazen
    ardından kapanış cümlesi ekler, o yüzden yalnızca son satıra bakılmaz)."""
    found = VERDICT_RE.findall(text or "")
    return found[-1].upper() if found else None


def verdict_to_label(verdict, a_route, b_route) -> str:
    if verdict == "A":
        return a_route
    if verdict == "B":
        return b_route
    if verdict == "TIE":
        return "tie"
    return "review"  # REVIEW, ayrıştırılamayan ya da eksik


# ---------------------------------------------------------------- prepare

def build_jobs(plan, runs, seed=None) -> list[dict]:
    """runs: {yön: (src, direct, pivot[, refs])}. refs yoksa src kayıtlarındaki target_text kullanılır."""
    seed = plan["seed"] if seed is None else seed
    jobs = []
    for d, p in plan["directions"].items():
        if d not in runs:
            raise FormError(f"manifestte yön yok: {d}")
        src, direct, pivot = runs[d][:3]
        refs = runs[d][3] if len(runs[d]) > 3 else {i: r.get("target_text") for i, r in src.items()}
        ids = p["judge_ids"]
        missing = [i for i in ids if i not in src or i not in direct or i not in pivot]
        if missing:
            raise FormError(f"{d}: {len(missing)} kimlik eksik (ilk: {', '.join(missing[:5])})")
        no_ref = [i for i in ids if not isinstance(refs.get(i), str) or not refs[i].strip()]
        if no_ref:
            raise FormError(f"{d}: R3 için referans (target_text) eksik: {', '.join(no_ref[:5])}")
        firsts = ["direct"] * ((len(ids) + 1) // 2) + ["pivot"] * (len(ids) // 2)
        random.Random(f"{seed}:{d}:judge-ab").shuffle(firsts)
        for eid, first in zip(ids, firsts):
            second = "pivot" if first == "direct" else "direct"
            cand = {"direct": direct[eid]["prediction_text"], "pivot": pivot[eid]["prediction_text"]}
            source, ref = src[eid]["source_text"], refs[eid]
            identical = cand["direct"].strip() == cand["pivot"].strip()
            for rnd, (a, b), reference in ((1, (first, second), None), (2, (second, first), None),
                                           (3, (first, second), ref)):
                jobs.append({"job_id": f"{d}|{eid}|r{rnd}", "direction": d, "example_id": eid, "round": rnd,
                             "A": a, "B": b, "identical": identical,
                             "prompt": build_prompt(d, source, cand[a], cand[b], reference)})
    return jobs


def cmd_prepare(args) -> int:
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    mpath = Path(args.manifest)
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    runs, files = {}, {}
    for e in manifest["directions"]:
        paths = {k: mpath.parent / e[k] for k in ("input", "direct", "pivot")}
        src = index_by_id(read_jsonl(paths["input"]), paths["input"], ["source_text"])
        refs, paths["reference"] = manifest_references(e, mpath.parent, src, paths["input"])
        runs[e["name"]] = (src,
                           index_by_id(read_jsonl(paths["direct"]), paths["direct"], ["prediction_text"]),
                           index_by_id(read_jsonl(paths["pivot"]), paths["pivot"], ["prediction_text"]),
                           refs)
        files[e["name"]] = {k: {"path": str(v), "sha256": sha256_file(v)} for k, v in paths.items()}
    jobs = build_jobs(plan, runs)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        for j in jobs:
            fh.write(json.dumps(j, ensure_ascii=False) + "\n")
    meta = {"created_at": _now(), "prompt_version": PROMPT_VERSION, "plan": str(args.plan),
            "plan_sha256": sha256_file(args.plan), "files": files, "n_jobs": len(jobs),
            "jobs_sha256": sha256_file(out), **run_info()}
    Path(str(out) + ".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    per = Counter(j["direction"] for j in jobs)
    for d, n in per.items():
        same = sum(1 for j in jobs if j["direction"] == d and j["round"] == 1 and j["identical"])
        print(f"[prepare] {d}: {n // 3} madde × 3 tur = {n} iş (aynı çıktı: {same})", file=sys.stderr)
    print(f"[prepare] {out}", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- run

_now = now_iso


def call_judge(template: str, prompt: str, timeout: float) -> tuple[int, str, str]:
    """Hakem komutunu boş bir geçici klasörde, yeni bir süreç olarak çalıştırır."""
    with tempfile.TemporaryDirectory(prefix="judge_") as tmp:
        stdin = prompt
        parts = shlex.split(template)
        if "{prompt_file}" in template:
            pf = Path(tmp) / "prompt.txt"
            pf.write_text(prompt, encoding="utf-8")
            parts = [x.replace("{prompt_file}", str(pf)) for x in parts]
            stdin = None
        if "{prompt}" in template:
            parts = [prompt if x == "{prompt}" else x.replace("{prompt}", prompt) for x in parts]
            stdin = None
        proc = subprocess.run(parts, input=stdin, capture_output=True, text=True, cwd=tmp,
                              timeout=timeout, encoding="utf-8", errors="replace")
        return proc.returncode, proc.stdout, proc.stderr


def read_results(path) -> list[dict]:
    """Sonuç dosyası. Süreç yazarken öldürüldüyse yalnızca SON satır yarım olabilir (bir UTF-8
    karakterinin ortasında bile); o, çözümlemeden önce bayt düzeyinde ayrılıp atlanır."""
    data = Path(path).read_bytes()
    if data and not data.endswith(b"\n"):
        data = data[:data.rfind(b"\n") + 1]
        print(f"[uyarı] {path}: yarım kalmış son satır atlandı", file=sys.stderr)
    rows = []
    for no, raw in enumerate(data.split(b"\n"), start=1):
        if not raw.strip():
            continue
        try:
            rows.append(json.loads(raw.decode("utf-8")))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise FormError(f"{path}: satır {no}: okunamadı ({type(exc).__name__})") from exc
    return rows


def repair_tail(path: Path) -> None:
    """Sonuna ekleme yapmadan önce yarım kalmış son satırı keser."""
    if not path.exists() or path.stat().st_size == 0:
        return
    data = path.read_bytes()
    if not data.endswith(b"\n"):
        cut = data.rfind(b"\n") + 1
        path.write_bytes(data[:cut])
        print(f"[run] {path}: yarım kalmış son satır silindi", file=sys.stderr)


def run_identity(judge, template, jobs_sha) -> dict:
    return {"judge": judge, "template": template, "jobs_sha256": jobs_sha}


def load_done(path: Path, identity: dict | None = None) -> dict:
    """Kararı okunmuş işler. identity verilirse dosyadaki her kayıt aynı hakem, komut ve iş
    dosyasından gelmeli; değilse durur (eski kararlar başka bir koşunun yerine geçmesin)."""
    done = {}
    if path.exists():
        for r in read_results(path):
            if identity is not None:
                got = {k: r.get(k) for k in identity}
                if got != identity:
                    raise FormError(f"{path}: dosyada başka bir koşunun kaydı var ({got} ≠ {identity}); "
                                    "yeni bir --out dosyası kullanın")
            if r.get("verdict") is not None:
                done[r["job_id"]] = r
    return done


def run_jobs(jobs, template, judge, out: Path, workers=1, timeout=300.0, retries=1, log=print,
             jobs_sha=None) -> dict:
    identity = run_identity(judge, template, jobs_sha)
    done = load_done(out, identity)
    repair_tail(out)
    todo = [j for j in jobs if j["job_id"] not in done]
    stats = Counter()

    def one(job):
        last = None
        for attempt in range(retries + 1):
            t0 = time.time()
            try:
                rc, so, se = call_judge(template, job["prompt"], timeout)
            except subprocess.TimeoutExpired:
                rc, so, se = -1, "", "timeout"
            verdict = parse_verdict(so) if rc == 0 else None
            last = {"job_id": job["job_id"], **identity, "direction": job["direction"],
                    "example_id": job["example_id"], "round": job["round"], "verdict": verdict,
                    "label": verdict_to_label(verdict, job["A"], job["B"]) if verdict else None,
                    "returncode": rc, "seconds": round(time.time() - t0, 1), "attempt": attempt + 1,
                    "output": so[-2000:], "stderr": se[-500:], "at": _now()}
            if verdict:
                break
        return last

    # Biten iş, bitiş sırasıyla hemen diske yazılır (yalnızca ana iş parçacığı yazar);
    # süreç kesilirse bitmiş hiçbir iş kaybolmaz.
    with open(out, "a", encoding="utf-8", newline="\n") as fh, cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(one, j) for j in todo]
        for k, fut in enumerate(cf.as_completed(futures), start=1):
            res = fut.result()
            fh.write(json.dumps(res, ensure_ascii=False) + "\n")
            fh.flush()
            stats["ok" if res["verdict"] else "fail"] += 1
            if k % 20 == 0 or k == len(todo):
                log(f"[run] {judge}: {k}/{len(todo)} (başarısız {stats['fail']})")
    stats["skipped_done"] = len(done)
    return dict(stats)


def cmd_run(args) -> int:
    template = args.cmd or PRESETS.get(args.judge)
    if not template:
        raise FormError(f"'{args.judge}' için hazır komut yok; --cmd verin (ör. --cmd 'agy -p {{prompt}}')")
    jobs = read_jsonl(args.jobs)
    if args.rounds:
        keep = {int(r) for r in args.rounds.split(",")}
        jobs = [j for j in jobs if j["round"] in keep]
    if args.direction:
        jobs = [j for j in jobs if j["direction"] == args.direction]
    if args.limit:
        keys = set(list(dict.fromkeys((j["direction"], j["example_id"]) for j in jobs))[:args.limit])
        jobs = [j for j in jobs if (j["direction"], j["example_id"]) in keys]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"[run] {args.judge}: {len(jobs)} iş, komut: {template}", file=sys.stderr)
    started = _now()
    stats = run_jobs(jobs, template, args.judge, out, args.workers, args.timeout, args.retries,
                     log=lambda m: print(m, file=sys.stderr), jobs_sha=sha256_file(args.jobs))
    # Her koşu (devam koşuları dahil) yan dosyaya eklenir: hakem komutu = model ve ayarlar.
    meta = {"judge": args.judge, "template": template, "jobs": str(args.jobs), "jobs_sha256": sha256_file(args.jobs),
            "filters": {"rounds": args.rounds, "direction": args.direction, "limit": args.limit},
            "workers": args.workers, "timeout": args.timeout, "retries": args.retries,
            "prompt_version": PROMPT_VERSION, "started_at": started, "finished_at": _now(), "stats": stats,
            **run_info()}
    with open(str(out) + ".runs.jsonl", "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(meta, ensure_ascii=False) + "\n")
    print(f"[run] bitti: {stats}  -> {out}", file=sys.stderr)
    return 0 if not stats.get("fail") else 1


# ---------------------------------------------------------------- aggregate

def cohen_kappa(pairs) -> float | None:
    pairs = list(pairs)
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if pe == 1:  # tek etiket: kappa tanımsız (0/0)
        return None
    return (po - pe) / (1 - pe)


def per_judge_decisions(jobs, results) -> dict:
    """{(yön, kimlik): {r1, r2, r3, blind, final, reasons}} — tek hakem için."""
    by_job = {r["job_id"]: r for r in results if r.get("verdict")}
    attempted = {r["job_id"] for r in results}
    items = {}
    for j in jobs:
        key = (j["direction"], j["example_id"])
        r = by_job.get(j["job_id"])
        lab = verdict_to_label(r["verdict"], j["A"], j["B"]) if r else "review"
        items.setdefault(key, {})[f"r{j['round']}"] = lab
        if not r:
            kind = "unreadable" if j["job_id"] in attempted else "missing"
            items[key].setdefault(kind, []).append(j["round"])
    for it in items.values():
        reasons = []
        if it.get("unreadable"):
            reasons.append("okunamayan_tur(review):" + ",".join(map(str, it["unreadable"])))
        if it.get("missing"):
            reasons.append("koşulmamış_tur(review):" + ",".join(map(str, it["missing"])))
        blind = it["r1"] if it["r1"] == it["r2"] else "review"
        if it["r1"] != it["r2"]:
            reasons.append("R1≠R2 (konum)")
        final = blind if blind == it["r3"] else "review"
        if blind != "review" and blind != it["r3"]:
            reasons.append("R3 referansla farklı")
        it.update(blind=blind, final=final, reasons=reasons)
    return items


def council(finals: list[str], mode="majority") -> str:
    if not finals:
        return "review"
    if mode == "unanimous":
        return finals[0] if len(set(finals)) == 1 else "review"
    top, n = Counter(finals).most_common(1)[0]
    return top if top != "review" and n > len(finals) / 2 else "review"


def agreement_stats(pred: dict, human: dict) -> dict:
    """pred/human: {(yön, kimlik): etiket}. Yalnızca insanın karar verdiği maddeler sayılır."""
    keys = [k for k, h in human.items() if h != "review" and k in pred]
    decided = [k for k in keys if pred[k] != "review"]
    agree = [k for k in decided if pred[k] == human[k]]
    return {"n": len(keys), "decided": len(decided),
            "coverage": len(decided) / len(keys) if keys else None,
            "accuracy_on_decided": len(agree) / len(decided) if decided else None,
            "correct_over_all": len(agree) / len(keys) if keys else None,
            "kappa": cohen_kappa((pred[k], human[k]) for k in decided)}


def _fmt(x):
    return "—" if x is None else (f"{x:.3f}" if isinstance(x, float) else str(x))


def cmd_aggregate(args) -> int:
    jobs = read_jsonl(args.jobs)
    judges = {}
    jobs_sha = sha256_file(args.jobs)
    for path in args.results:
        rows = read_results(path)
        other = {r.get("jobs_sha256") for r in rows} - {jobs_sha, None}
        if other:
            raise FormError(f"{path}: sonuçlar başka bir iş dosyasından ({sorted(other)[0][:12]}…)")
        names = {r["judge"] for r in rows}
        if len(names) != 1:
            raise FormError(f"{path}: tek hakem bekleniyordu, bulundu: {sorted(names)}")
        name = names.pop()
        if name in judges:
            raise FormError(f"hakem iki kez verildi: {name}")
        judges[name] = per_judge_decisions(jobs, rows)
    keys = sorted({(j["direction"], j["example_id"]) for j in jobs})
    identical = {(j["direction"], j["example_id"]) for j in jobs if j["identical"]}
    cons = {}
    for k in keys:
        cons[k] = "tie" if k in identical else council([judges[n][k]["final"] for n in judges], args.council)

    # İki dilli inceleme listesi: konsey review'ları VE konsey karar verse bile herhangi bir
    # hakemin referanslı turda (R3) fikir değiştirdiği maddeler (önceden kayıtlı kural).
    queue = {}
    for k in keys:
        if k in identical:
            continue
        if cons[k] == "review":
            queue[k] = "konsey_review"
        elif any("R3 referansla farklı" in judges[n][k]["reasons"] for n in judges):
            queue[k] = "R3_celiskisi"

    human = {}
    if args.human:
        for r in read_jsonl(args.human):
            human[(r["direction"], r["example_id"])] = r["label"]

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "judge_decisions.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for k in keys:
            row = {"direction": k[0], "example_id": k[1], "council": cons[k], "identical": k in identical,
                   "bilingual_review": k in queue,
                   "judges": {n: {x: judges[n][k][x] for x in ("r1", "r2", "r3", "blind", "final", "reasons")}
                              for n in judges}}
            if k in human:
                row["human"] = human[k]
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(out / "review_queue.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["direction", "example_id", "council", "why", "reasons"])
        for k in keys:
            if k in queue:
                reasons = "; ".join(f"{n}: {judges[n][k]['final']} ({', '.join(judges[n][k]['reasons']) or 'ok'})"
                                    for n in judges)
                w.writerow([k[0], k[1], cons[k], queue[k], reasons])

    lines = ["# LLM hakem raporu", "", f"İşler: `{args.jobs}` · hakemler: {', '.join(judges)} · "
             f"konsey kuralı: {args.council} · aynı çıktılar otomatik beraberlik", ""]
    lines += ["## Kararlar (yön başına)", "", "| Yön | Hakem | direct | pivot | tie | review | kapsama | "
              "R1=R2 tutarlılık | R3 uyumu |", "|---|---|---|---|---|---|---|---|---|"]
    directions = list(dict.fromkeys(k[0] for k in keys))
    for d in directions:
        dk = [k for k in keys if k[0] == d]
        rows = [(n, {k: judges[n][k]["final"] for k in dk}, judges[n]) for n in judges]
        rows.append(("**konsey**", {k: cons[k] for k in dk}, None))
        for name, labs, jd in rows:
            c = Counter(labs.values())
            cov = 1 - c["review"] / len(dk)
            cons_rate = r3_rate = None
            if jd:
                # tutarlılık: en az bir turda karar verilen maddelerde R1 = R2 (ikisi de review sayılmaz)
                tried = [k for k in dk if "review" not in (jd[k]["r1"], jd[k]["r2"]) or jd[k]["r1"] != jd[k]["r2"]]
                cons_rate = sum(jd[k]["r1"] == jd[k]["r2"] for k in tried) / len(tried) if tried else None
                blind_ok = [k for k in dk if jd[k]["blind"] != "review"]
                r3_rate = sum(jd[k]["blind"] == jd[k]["r3"] for k in blind_ok) / len(blind_ok) if blind_ok else None
            lines.append(f"| {d} | {name} | {c['direct']} | {c['pivot']} | {c['tie']} | {c['review']} | "
                         f"{_fmt(cov)} | {_fmt(cons_rate)} | {_fmt(r3_rate)} |")
    if human:
        lines += ["", "## İnsana göre kalibrasyon (review = çekimser)", "",
                  "| Yön | Hakem | n (insan karar verdi) | hakem karar verdi | kapsama | doğruluk (karar verilen) | "
                  "doğru / tümü | Cohen κ |", "|---|---|---|---|---|---|---|---|"]
        for d in directions:
            hd = {k: v for k, v in human.items() if k[0] == d}
            preds = [(n, {k: judges[n][k]["final"] for k in keys if k[0] == d}) for n in judges]
            preds.append(("**konsey**", {k: cons[k] for k in keys if k[0] == d}))
            for name, p in preds:
                s = agreement_stats(p, hd)
                lines.append(f"| {d} | {name} | {s['n']} | {s['decided']} | {_fmt(s['coverage'])} | "
                             f"{_fmt(s['accuracy_on_decided'])} | {_fmt(s['correct_over_all'])} | {_fmt(s['kappa'])} |")
        missing = [k for k in human if k not in cons]
        if missing:
            lines += ["", f"UYARI: {len(missing)} insan kararı hakem işlerinde yok (ilk: {missing[0]})."]
    lines += ["", f"İki dilli incelemeye gidecek maddeler: `review_queue.csv` ({len(queue)} madde; "
              f"konsey review: {sum(v == 'konsey_review' for v in queue.values())}, "
              f"yalnızca R3 çelişkisi: {sum(v == 'R3_celiskisi' for v in queue.values())})."]
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), file=sys.stderr)
    return 0


# ---------------------------------------------------------------- CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Üç turlu LLM hakemi")
    sub = ap.add_subparsers(dest="action", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--plan", required=True)
    p.add_argument("--manifest", required=True, help="human_form ile aynı biçim; input'ta target_text olmalı")
    p.add_argument("--out", required=True)
    r = sub.add_parser("run")
    r.add_argument("--jobs", required=True)
    r.add_argument("--judge", required=True, help="hakem adı (claude için hazır komut var)")
    r.add_argument("--cmd", help="hakem komutu; {prompt} / {prompt_file} yer tutucuları, yoksa stdin")
    r.add_argument("--out", required=True)
    r.add_argument("--workers", type=int, default=1)
    r.add_argument("--timeout", type=float, default=300)
    r.add_argument("--retries", type=int, default=1)
    r.add_argument("--rounds", help="ör. 1,2")
    r.add_argument("--direction")
    r.add_argument("--limit", type=int, help="ilk N madde (deneme için)")
    a = sub.add_parser("aggregate")
    a.add_argument("--jobs", required=True)
    a.add_argument("--results", nargs="+", required=True)
    a.add_argument("--human")
    a.add_argument("--council", choices=("unanimous", "majority"), default="majority")
    a.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        return {"prepare": cmd_prepare, "run": cmd_run, "aggregate": cmd_aggregate}[args.action](args)
    except FormError as exc:
        print(f"[{args.action}] DURDUR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
