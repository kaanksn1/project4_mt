"""custom/align_docs.py için birim testleri. Gerçek model indirmez; sahte
bir gömme fonksiyonu kullanır.

Çalıştırma (repo kökünden):  python -m unittest discover -s data_prep/tests -v
"""
import csv
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "custom"))

import align_docs as ad  # noqa: E402
import check_data as cd  # noqa: E402


def fake_embedder(lexicon):
    """Her metni, içindeki kavram kimliklerinin torba vektörüne çevirir.
    lexicon: kelime -> kavram. Aynı kavramı taşıyan DE ve TR cümleler benzer olur."""
    concepts = sorted(set(lexicon.values()))
    index = {c: i for i, c in enumerate(concepts)}

    def embed(texts):
        out = []
        for t in texts:
            v = [0.0] * (len(concepts) + 1)
            for w in ad.norm_key(t).split():
                if w in lexicon:
                    v[index[lexicon[w]]] += 1.0
            v[-1] = 0.05  # sıfır vektörü önler
            out.append(v)
        return out
    return embed


LEX = {
    # kavram: kindergeld
    "kindergeld": "kg", "çocuk": "kg", "parası": "kg",
    # kavram: antrag
    "antrag": "ant", "stellen": "ant", "başvuru": "ant", "yapmalısınız": "ant",
    # kavram: monat
    "monat": "mon", "monatlich": "mon", "aylık": "mon", "ay": "mon",
    # kavram: familienkasse
    "familienkasse": "fk", "aile": "fk", "kasası": "fk",
    # kavram: schule
    "schule": "sch", "okul": "sch", "okula": "sch",
    # kavram: arzt
    "arzt": "doc", "doktor": "doc", "doktora": "doc",
}


class BlockTests(unittest.TestCase):
    def test_joins_wrapped_lines_and_dehyphenates(self):
        text = "Das Kinder-\ngeld wird monatlich\nausgezahlt.\nDer Kindergeld-\nAntrag ist kostenlos."
        self.assertEqual(ad.to_blocks(text),
                         ["Das Kindergeld wird monatlich ausgezahlt.",
                          "Der Kindergeld-Antrag ist kostenlos."])

    def test_bullets_start_new_blocks_and_are_stripped(self):
        text = "Sie brauchen folgende Unterlagen:\n• die Geburtsurkunde des Kindes\n• Ihre Steuer-ID"
        self.assertEqual(ad.to_blocks(text),
                         ["Sie brauchen folgende Unterlagen:", "die Geburtsurkunde des Kindes", "Ihre Steuer-ID"])

    def test_markers_removed(self):
        self.assertEqual(ad.to_blocks("Das ist eine ►Steuervergütung für ►Eltern."),
                         ["Das ist eine Steuervergütung für Eltern."])
        self.assertEqual(ad.to_blocks("Î alle steuerpflichtigen Einkünfte hier"),
                         ["alle steuerpflichtigen Einkünfte hier"])

    def test_section_heading_is_own_block(self):
        text = ("Bir önceki paragrafın son cümlesi burada bitiyor.\n"
                "4.2 Meslek eğitimine devam eden çocuklar\n"
                "Bir çocuk meslek eğitimine devam ettiği sürece çocuk parası ödenir.")
        self.assertEqual(ad.to_blocks(text)[1:], ["4.2 Meslek eğitimine devam eden çocuklar",
                                                  "Bir çocuk meslek eğitimine devam ettiği sürece çocuk parası ödenir."])

    def test_toc_lines_dropped(self):
        self.assertEqual(ad.to_blocks("2. Çocuk parası miktarı.............. 5\nMetin burada devam eder."),
                         ["Metin burada devam eder."])

    def test_blank_line_separates_and_soft_hyphen_removed(self):
        self.assertEqual(ad.to_blocks("Erster Absatz hier\n\nZwei­ter Absatz"),
                         ["Erster Absatz hier", "Zweiter Absatz"])


