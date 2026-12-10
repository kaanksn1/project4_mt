#!/usr/bin/env python3
"""DE→TR Kamu Bilgilendirme Seti: belge çiftlerinden cümle çifti çıkarır.

Girdi: belge çiftlerini listeleyen bir manifest (CSV). Her satırda aynı
belgenin Almanca aslı ve resmî Türkçe çevirisi bulunur (PDF, HTML veya TXT).

Akış:
  1. Metin çıkarma: PDF (pypdf), HTML (standart kütüphane) veya TXT.
  2. Satır birleştirme ve satır sonu tirelerini kaldırma.
  3. Cümle bölme: Almanca ve Türkçe kısaltma listeleriyle.
  4. Gürültü filtresi: çok kısa satırlar, telefon, URL, sayfa numarası.
  5. Sıralı hizalama: LaBSE gömmeleriyle dinamik programlama. 1-1, 1-0,
     0-1, 2-1 ve 1-2 adımları vardır; çıktıya yalnızca 1-1 eşleşmeler girer.
  6. 1-1 filtreleri: benzerlik eşiği, uzunluk oranı, sayıların eşitliği,
     çevrilmemiş cümle ve tekrar.
  7. Çıktı: proje şemasında JSONL (iki yön), hizalama raporu, değerlendirici
     için kontrol örneklemi ve özet.

Değerlendirilen NLLB modeli hizalamada KULLANILMAZ; aksi halde modelin
kendisi test verisini seçmiş olur.

Kullanım:
  python data_prep/custom/align_docs.py --manifest data_prep/custom/manifest.csv \\
      --out data/processed/custom
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

DEFAULT_MODEL = "sentence-transformers/LaBSE"
SRC_LANG, TGT_LANG = "deu_Latn", "tur_Latn"

# ---------------------------------------------------------------------------
# 1. Metin çıkarma
# ---------------------------------------------------------------------------


class _HTMLText(HTMLParser):
    """Blok etiketlerinde satır kırarak görünür metni toplar."""

    BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "br", "tr",
             "td", "th", "section", "article", "blockquote", "dd", "dt"}
    SKIP = {"script", "style", "noscript", "nav", "footer", "header", "svg", "form"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1
        elif tag in self.BLOCK:
            self.parts.append("\n\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip:
            self._skip -= 1
        elif tag in self.BLOCK:
            self.parts.append("\n\n")

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


PAGE_NO_RE = re.compile(r"\d{1,3}|-\s*\d{1,3}\s*-|Seite \d{1,3}( von \d{1,3})?|Sayfa \d{1,3}")


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:  # pragma: no cover - ortam hatası
            raise SystemExit("PDF için pypdf gerekli: pip install pypdf") from exc
        reader = PdfReader(str(path))  # şifreli resmî PDF'ler için cryptography gerekir
        pages = []
        for page in reader.pages:
            lines = (page.extract_text() or "").split("\n")
            # Sayfa numarası satırlarını at; sayfalar arası cümle bölünmesin diye
            # sayfaları boş satır olmadan birleştir.
            lines = [ln for ln in lines if not PAGE_NO_RE.fullmatch(ln.strip())]
            pages.append("\n".join(lines))
        return "\n".join(pages)
    if suffix in (".html", ".htm"):
        parser = _HTMLText()
        parser.feed(path.read_text(encoding="utf-8", errors="replace"))
        return "".join(parser.parts)
    if suffix in (".txt", ".md"):
        return path.read_text(encoding="utf-8")
    raise ValueError(f"desteklenmeyen dosya türü: {path}")


# ---------------------------------------------------------------------------
# 2. Satır birleştirme
# ---------------------------------------------------------------------------

BULLET_RE = re.compile(r"^\s*([•▪◦●■\-–—*Î]|\d{1,2}[.)]|[a-z][.)])\s+")
# Sözlük/bağlantı işaretleri ve Wingdings'ten gelen ok glifleri metinden silinir.
MARKER_RE = re.compile(r"[►▶▸➔➜➤🡺🡲→]\s*")
SECTION_HEADING_RE = re.compile(r"^\d{1,2}(\.\d{1,2})*\.?\s+\S")
TOC_RE = re.compile(r"\.{4,}|…{2,}")
END_PUNCT = tuple(".!?:;…")
LOWER_START_RE = re.compile(r"^[a-zäöüßçğıöşü]")


def to_blocks(text: str) -> list[str]:
    """Ham metni mantıksal bloklara (paragraf, madde, başlık) çevirir.

    PDF metninde paragraf içi satır sonları gelir. Satır, önceki satır
    noktalama ile bitmiyorsa ve madde imiyle başlamıyorsa önceki satıra
    eklenir. Satır sonu tiresi küçük harfle devam ediyorsa silinir
    (Kinder-|geld → Kindergeld); büyük harfle devam ediyorsa korunur
    (Kindergeld-|Antrag → Kindergeld-Antrag)."""
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00ad", "")  # yumuşak tire
    text = MARKER_RE.sub("", text)
    blocks: list[str] = []
    current = ""
    for raw_line in text.split("\n"):
        line = " ".join(raw_line.split())
        if TOC_RE.search(line):  # içindekiler satırı
            line = ""
        if not line:
            if current:
                blocks.append(current)
                current = ""
            continue
        if not current:
            current = line
            continue
        # Kısa ve büyük harfle devam edilen satır büyük olasılıkla başlıktır.
        heading = (len(current) < 40 and not current.endswith(("-", ","))
                   and not LOWER_START_RE.match(line))
        # "4.2 Meslek eğitimi" gibi numaralı bölüm başlıkları kendi bloğudur.
        section = SECTION_HEADING_RE.match(line) and not current.endswith(("-", ","))
        prev_section = (SECTION_HEADING_RE.match(current) and not current.endswith(END_PUNCT)
                        and not LOWER_START_RE.match(line))
        starts_new = (BULLET_RE.match(line) or current.endswith(END_PUNCT) or heading
                      or section or prev_section)
        if starts_new:
            blocks.append(current)
            current = line
        elif current.endswith("-") and len(current) > 1 and current[-2].isalpha():
            if LOWER_START_RE.match(line):
                current = current[:-1] + line
            else:
                current = current + line
        else:
            current = current + " " + line
    if current:
        blocks.append(current)
    return [BULLET_RE.sub("", b).strip() for b in blocks if b.strip()]


# ---------------------------------------------------------------------------
# 3. Cümle bölme
# ---------------------------------------------------------------------------

ABBREVIATIONS = {
    "deu_Latn": {
        "z.b.", "z. b.", "d.h.", "d. h.", "u.a.", "u. a.", "usw.", "bzw.", "ggf.",
        "evtl.", "ca.", "nr.", "abs.", "art.", "dr.", "prof.", "str.", "s.", "vgl.",
        "inkl.", "zzgl.", "sog.", "bspw.", "tel.", "e.v.", "ff.", "mio.", "mrd.",
        "i.d.r.", "i. d. r.", "u.u.", "u. u.", "o.ä.", "o. ä.", "z.t.", "z. t.",
        "geb.", "jan.", "feb.", "aug.", "sept.", "okt.", "nov.", "dez.", "ziff.",
    },
    "tur_Latn": {
        "vb.", "vs.", "örn.", "dr.", "prof.", "no.", "nr.", "bkz.", "t.c.", "sn.",
        "av.", "doç.", "yrd.", "yy.", "st.", "tel.", "mah.", "cad.", "sok.", "apt.",
        "s.", "md.", "fık.", "böl.",
    },
}

# Cümle sonu: noktalama + isteğe bağlı kapanış tırnağı/parantezi, boşluk,
# ardından (isteğe bağlı açılış tırnağıyla) büyük harf veya rakam.
BOUNDARY_RE = re.compile(r"([.!?…][\"”“’»)]*)(\s+)(?=[\"„“«(]*[A-ZÄÖÜÇĞİŞ0-9])")


def _protected(left: str, lang: str) -> bool:
    """Bölme noktasının solundaki parça kısaltma, baş harf veya sıra sayısıyla
    bitiyorsa True (orada bölünmez)."""
    tokens = left.split()
    if not tokens:
        return False
    last = tokens[-1].lower().strip("(\"„“«")
    two = " ".join(t.lower() for t in tokens[-2:])
    abbr = ABBREVIATIONS.get(lang, set())
    if last in abbr or two in abbr:
        return True
    if re.fullmatch(r"[a-zäöüçğış]\.", last):  # tek harf + nokta: baş harf, liste
        return True
    if re.fullmatch(r"\d{1,2}\.", last):  # sıra sayısı / tarih: "am 1. Januar"
        return True
    return False


def split_sentences(block: str, lang: str) -> list[str]:
    pieces, start = [], 0
    for m in BOUNDARY_RE.finditer(block):
        pieces.append(block[start:m.end(1)])
        start = m.end(2)
    pieces.append(block[start:])
    out: list[str] = []
    for piece in pieces:
        piece = piece.strip()
        if not piece:
            continue
        if out and _protected(out[-1], lang):
            out[-1] = out[-1] + " " + piece
        else:
            out.append(piece)
    return out


# ---------------------------------------------------------------------------
# 4. Gürültü filtresi
# ---------------------------------------------------------------------------

URL_RE = re.compile(r"(https?://|www\.)\S+|\S+@\S+\.\w+")
PHONE_RE = re.compile(r"(\+?\d[\d\s/()\-]{6,}\d)")
LETTER_RE = re.compile(r"[^\W\d_]", re.UNICODE)


def is_noise(sentence: str, min_words: int = 4) -> bool:
    words = sentence.split()
    if len(words) < min_words:
        return True
    letters = len(LETTER_RE.findall(sentence))
    if letters < 0.5 * len(sentence.replace(" ", "")):
        return True
    stripped = URL_RE.sub("", sentence)
    stripped = PHONE_RE.sub("", stripped)
    if len(stripped.split()) < min_words:
        return True
    return False


SENT_END_RE = re.compile(r"[.!?…][\"”“’»)]*$")


def segment(text: str, lang: str, min_words: int = 4, require_end_punct: bool = True) -> list[str]:
    """Metni filtrelenmiş cümle listesine çevirir. Noktalama ile bitmeyen
    parçalar (başlık, madde başlığı, tablo hücresi) varsayılan olarak atılır;
    test setine yalnızca tam cümleler girer."""
    sentences = []
    for block in to_blocks(text):
        for sent in split_sentences(block, lang):
            if is_noise(sent, min_words):
                continue
            if require_end_punct and not SENT_END_RE.search(sent):
                continue
            sentences.append(sent)
    return sentences


# ---------------------------------------------------------------------------
# 5. Sıralı hizalama
# ---------------------------------------------------------------------------


def _normalize_rows(vectors):
    out = []
    for v in vectors:
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        out.append([x / n for x in v])
    return out


def similarity_matrix(a, b):
    """Kosinüs benzerlik matrisi. numpy varsa onu kullanır."""
    try:
        import numpy as np

        a_ = np.asarray(a, dtype="float32")
        b_ = np.asarray(b, dtype="float32")
        if a_.size == 0 or b_.size == 0:
            return [[0.0] * len(b) for _ in range(len(a))]
        a_ /= np.linalg.norm(a_, axis=1, keepdims=True) + 1e-12
        b_ /= np.linalg.norm(b_, axis=1, keepdims=True) + 1e-12
        return (a_ @ b_.T).tolist()
    except ImportError:
        a_, b_ = _normalize_rows(a), _normalize_rows(b)
        return [[sum(x * y for x, y in zip(u, v)) for v in b_] for u in a_]


@dataclass
class AlignStep:
    kind: str            # "1-1", "1-0", "0-1", "2-1", "1-2"
    src: tuple           # kaynak cümle indeksleri
    tgt: tuple           # hedef cümle indeksleri
    score: float | None  # 1-1 ve birleşmeler için kosinüs benzerliği


def align(src_sents, tgt_sents, embed, skip_cost=0.3, merge_penalty=0.2):
    """Monoton (sırayı koruyan) hizalama. embed(list[str]) -> list[vector].

    Maliyetler: 1-1 = 1 - cos; 2-1 / 1-2 = 1 - cos(birleşik) + ceza;
    1-0 / 0-1 = skip_cost. En düşük toplam maliyetli yol seçilir.

    Birleşme cezası, ilgisiz bir cümleyi birleşmeye katmak yerine atlamayı
    ucuz tutar; gerçek 2-1 / 1-2 bölünmelerde birleşik benzerlik yüksek
    olduğu için birleşme yine seçilir."""
    n, m = len(src_sents), len(tgt_sents)
    if n == 0 or m == 0:
        return [AlignStep("1-0", (i,), (), None) for i in range(n)] + \
               [AlignStep("0-1", (), (j,), None) for j in range(m)]
    src2 = [src_sents[i] + " " + src_sents[i + 1] for i in range(n - 1)]
    tgt2 = [tgt_sents[j] + " " + tgt_sents[j + 1] for j in range(m - 1)]
    vecs = embed(list(src_sents) + src2 + list(tgt_sents) + tgt2)
    e_s, e_s2 = vecs[:n], vecs[n:n + len(src2)]
    e_t, e_t2 = vecs[n + len(src2):n + len(src2) + m], vecs[n + len(src2) + m:]
    sim11 = similarity_matrix(e_s, e_t)
    sim21 = similarity_matrix(e_s2, e_t) if src2 else []
    sim12 = similarity_matrix(e_s, e_t2) if tgt2 else []

    INF = float("inf")
    cost = [[INF] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    cost[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            c = cost[i][j]
            if c == INF:
                continue
            cands = []
            if i < n and j < m:
                cands.append((i + 1, j + 1, c + 1 - sim11[i][j], "1-1"))
            if i < n:
                cands.append((i + 1, j, c + skip_cost, "1-0"))
            if j < m:
                cands.append((i, j + 1, c + skip_cost, "0-1"))
            if i + 1 < n and j < m:
                cands.append((i + 2, j + 1, c + 1 - sim21[i][j] + merge_penalty, "2-1"))
            if i < n and j + 1 < m:
                cands.append((i + 1, j + 2, c + 1 - sim12[i][j] + merge_penalty, "1-2"))
            for ni, nj, nc, kind in cands:
                if nc < cost[ni][nj] - 1e-12:
                    cost[ni][nj] = nc
                    back[ni][nj] = (i, j, kind)
    steps = []
    i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, kind = back[i][j]
        src_idx = tuple(range(pi, i))
        tgt_idx = tuple(range(pj, j))
        if kind == "1-1":
            score = sim11[pi][pj]
        elif kind == "2-1":
            score = sim21[pi][pj]
        elif kind == "1-2":
            score = sim12[pi][pj]
        else:
            score = None
        steps.append(AlignStep(kind, src_idx, tgt_idx, score))
        i, j = pi, pj
    steps.reverse()
    return steps


# ---------------------------------------------------------------------------
# 6. 1-1 filtreleri
# ---------------------------------------------------------------------------

NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")


def numbers_in(text: str) -> list[str]:
    """Sayıları ayırıcısız karşılaştırma anahtarına çevirir: 1.500,00 → 150000."""
    return sorted(re.sub(r"[.,]", "", n).lstrip("0") or "0" for n in NUMBER_RE.findall(text))


def norm_key(text: str) -> str:
    text = unicodedata.normalize("NFC", text).replace("İ", "i").replace("I", "ı").lower()
    text = "".join(" " if unicodedata.category(ch).startswith("P") else ch for ch in text)
    return " ".join(text.split())


@dataclass
class Filters:
    min_score: float = 0.70
    min_ratio: float = 1 / 2.2
    max_ratio: float = 2.2
    require_same_numbers: bool = True
    max_words: int = 80


def judge_pair(src: str, tgt: str, score: float, f: Filters) -> str | None:
    """Ret nedenini döndürür; çift kabul edilirse None."""
    if score < f.min_score:
        return f"benzerlik<{f.min_score:.2f}"
    ratio = len(src) / max(len(tgt), 1)
    if ratio < f.min_ratio or ratio > f.max_ratio:
        return f"uzunluk_orani={ratio:.2f}"
    if f.require_same_numbers and numbers_in(src) != numbers_in(tgt):
        return "sayilar_farkli"
    if norm_key(src) == norm_key(tgt):
        return "cevrilmemis"
    if len(src.split()) > f.max_words or len(tgt.split()) > f.max_words:
        return "cok_uzun"
    return None


# ---------------------------------------------------------------------------
# 7. Manifest ve çalıştırma
# ---------------------------------------------------------------------------

MANIFEST_FIELDS = ("doc_id", "publisher", "title", "edition", "url_de", "url_tr", "path_de", "path_tr")


@dataclass
class DocResult:
    doc_id: str
    n_src: int
    n_tgt: int
    steps: list
    rows: list = field(default_factory=list)  # (src, tgt, score, reason)


def read_manifest(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise SystemExit(f"manifest boş: {path}")
    missing = [f for f in MANIFEST_FIELDS if f not in rows[0]]
    if missing:
        raise SystemExit(f"manifest sütunları eksik: {', '.join(missing)}")
    ids = [r["doc_id"] for r in rows]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f"tekrar eden doc_id: {', '.join(sorted(dup))}")
    return rows


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def process(manifest_rows, base_dir: Path, embed, filters: Filters, min_words: int = 4):
    results = []
    for row in manifest_rows:
        de = segment(extract_text(base_dir / row["path_de"]), SRC_LANG, min_words)
        tr = segment(extract_text(base_dir / row["path_tr"]), TGT_LANG, min_words)
        steps = align(de, tr, embed)
        res = DocResult(row["doc_id"], len(de), len(tr), steps)
        for st in steps:
            if st.kind == "1-1":
                s, t = de[st.src[0]], tr[st.tgt[0]]
                res.rows.append((s, t, st.score, judge_pair(s, t, st.score, filters), st))
        results.append(res)
    return results


def build_outputs(results, seed: int, sample_size: int, max_per_doc: int | None = None):
    """Kabul edilen çiftlere kimlik verir, tekrarları atar. max_per_doc
    verilirse her belgeden en çok o kadar çift (seed'li seçimle, belge
    sırası korunarak) alınır; böylece tek belge seti domine etmez."""
    records, report = [], []
    seen = {}
    counter = 0
    for res in results:
        keep_idx = None
        if max_per_doc is not None:
            ok = [k for k, row in enumerate(res.rows) if row[3] is None]
            if len(ok) > max_per_doc:
                keep_idx = set(random.Random(f"{seed}:{res.doc_id}").sample(ok, max_per_doc))
        for k, (s, t, score, reason, st) in enumerate(res.rows):
            key = norm_key(s)
            if reason is None and keep_idx is not None and k not in keep_idx:
                reason = "belge_kotasi"
            if reason is None and key in seen:
                reason = f"tekrar:{seen[key]}"
            eid = ""
            if reason is None:
                counter += 1
                eid = f"custom-{counter:04d}"
                seen[key] = eid
                records.append({"example_id": eid, "source_text": s, "target_text": t,
                                "split": "test", "group_id": res.doc_id})
            report.append({"example_id": eid, "doc_id": res.doc_id, "src_index": st.src[0],
                           "tgt_index": st.tgt[0], "score": f"{score:.4f}",
                           "decision": "kabul" if reason is None else "ret", "reason": reason or "",
                           "source_text": s, "target_text": t})
    rng = random.Random(seed)
    sample = rng.sample(records, min(sample_size, len(records)))
    sample.sort(key=lambda r: r["example_id"])
    return records, report, sample


def write_jsonl(path: Path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def reversed_records(records):
    return [{**r, "source_text": r["target_text"], "target_text": r["source_text"]} for r in records]


def write_outputs(out: Path, results, records, report, sample, meta):
    out.mkdir(parents=True, exist_ok=True)
    write_jsonl(out / "custom_deu_Latn-tur_Latn.jsonl", records)
    write_jsonl(out / "custom_tur_Latn-deu_Latn.jsonl", reversed_records(records))
    with open(out / "alignment_report.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(report[0].keys()) if report else ["example_id"],
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(report)
    with open(out / "alignment_check_sample.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["example_id", "Almanca", "Türkçe", "Aynı anlam? (Evet/Kısmen/Hayır)", "Not"])
        for r in sample:
            w.writerow([r["example_id"], r["source_text"], r["target_text"], "", ""])
    (out / "summary.md").write_text(render_summary(results, records, meta), encoding="utf-8")


def render_summary(results, records, meta) -> str:
    lines = ["# DE→TR Kamu Bilgilendirme Seti — hizalama özeti\n"]
    for k, v in meta.items():
        lines.append(f"- {k}: `{v}`")
    lines.append(f"\n**Kabul edilen çift: {len(records)}**\n")
    lines.append("| doc_id | DE cümle | TR cümle | 1-1 aday | Kabul | Ret (nedenler) | Birleşme (2-1/1-2) | Atlanan (1-0/0-1) |")
    lines.append("|---|---|---|---|---|---|---|---|")
    accepted = {}
    for r in records:
        accepted[r["group_id"]] = accepted.get(r["group_id"], 0) + 1
    for res in results:
        reasons = {}
        for *_, reason, _st in res.rows:
            if reason:
                k = reason.split("=")[0].split("<")[0].split(":")[0]
                reasons[k] = reasons.get(k, 0) + 1
        merges = sum(1 for s in res.steps if s.kind in ("2-1", "1-2"))
        skips = sum(1 for s in res.steps if s.kind in ("1-0", "0-1"))
        rtxt = ", ".join(f"{k} {v}" for k, v in sorted(reasons.items())) or "—"
        lines.append(f"| {res.doc_id} | {res.n_src} | {res.n_tgt} | {len(res.rows)} | "
                     f"{accepted.get(res.doc_id, 0)} | {rtxt} | {merges} | {skips} |")
    lines.append("\nYalnızca 1-1 eşleşmeler çıktıya girer. Birleşmeler ve atlananlar raporda sayılır.")
    return "\n".join(lines) + "\n"


def labse_embedder(model_name: str, batch_size: int = 32):
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:  # pragma: no cover - ortam hatası
        raise SystemExit("pip install -r data_prep/custom/requirements.txt") from exc
    model = SentenceTransformer(model_name)

    def embed(texts):
        return model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                            show_progress_bar=False).tolist()
    return embed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="DE→TR belge çiftlerinden cümle çifti çıkarır")
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--out", type=Path, default=Path("data/processed/custom"))
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--min-score", type=float, default=0.70)
    ap.add_argument("--min-words", type=int, default=4)
    ap.add_argument("--allow-number-mismatch", action="store_true",
                    help="Sayıları farklı çiftleri atma (varsayılan: at)")
    ap.add_argument("--max-per-doc", type=int, default=None,
                    help="Her belgeden en çok bu kadar çift al (çeşitlilik için)")
    ap.add_argument("--seed", type=int, default=20261210)
    ap.add_argument("--sample-size", type=int, default=20)
    ap.add_argument("--dump-sentences", action="store_true",
                    help="Hizalamadan önce cümle bölme sonucunu <out>/sentences/ altına yaz")
    args = ap.parse_args(argv)

    rows = read_manifest(args.manifest)
    base = args.manifest.parent
    for r in rows:
        for key in ("path_de", "path_tr"):
            if not (base / r[key]).is_file():
                raise SystemExit(f"{r['doc_id']}: dosya yok: {base / r[key]}")

    if args.dump_sentences:
        d = args.out / "sentences"
        d.mkdir(parents=True, exist_ok=True)
        for r in rows:
            for key, lang in (("path_de", SRC_LANG), ("path_tr", TGT_LANG)):
                sents = segment(extract_text(base / r[key]), lang, args.min_words)
                (d / f"{r['doc_id']}.{lang}.txt").write_text("\n".join(sents) + "\n", encoding="utf-8")
        print(f"[align_docs] cümleler yazıldı: {d}", file=sys.stderr)

    filters = Filters(min_score=args.min_score, require_same_numbers=not args.allow_number_mismatch)
    embed = labse_embedder(args.model)
    results = process(rows, base, embed, filters, args.min_words)
    records, report, sample = build_outputs(results, args.seed, args.sample_size, args.max_per_doc)
    meta = {
        "manifest": f"{args.manifest} (sha256 {sha256_file(args.manifest)[:16]}…)",
        "model": args.model,
        "min_score": args.min_score,
        "min_words": args.min_words,
        "sayi_esitligi": "zorunlu" if filters.require_same_numbers else "kapalı",
        "seed": args.seed,
        "max_per_doc": args.max_per_doc or "yok",
    }
    for r in rows:
        meta[f"{r['doc_id']} sha256"] = (f"de {sha256_file(base / r['path_de'])[:16]}… / "
                                         f"tr {sha256_file(base / r['path_tr'])[:16]}…")
    write_outputs(args.out, results, records, report, sample, meta)
    print(f"[align_docs] {len(rows)} belge | {len(records)} çift kabul | çıktı: {args.out}", file=sys.stderr)
    return 0 if records else 1


if __name__ == "__main__":
    sys.exit(main())
