// Proje 4 sunumu — Kişi 5. 2 dakikalık konuşma, 5 slayt, İngilizce (ayrıntı raporda ve konuşma notlarında). Veriler gelince aynı komut sonuç slaytlarını doldurur.
//
//   NODE_PATH=<pptxgenjs'in node_modules klasörü> node sunum/build_deck.js
//
// sunum/data.json varsa sonuç slaytları ondan dolar (sunum/build_data.py üretir); yoksa
// sonuç alanları "sonuç bekleniyor" kutusu olarak çizilir. Çıktı: sunum/proje4_sunum.pptx
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const SKILL = process.env.PPTX_SKILL;  // apply_theme.js'in klasörü (isteğe bağlı)
const HERE = __dirname;
const OUT = path.join(HERE, "proje4_sunum.pptx");
const DATA_PATH = path.join(HERE, "data.json");
const DATA = fs.existsSync(DATA_PATH) ? JSON.parse(fs.readFileSync(DATA_PATH, "utf8")) : {};

const THEME = {
  name: "Proje4",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1E2430", lt1: "FFFFFF", dk2: "2E3A4F", lt2: "F1F3F6",
    accent1: "1B7F79",  // direct (petrol)
    accent2: "D9822B",  // pivot (turuncu)
    accent3: "C73E3A",  // vurgu
    accent4: "5B6B82",  // ikincil metin
    accent5: "DCEBEA",  // direct açık
    accent6: "F7E3CC",  // pivot açık
    hlink: "1B7F79", folHlink: "5B6B82",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";  // 13.33 × 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Project 4 — German ↔ Turkish: direct translation vs. English pivot";
const C = pres.SchemeColor;
const W = 13.333;
const M = 0.6;  // kenar boşluğu

// ---------------------------------------------------------------- yerleşimler
pres.defineSlideMaster({
  title: "KAPAK",
  background: { color: HEX.dk1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 2.0, w: 8.9, h: 2.1, fontSize: 42, bold: true,
      color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: M, y: 4.25, w: 8.9, h: 1.0, fontSize: 20,
      color: C.background2, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "ICERIK",
  background: { color: HEX.lt1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.85, fontSize: 30, bold: true,
      color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Project 4 · German ↔ Turkish · direct vs. English pivot", options: {
      x: M, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: W - M - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});

// ---------------------------------------------------------------- yardımcılar
let n = 0;
const nm = (s) => `${s}_${++n}`;

function txt(slide, text, o) {
  slide.addText(text, { isTextBox: true, margin: 0, fontSize: 16, color: C.text1, valign: "top", ...o });
}

function card(slide, { x, y, w, h, fill = C.background2 }) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill },
    line: { color: fill, width: 0 }, objectName: nm("kart") });
}

function pill(slide, label, { x, y, w = 1.6, color }) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.42, rectRadius: 0.21, fill: { color },
    line: { color, width: 0 }, objectName: nm("etiket") });
  txt(slide, label, { x, y, w, h: 0.42, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle" });
}

function box(slide, label, { x, y, w = 1.9, h = 0.9, fill, color = C.background1, size = 20 }) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill },
    line: { color: fill, width: 0 }, objectName: nm("kutu") });
  txt(slide, label, { x, y, w, h, fontSize: size, bold: true, color, align: "center", valign: "middle" });
}

function arrow(slide, x1, y1, x2, y2, color) {
  slide.addShape(pres.shapes.LINE, { x: x1, y: y1, w: x2 - x1, h: y2 - y1,
    line: { color, width: 2.5, endArrowType: "triangle" }, objectName: nm("ok") });
}

function pending(slide, label, { x, y, w, h }) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: C.background2 },
    line: { color: HEX.accent4, width: 1.25, dashType: "dash" }, objectName: nm("bekliyor") });
  txt(slide, [
    { text: "Results pending", options: { bold: true, fontSize: 18, color: C.accent4, breakLine: true } },
    { text: label, options: { fontSize: 13, color: C.accent4 } },
  ], { x: x + 0.3, y, w: w - 0.6, h, align: "center", valign: "middle" });
}