class SentenceSplitTests(unittest.TestCase):
    def test_german_abbreviations_not_split(self):
        s = "Sie brauchen z. B. eine Geburtsurkunde. Danach stellen Sie den Antrag."
        self.assertEqual(ad.split_sentences(s, "deu_Latn"),
                         ["Sie brauchen z. B. eine Geburtsurkunde.", "Danach stellen Sie den Antrag."])

    def test_german_ordinal_date_not_split(self):
        s = "Die Zahlung beginnt am 1. Januar. Sie erhalten einen Bescheid."
        self.assertEqual(ad.split_sentences(s, "deu_Latn"),
                         ["Die Zahlung beginnt am 1. Januar.", "Sie erhalten einen Bescheid."])

    def test_turkish_abbreviations_not_split(self):
        s = "Doğum belgesi, kimlik vb. belgeler gerekir. Başvuru ücretsizdir."
        self.assertEqual(ad.split_sentences(s, "tur_Latn"),
                         ["Doğum belgesi, kimlik vb. belgeler gerekir.", "Başvuru ücretsizdir."])

    def test_turkish_capital_dotted_i_starts_sentence(self):
        s = "Form doldurulur. İkinci adımda imza atılır."
        self.assertEqual(len(ad.split_sentences(s, "tur_Latn")), 2)

    def test_closing_quote_stays_with_sentence(self):
        s = "Er sagte „Hallo.“ Dann ging er."
        self.assertEqual(ad.split_sentences(s, "deu_Latn"), ["Er sagte „Hallo.“", "Dann ging er."])

    def test_lowercase_after_period_not_split(self):
        s = "Siehe Abschnitt 3.2 und die nächste Seite."
        self.assertEqual(ad.split_sentences(s, "deu_Latn"), [s])


class NoiseTests(unittest.TestCase):
    def test_short_and_contact_lines_are_noise(self):
        for s in ("Seite 3", "Tel. 0800 4 5555 30", "www.familienkasse.de", "Kontakt: info@example.de",
                  "12.03.2026 / 14:00 Uhr", "Inhalt"):
            self.assertTrue(ad.is_noise(s), s)

    def test_normal_sentence_kept(self):
        self.assertFalse(ad.is_noise("Das Kindergeld beträgt 255 Euro im Monat."))

    def test_segment_drops_headings_without_final_punctuation(self):
        text = "Çocuk Parası Bilgi Notu\n\nÇocuk parası her ay ödenir. Başvuru ücretsizdir ve kolaydır."
        self.assertEqual(ad.segment(text, "tur_Latn"),
                         ["Çocuk parası her ay ödenir.", "Başvuru ücretsizdir ve kolaydır."])
        self.assertIn("Çocuk Parası Bilgi Notu", ad.segment(text, "tur_Latn", require_end_punct=False))


class AlignTests(unittest.TestCase):
    embed = staticmethod(fake_embedder(LEX))

    def test_one_to_one_in_order(self):
        de = ["Das Kindergeld wird monatlich gezahlt.", "Den Antrag stellen Sie bei der Familienkasse."]
        tr = ["Çocuk parası aylık ödenir.", "Başvuru aile kasası üzerinden yapılmalısınız."]
        steps = ad.align(de, tr, self.embed)
        self.assertEqual([(s.kind, s.src, s.tgt) for s in steps], [("1-1", (0,), (0,)), ("1-1", (1,), (1,))])

    def test_extra_sentence_on_one_side_is_skipped(self):
        de = ["Das Kindergeld wird monatlich gezahlt.", "Gehen Sie mit dem Kind zum Arzt.",
              "Die Schule informiert die Eltern."]
        tr = ["Çocuk parası aylık ödenir.", "Okul velileri bilgilendirir."]
        steps = ad.align(de, tr, self.embed)
        pairs = [(s.src, s.tgt) for s in steps if s.kind == "1-1"]
        self.assertEqual(pairs, [((0,), (0,)), ((2,), (1,))])
        self.assertIn(("1-0", (1,), ()), [(s.kind, s.src, s.tgt) for s in steps])

    def test_two_to_one_merge(self):
        de = ["Das Kindergeld wird monatlich gezahlt.", "Die Familienkasse zahlt es.", "Die Schule beginnt."]
        tr = ["Çocuk parası aile kasası tarafından aylık ödenir.", "Okul başlar ve devam eder."]
        steps = ad.align(de, tr, self.embed)
        self.assertEqual(steps[0].kind, "2-1")
        self.assertEqual(steps[0].src, (0, 1))

    def test_empty_side(self):
        steps = ad.align(["Das Kindergeld wird gezahlt."], [], self.embed)
        self.assertEqual([s.kind for s in steps], ["1-0"])

    def test_order_is_monotonic(self):
        de = ["Die Schule informiert.", "Das Kindergeld kommt monatlich."]
        tr = ["Çocuk parası aylık gelir.", "Okul bilgilendirir."]
        steps = ad.align(de, tr, self.embed)
        srcs = [i for s in steps for i in s.src]
        tgts = [j for s in steps for j in s.tgt]
        self.assertEqual(srcs, sorted(srcs))
        self.assertEqual(tgts, sorted(tgts))


class FilterTests(unittest.TestCase):
    f = ad.Filters()

    def test_accepts_good_pair(self):
        self.assertIsNone(ad.judge_pair("Das Kindergeld beträgt 255 Euro.", "Çocuk parası 255 avrodur.", 0.9, self.f))

    def test_low_score_rejected(self):
        self.assertTrue(ad.judge_pair("Das ist ein Satz hier.", "Bu bir cümle burada.", 0.5, self.f).startswith("benzerlik"))

    def test_number_mismatch_rejected_and_formats_normalized(self):
        self.assertEqual(ad.judge_pair("Es sind 1.500 Euro.", "Bu 2.000 avrodur.", 0.9, self.f), "sayilar_farkli")
        self.assertIsNone(ad.judge_pair("Es sind 1.500,00 Euro.", "Bu 1500,00 avrodur.", 0.9, self.f))

    def test_length_ratio_rejected(self):
        r = ad.judge_pair("Kurz hier ist es.", "Bu cümle çok çok çok çok çok çok daha uzun bir çeviri metnidir.", 0.9, self.f)
        self.assertTrue(r.startswith("uzunluk_orani"))

    def test_untranslated_rejected(self):
        self.assertEqual(ad.judge_pair("Familienkasse Nürnberg Nord", "Familienkasse Nürnberg Nord", 0.99, self.f),
                         "cevrilmemis")