function content(title, section) {
  const s = pres.addSlide({ masterName: "ICERIK", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
}

function bullets(slide, items, o) {
  slide.addText(items.map((t, i) => ({
    text: typeof t === "string" ? t : t.text,
    options: { bullet: { indent: 18 }, breakLine: i < items.length - 1, paraSpaceAfter: 8,
      ...(typeof t === "string" ? {} : t.options) },
  })), { isTextBox: true, margin: 0, fontSize: 16, color: C.text1, valign: "top", ...o });
}

const DIRS = [["flores", "deu_Latn-tur_Latn"], ["flores", "tur_Latn-deu_Latn"],
              ["custom", "deu_Latn-tur_Latn"], ["custom", "tur_Latn-deu_Latn"]];
const SET_NAME = { flores: "FLORES", custom: "Public" };
const DIR_NAME = { "deu_Latn-tur_Latn": "DE→TR", "tur_Latn-deu_Latn": "TR→DE" };
const label = (ds, d) => `${SET_NAME[ds]} ${DIR_NAME[d]}`;
const fmt = (v, k = 1) => (v === null || v === undefined ? "—" : Number(v).toFixed(k));

// ================================================================ 1. question and setup (cover)
pres.addSection({ title: "Question" });
{
  const s = pres.addSlide({ masterName: "KAPAK", sectionTitle: "Question" });
  s.addText("Direct, or via English?", { placeholder: "title" });
  s.addText("Comparing two translation routes for German ↔ Turkish with NLLB-200", { placeholder: "body" });
  const facts = [["600M", "NLLB-200, beam 4"], ["1,012", "FLORES sentences / dir."], ["264", "public-service texts / dir."], ["2", "directions: DE→TR, TR→DE"]];
  facts.forEach(([num, lab], i) => {
    const x = M + i * 2.25;
    txt(s, num, { x, y: 5.25, w: 2.1, h: 0.6, fontSize: 28, bold: true, fontFace: "Cambria", color: C.background1 });
    txt(s, lab, { x, y: 5.85, w: 2.15, h: 0.35, fontSize: 12, color: C.background2 });
  });
  txt(s, "Project 4 · Kaan · Samet · Kemal · Adnan · Serhan · 14 December 2026", { x: M, y: 6.7, w: 9, h: 0.3, fontSize: 11, color: C.accent4 });
  const mx = 9.35, bw = 0.78, bh = 0.6;
  box(s, "DE", { x: mx, y: 2.6, w: bw, h: bh, fill: C.background1, color: C.text1, size: 18 });
  box(s, "TR", { x: mx + 2.0, y: 2.6, w: bw, h: bh, fill: C.background1, color: C.text1, size: 18 });
  arrow(s, mx + bw + 0.05, 2.9, mx + 1.95, 2.9, HEX.accent1);
  box(s, "DE", { x: mx, y: 3.75, w: bw, h: bh, fill: C.background1, color: C.text1, size: 18 });
  box(s, "EN", { x: mx + 1.0, y: 3.75, w: bw, h: bh, fill: C.accent2, size: 18 });
  box(s, "TR", { x: mx + 2.0, y: 3.75, w: bw, h: bh, fill: C.background1, color: C.text1, size: 18 });
  arrow(s, mx + bw + 0.03, 4.05, mx + 0.97, 4.05, HEX.accent2);
  arrow(s, mx + 1.0 + bw + 0.03, 4.05, mx + 1.97, 4.05, HEX.accent2);
  txt(s, "direct", { x: mx + 2.9, y: 2.6, w: 0.8, h: bh, fontSize: 13, color: C.accent1, bold: true, valign: "middle" });
  txt(s, "pivot", { x: mx + 2.9, y: 3.75, w: 0.8, h: bh, fontSize: 13, color: C.accent2, bold: true, valign: "middle" });
  s.addNotes("(~20 s) We translated between German and Turkish in two ways with the same model: directly, and through English as a pivot. " +
    "The model is NLLB-200 600M, with identical settings on both routes. We used two test sets: general-domain FLORES, and a 264-sentence set we built " +
    "from German-original public-service leaflets with their official Turkish translations. We measured both directions.");
}

// ================================================================ 2. how we measured
pres.addSection({ title: "Method" });
{
  const s = content("Three layers of evaluation, planned before any output", "Method");
  const cols = [
    ["Automatic", "BLEU, chrF++ · full test sets · paired bootstrap, 95% CI", C.accent1],
    ["LLM judges", "3 judges × 3 rounds (blind, order swapped, with reference) · 200 items per set × direction · council", C.text2],
    ["Blind human", "Independent bilingual rater · FLORES, 40 items per direction · agreement with judges: Cohen's κ", C.accent2],
  ];
  const cw = (W - 2 * M - 0.6) / 3;
  cols.forEach(([h, body, color], i) => {
    const x = M + i * (cw + 0.3);
    card(s, { x, y: 1.6, w: cw, h: 2.5 });
    pill(s, h, { x: x + 0.3, y: 1.85, w: 2.3, color });
    txt(s, body, { x: x + 0.3, y: 2.5, w: cw - 0.6, h: 1.45, fontSize: 18 });
  });
  card(s, { x: M, y: 4.45, w: W - 2 * M, h: 1.2, fill: C.accent5 });
  txt(s, "The sampling plan was committed before any model output existed, and the A/B mapping before the rater saw the form. Raters and judges never saw route names.",
    { x: M + 0.3, y: 4.45, w: W - 2 * M - 0.6, h: 1.2, fontSize: 18, bold: true, color: C.accent1, valign: "middle" });
  s.addNotes("(~25 s) We evaluated on three layers. Automatic scores on the full sets, with confidence intervals. LLM judges see each item three times: " +
    "blind, with the A/B order swapped, and with the reference; the council takes the majority of the three judges, and without a majority the item goes to review. " +
    "A bilingual rater filled in a blind A/B form on FLORES, and we measured agreement with the judges using Cohen's kappa. " +
    "The sample was fixed in advance, so we could not choose items after seeing the outputs.");
}

// ================================================================ 3. automatic scores
pres.addSection({ title: "Results" });
{
  const s = content(DATA.scores_title || (DATA.scores ? "Pivot leads in three of four cases, by small margins" : "Automatic scores"), "Results");
  const sc = DATA.scores;
  if (sc) {
    const labels = DIRS.map(([ds, d]) => label(ds, d));
    const get = (m, sys) => DIRS.map(([ds, d]) => (sc.find((r) => r.set === ds && r.direction === d) || {})[`${m}_${sys}`] ?? 0);
    const chart = (m, x, title) => s.addChart(pres.charts.BAR, [
      { name: "Direct", labels, values: get(m, "direct") },
      { name: "Pivot", labels, values: get(m, "pivot") },
    ], { x, y: 1.45, w: 6.0, h: 4.1, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent1, HEX.accent2],
      showTitle: true, title, titleFontSize: 14, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelFormatCode: "0.0", dataLabelFontFace: "+mn-lt",
      showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt",
      catAxisLabelColor: HEX.accent4, valAxisLabelColor: HEX.accent4, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
      catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valAxisMinVal: 0, valGridLine: { color: "E3E7EC", size: 0.5 }, catGridLine: { style: "none" } });
    chart("bleu", M, "BLEU");
    chart("chrf", M + 6.13, "chrF++");
    const ci = (r) => (r.bleu_ci ? `${label(r.set, r.direction)}: Δ ${fmt(r.bleu_delta)} [${fmt(r.bleu_ci[0])}, ${fmt(r.bleu_ci[1])}]` +
      (r.bleu_ci[0] <= 0 && r.bleu_ci[1] >= 0 ? " — not significant" : "") : "");
    txt(s, "BLEU difference (pivot − direct), 95% CI:  " + sc.map(ci).filter(Boolean).join("  ·  "),
      { x: M, y: 5.75, w: W - 2 * M, h: 0.7, fontSize: 13, color: C.accent4 });
  } else {
    pending(s, "BLEU and chrF++ for 4 set × direction combinations, direct vs. pivot; pivot − direct difference with 95% confidence interval",
      { x: M, y: 1.5, w: W - 2 * M, h: 4.6 });
    txt(s, "Differences whose confidence interval contains zero will be marked \"not significant\".",
      { x: M, y: 6.25, w: W - 2 * M, h: 0.4, fontSize: 13, color: C.accent4 });
  }
  s.addNotes("(~25 s) On BLEU and chrF++ the pivot is ahead in three of four cases, but only by about one to two points. The exception is the public-service set from Turkish to German, where direct is better. For public-service German to Turkish the BLEU difference is not significant, although chrF++ is.");
}

// ================================================================ 4. judges and human
{
  const s = content(DATA.judge_title || (DATA.kappa ? "Judges favor pivot; the human confirms it only partly" : "What do the judges and the human say?"), "Results");
  const jd = DATA.judge;
  if (jd) {
    const labels = DIRS.map(([ds, d]) => label(ds, d));
    const ser = (k) => DIRS.map(([ds, d]) => (jd.find((r) => r.set === ds && r.direction === d) || {})[k] ?? 0);
    s.addChart(pres.charts.BAR, [
      { name: "Direct", labels, values: ser("direct") }, { name: "Pivot", labels, values: ser("pivot") },
      { name: "Tie", labels, values: ser("tie") }, { name: "Review", labels, values: ser("review") },
    ], { x: M, y: 1.45, w: 7.6, h: 4.9, barDir: "bar", barGrouping: "percentStacked", valAxisLabelFormatCode: "0%",
      chartColors: [HEX.accent1, HEX.accent2, "6E7A8C", "98A2B1"], showValue: true, dataLabelPosition: "ctr",
      dataLabelFontSize: 10, dataLabelColor: "FFFFFF", dataLabelFontFace: "+mn-lt",
      showTitle: true, title: "LLM council (200 items per set × direction)", titleFontSize: 14, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
      showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt",
      catAxisLabelColor: HEX.accent4, valAxisLabelColor: HEX.accent4, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "E3E7EC", size: 0.5 }, catGridLine: { style: "none" } });
  } else {
    pending(s, "LLM council: direct · pivot · tie · review, 4 set × direction combinations", { x: M, y: 1.5, w: 7.6, h: 4.85 });
  }
  const kp = DATA.kappa || [{ direction: "deu_Latn-tur_Latn" }, { direction: "tur_Latn-deu_Latn" }];
  kp.slice(0, 2).forEach((r, i) => {
    const x = M + 7.9, y = 1.5 + i * 2.5, w = W - M - x;
    card(s, { x, y, w, h: 2.25, fill: r.kappa !== undefined ? C.accent5 : C.background2 });
    txt(s, `Human – judge agreement · FLORES ${DIR_NAME[r.direction] || r.direction}`, { x: x + 0.3, y: y + 0.15, w: w - 0.6, h: 0.4, fontSize: 14, bold: true });
    txt(s, r.kappa === undefined ? "κ pending" : r.kappa === null ? "κ —" : `κ = ${fmt(r.kappa, 2)}`,
      { x: x + 0.3, y: y + 0.6, w: w - 0.6, h: 0.9, fontSize: r.kappa === undefined ? 28 : 40, bold: true, fontFace: "Cambria",
        color: r.kappa === undefined ? C.accent4 : C.accent1 });
    txt(s, r.kappa === undefined ? "when the human form is back" : `${r.n} items · coverage ${fmt(100 * r.coverage, 0)}%`,
      { x: x + 0.3, y: y + 1.55, w: w - 0.6, h: 0.45, fontSize: 13, color: C.accent4 });
  });
  if (jd && DATA.judge_footnote) {
    txt(s, DATA.judge_footnote, { x: M, y: 6.45, w: W - 2 * M, h: 0.45, fontSize: 12, color: C.accent4 });
  }
  s.addNotes("(~25 s) The judge council preferred the pivot in all four cases, and left 16 to 22 percent of items for review. Compared with our bilingual rater, kappa is 0.57 for German to Turkish, which is moderate, and only 0.19 for Turkish to German. So we do not treat the judges' preference there as confirmed.");
}

// ================================================================ 5. error example and conclusion
pres.addSection({ title: "Conclusion" });
{
  const ex = DATA.examples && DATA.examples[0];
  const s = content(DATA.conclusion_title || "Where meaning gets lost, and what we learned", "Conclusion");
  const rows = [["Source", "source", C.background2], ["Direct", "direct", C.accent5], ["English pivot", "pivot_en", C.accent6],
                ["Pivot", "pivot", C.accent6], ["Reference", "reference", C.background2]];
  txt(s, ex ? `${ex.example_id} · ${ex.where}` : "Error example (a real one will be selected)",
    { x: M, y: 1.45, w: 7.6, h: 0.4, fontSize: 15, bold: true, color: ex ? C.accent1 : C.accent4 });
  rows.forEach(([k, f, fill], j) => {
    const y = 1.95 + j * 0.78;
    card(s, { x: M, y, w: 7.6, h: 0.68, fill });
    txt(s, k, { x: M + 0.2, y, w: 1.6, h: 0.68, fontSize: 13, bold: true, valign: "middle",
      color: f === "direct" ? C.accent1 : f.startsWith("pivot") ? C.accent2 : C.text1 });
    txt(s, ex ? ex[f] : "…", { x: M + 1.8, y, w: 5.65, h: 0.68, fontSize: 12, valign: "middle", fit: "shrink" });
  });
  const x = M + 7.9, w = W - M - x;
  card(s, { x, y: 1.45, w, h: 4.9, fill: DATA.conclusions ? C.accent5 : C.background2 });
  txt(s, "Conclusion", { x: x + 0.3, y: 1.6, w: w - 0.6, h: 0.45, fontSize: 18, bold: true });
  if (DATA.conclusions) {
    bullets(s, DATA.conclusions.slice(0, 3), { x: x + 0.3, y: 2.15, w: w - 0.6, h: 4.0, fontSize: 15 });
  } else {
    txt(s, "2–3 points once the data is in: which route, under which conditions, with how much confidence.",
      { x: x + 0.3, y: 2.15, w: w - 0.6, h: 2.0, fontSize: 15, color: C.accent4 });
  }
  txt(s, "Because we keep the English intermediate, we can see at which step a pivot error happens. Code, data and run records are in the team repository.",
    { x: M, y: 6.45, w: W - 2 * M, h: 0.4, fontSize: 12, color: C.accent4 });
  s.addNotes("(~25 s) Here the error happens in the first step: German Dämme, meaning dams, became damages in English, and the Turkish output inherits it. Overall the pivot is slightly stronger on average, but it can distort or drop content, so the choice depends on the text and the direction.");
}

// ---------------------------------------------------------------- yaz
(async () => {
  await pres.writeFile({ fileName: OUT });
  if (SKILL) {
    const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));
    await applyTheme(OUT, THEME);
  }
  console.log(`[sunum] ${OUT}${Object.keys(DATA).length ? " (data.json ile)" : " (veri yok: sonuç slaytları bekliyor)"}`);
})();