class EndToEndTests(unittest.TestCase):
    DE = ("Merkblatt Kindergeld\n\n"
          "Das Kindergeld wird monatlich gezahlt. Den Antrag stellen Sie bei der Familienkasse.\n"
          "Gehen Sie mit dem Kind zum Arzt.\n\n"
          "Tel. 0800 4 5555 30\n\n"
          "Die Schule informiert die Eltern über das Kindergeld.\n")
    TR = ("Çocuk Parası Bilgi Notu\n\n"
          "Çocuk parası aylık ödenir. Başvuru aile kasası üzerinden yapılmalısınız.\n"
          "Çocukla birlikte doktora gidin ve kontrol ettirin.\n\n"
          "Okul velileri çocuk parası konusunda bilgilendirir.\n")

    def _run(self, tmp):
        base = Path(tmp)
        (base / "kg.de.txt").write_text(self.DE, encoding="utf-8")
        (base / "kg.tr.txt").write_text(self.TR, encoding="utf-8")
        (base / "kg2.de.txt").write_text("Das Kindergeld wird monatlich gezahlt.\n", encoding="utf-8")
        (base / "kg2.tr.txt").write_text("Çocuk parası aylık ödenir.\n", encoding="utf-8")
        manifest = base / "manifest.csv"
        with open(manifest, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(ad.MANIFEST_FIELDS)
            w.writerow(["kg", "Familienkasse", "Merkblatt", "2026", "u1", "u2", "kg.de.txt", "kg.tr.txt"])
            w.writerow(["kg2", "Familienkasse", "Kopie", "2026", "u3", "u4", "kg2.de.txt", "kg2.tr.txt"])
        rows = ad.read_manifest(manifest)
        results = ad.process(rows, base, fake_embedder(LEX), ad.Filters(min_score=0.6))
        return ad.build_outputs(results, seed=1, sample_size=20)

    def test_records_pass_final_eval_check_and_ids_are_stable(self):
        with tempfile.TemporaryDirectory() as tmp:
            records, report, sample = self._run(tmp)
            records2, _, _ = self._run(tmp)
        self.assertEqual(records, records2)
        self.assertGreaterEqual(len(records), 3)
        self.assertEqual(records[0]["example_id"], "custom-0001")
        self.assertTrue(all(r["split"] == "test" for r in records))
        findings, valid, _ = cd.check_records(list(enumerate(records, 1)), "deu_Latn", "tur_Latn", final_eval=True)
        self.assertFalse([f for f in findings if f[2] == cd.STOP])
        # İkinci belgedeki aynı cümle tekrar olarak reddedilir.
        self.assertTrue(any(r["reason"].startswith("tekrar:") for r in report))
        # Telefon satırı çıktıya girmez.
        self.assertFalse(any("0800" in r["source_text"] for r in records))

    def test_write_outputs_both_directions(self):
        with tempfile.TemporaryDirectory() as tmp:
            records, report, sample = self._run(tmp)
            out = Path(tmp) / "out"
            ad.write_outputs(out, [], records, report, sample, {"model": "fake"})
            fwd = [json.loads(l) for l in (out / "custom_deu_Latn-tur_Latn.jsonl").read_text(encoding="utf-8").splitlines()]
            rev = [json.loads(l) for l in (out / "custom_tur_Latn-deu_Latn.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual([r["example_id"] for r in fwd], [r["example_id"] for r in rev])
            self.assertEqual(fwd[0]["source_text"], rev[0]["target_text"])
            with open(out / "alignment_check_sample.csv", encoding="utf-8-sig") as fh:
                header = next(csv.reader(fh))
            self.assertIn("Aynı anlam? (Evet/Kısmen/Hayır)", header)
            self.assertTrue((out / "summary.md").exists())

    def test_max_per_doc_caps_each_document(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "kg.de.txt").write_text(self.DE, encoding="utf-8")
            (base / "kg.tr.txt").write_text(self.TR, encoding="utf-8")
            rows = [{"doc_id": "kg", "path_de": "kg.de.txt", "path_tr": "kg.tr.txt"}]
            results = ad.process(rows, base, fake_embedder(LEX), ad.Filters(min_score=0.6))
            full, _, _ = ad.build_outputs(results, seed=1, sample_size=5)
            capped, report, _ = ad.build_outputs(results, seed=1, sample_size=5, max_per_doc=2)
            capped2, _, _ = ad.build_outputs(results, seed=1, sample_size=5, max_per_doc=2)
        self.assertGreater(len(full), 2)
        self.assertEqual(len(capped), 2)
        self.assertEqual(capped, capped2)
        self.assertTrue(any(r["reason"] == "belge_kotasi" for r in report))

    def test_manifest_duplicate_doc_id_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = Path(tmp) / "m.csv"
            m.write_text(",".join(ad.MANIFEST_FIELDS) + "\n" + "a,p,t,e,u,u,x,y\n" * 2, encoding="utf-8")
            with self.assertRaises(SystemExit):
                ad.read_manifest(m)


class HTMLTests(unittest.TestCase):
    def test_html_text_skips_scripts_and_breaks_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.html"
            p.write_text("<html><nav>Menü</nav><script>var a=1;</script><p>Erster Satz hier.</p>"
                         "<p>Zweiter&nbsp;Satz hier.</p></html>", encoding="utf-8")
            blocks = ad.to_blocks(ad.extract_text(p))
        self.assertEqual(blocks, ["Erster Satz hier.", "Zweiter Satz hier."])


if __name__ == "__main__":
    unittest.main()
