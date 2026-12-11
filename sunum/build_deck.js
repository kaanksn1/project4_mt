// Proje 4 sunumu — Kişi 5. Veriler gelince aynı komut sonuç slaytlarını doldurur.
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
pres.title = "Proje 4 — Almanca ↔ Türkçe: doğrudan çeviri ve İngilizce pivot";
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
    { text: { text: "Proje 4 · Almanca ↔ Türkçe · direct ve İngilizce pivot", options: {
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
    { text: "Sonuç bekleniyor", options: { bold: true, fontSize: 18, color: C.accent4, breakLine: true } },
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
const SET_NAME = { flores: "FLORES", custom: "Kamu seti" };
const DIR_NAME = { "deu_Latn-tur_Latn": "DE→TR", "tur_Latn-deu_Latn": "TR→DE" };
const label = (ds, d) => `${SET_NAME[ds]} ${DIR_NAME[d]}`;
const fmt = (v, k = 1) => (v === null || v === undefined ? "—" : Number(v).toFixed(k));

// ================================================================ 1. kapak
pres.addSection({ title: "Giriş" });
{
  const s = pres.addSlide({ masterName: "KAPAK", sectionTitle: "Giriş" });
  s.addText("Doğrudan mı, İngilizce üzerinden mi?", { placeholder: "title" });
  s.addText("NLLB-200 ile Almanca ↔ Türkçe çeviride iki rotanın karşılaştırılması", { placeholder: "body" });
  txt(s, "Proje 4 · Doğal Dil İşleme · 14 Aralık 2026", { x: M, y: 6.1, w: 8, h: 0.35, fontSize: 14, color: C.background2 });
  txt(s, "Kaan · Samet · Kemal · Adnan · Serhan", { x: M, y: 6.5, w: 8, h: 0.35, fontSize: 14, color: C.background2 });
  // rota motifi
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
  s.addNotes("Tek bir çok dilli model, iki rota. Soru: Almanca ile Türkçe arasında çevirirken İngilizce köprü işe yarıyor mu?");
}

// ================================================================ 2. soru
{
  const s = content("Soru: İngilizce köprü kalite kazandırır mı?", "Giriş");
  txt(s, "Çok dilli modeller ağırlıklı olarak İngilizce eşleşmelerle eğitilir. İngilizce ara adım bu güçlü yolu kullanır, ama her çeviri adımı anlam kaybettirebilir.",
    { x: M, y: 1.5, w: 5.4, h: 1.6, fontSize: 18 });
  bullets(s, [
    "Aynı model, aynı ayarlar; değişen tek şey rota",
    "İki yön: Almanca → Türkçe (birincil) ve Türkçe → Almanca",
    "Üç ölçü: otomatik skor, LLM hakemi, kör insan değerlendirmesi",
  ], { x: M, y: 3.35, w: 5.4, h: 2.4 });
  // rota diyagramı
  const X0 = 7.0, Y0 = 1.7;
  card(s, { x: X0 - 0.2, y: Y0 - 0.2, w: 6.1, h: 4.9 });
  pill(s, "Direct", { x: X0, y: Y0, color: C.accent1 });
  box(s, "Almanca", { x: X0, y: Y0 + 0.65, w: 2.0, fill: C.text2 });
  box(s, "Türkçe", { x: X0 + 3.6, y: Y0 + 0.65, w: 2.0, fill: C.text2 });
  arrow(s, X0 + 2.05, Y0 + 1.1, X0 + 3.55, Y0 + 1.1, HEX.accent1);
  txt(s, "1 çağrı", { x: X0 + 2.05, y: Y0 + 0.62, w: 1.5, h: 0.4, fontSize: 13, color: C.accent1, align: "center", bold: true });
  pill(s, "Pivot", { x: X0, y: Y0 + 2.2, color: C.accent2 });
  box(s, "Almanca", { x: X0, y: Y0 + 2.85, w: 1.55, size: 17, fill: C.text2 });
  box(s, "İngilizce", { x: X0 + 2.02, y: Y0 + 2.85, w: 1.55, size: 17, fill: C.accent2 });
  box(s, "Türkçe", { x: X0 + 4.05, y: Y0 + 2.85, w: 1.55, size: 17, fill: C.text2 });
  arrow(s, X0 + 1.58, Y0 + 3.3, X0 + 1.98, Y0 + 3.3, HEX.accent2);
  arrow(s, X0 + 3.6, Y0 + 3.3, X0 + 4.0, Y0 + 3.3, HEX.accent2);
  txt(s, "2 çağrı · ara çeviri saklanır (pivot_en_text)", { x: X0, y: Y0 + 3.9, w: 5.6, h: 0.4, fontSize: 13, color: C.accent2, bold: true });
  s.addNotes("Direct tek çağrıda hedefe gider. Pivot önce İngilizceye, sonra hedefe çevirir; İngilizce ara çeviriyi saklıyoruz ki hatanın hangi adımda oluştuğunu görelim.");
}

// ================================================================ 3. kurulum
pres.addSection({ title: "Yöntem" });
{
  const s = content("Kurulum: iki rota, tek ayar dosyası", "Yöntem");
  const rows = [
    ["Model", "facebook/nllb-200-distilled-600M (revision f8d333a0, ağırlık sha256 doğrulandı)"],
    ["Çözümleme", "beam = 4, örnekleme yok (belirlenimci) — hocanın varsayılanı"],
    ["Üst sınır", "max_new_tokens = 256: en uzun kaynaklar 103–111 token; 96 bunları keserdi"],
    ["Ortak kod", "mt/nllb.py + configs/nllb.yaml; direct ve pivot aynı çağrıyı kullanır"],
    ["Koşu kaydı", "her çıktının yanında .run.json: girdi/çıktı SHA-256, commit, ayarlar, donanım"],
    ["Sonuç türü", "pretrained_inference (ince ayar yok)"],
  ];
  s.addTable(rows.map(([k, v]) => [
    { text: k, options: { bold: true, color: C.text1, fill: { color: HEX.lt2 } } },
    { text: v, options: { color: C.text1 } },
  ]), { x: M, y: 1.55, w: W - 2 * M, colW: [2.2, W - 2 * M - 2.2], fontSize: 16, rowH: 0.62,
    border: { type: "solid", pt: 0.75, color: "D5DAE1" }, valign: "middle", margin: [0, 0.15, 0, 0.15] });
  card(s, { x: M, y: 5.6, w: W - 2 * M, h: 0.95, fill: C.accent5 });
  txt(s, "Adil karşılaştırma: iki rota arasında değişen tek şey rota. Ayarlar tek dosyada, her koşu kendi kaydını taşıyor.",
    { x: M + 0.3, y: 5.6, w: W - 2 * M - 0.6, h: 0.95, fontSize: 17, bold: true, color: C.accent1, valign: "middle" });
  s.addNotes("max_new_tokens için hocanın örneği 96 idi; dondurulmuş girdilerin yalnızca kaynak tarafını ölçtük, en uzun cümleler 103–111 token. Sınıra takılanlar koşu kaydında listeleniyor.");
}

// ================================================================ 4. veri
{
  const s = content("Veri: genel alan ve gerçek kamu metinleri", "Yöntem");
  const col = (x, num, head, lines, fill) => {
    card(s, { x, y: 1.5, w: 5.8, h: 2.05, fill });
    txt(s, num, { x: x + 0.35, y: 1.65, w: 2.6, h: 1.1, fontSize: 60, bold: true, fontFace: "Cambria", color: C.text1 });
    txt(s, "cümle / yön", { x: x + 0.35, y: 2.75, w: 2.6, h: 0.35, fontSize: 13, color: C.accent4 });
    txt(s, head, { x: x + 3.0, y: 1.75, w: 2.6, h: 0.45, fontSize: 18, bold: true });
    txt(s, lines, { x: x + 3.0, y: 2.25, w: 2.65, h: 1.2, fontSize: 14, color: C.text2 });
  };
  col(M, "1.012", "FLORES+ devtest", "Genel alan, profesyonel çeviri. Cümleler özgün olarak İngilizce.", C.background2);
  col(M + 6.13, "264", "Kamu bilgilendirme seti", "DRK \"Fair für alle\" 1–2, Münster sağlık rehberi. Almanca özgün, resmî Türkçe.", C.background2);
  txt(s, "Kamu setini nasıl kurduk", { x: M, y: 4.0, w: 6, h: 0.4, fontSize: 18, bold: true });
  const steps = ["İki dilli PDF", "DE/TR bölme", "LaBSE 1-1 hizalama", "Temizlik 267→264", "Dondurma + hash"];
  const sw = 2.2, gap = (W - 2 * M - steps.length * sw) / (steps.length - 1);
  steps.forEach((t, i) => {
    const x = M + i * (sw + gap);
    box(s, t, { x, y: 4.6, w: sw, h: 0.8, fill: i === 3 ? C.accent1 : C.text2, size: 14 });
    if (i < steps.length - 1) arrow(s, x + sw + 0.03, 5.0, x + sw + gap - 0.03, 5.0, HEX.accent4);
  });
  txt(s, "Temizlik model çıktısı görülmeden: tireli satır sonları, URL artıkları, cümle ortasından kopuk 3 çift. Familienkasse broşürleri çıkarıldı (aynı baskı doğrulanamadı).",
    { x: M, y: 5.65, w: W - 2 * M, h: 0.7, fontSize: 14, color: C.accent4 });
  s.addNotes("FLORES'in kaynağı İngilizce; bu, pivotu kayırabilir. O yüzden Almanca özgün bir kamu metni seti de kurduk.");
}

// ================================================================ 5. değerlendirme tasarımı
pres.addSection({ title: "Değerlendirme" });
{
  const s = content("Değerlendirme: üç katman, plan çıktılardan önce", "Değerlendirme");
  const cols = [
    ["Otomatik skor", "Tam setler", ["BLEU ve chrF++ (sacreBLEU)", "Eşli bootstrap, 1.000 örnek", "Fark için %95 güven aralığı"], C.accent1],
    ["LLM hakemi", "200 madde / set × yön", ["3 hakem × 3 tur", "Kör A/B, sıra ters, referanslı", "Konsey: oy birliği"], C.text2],
    ["İnsan", "FLORES, 40 madde / yön", ["Bağımsız iki dilli değerlendirici", "Kör A/B, yalnızca sözlük", "Hakemle uyum: Cohen κ"], C.accent2],
  ];
  const cw = (W - 2 * M - 0.6) / 3;
  cols.forEach(([h, sub, items, color], i) => {
    const x = M + i * (cw + 0.3);
    card(s, { x, y: 1.5, w: cw, h: 3.2 });
    pill(s, h, { x: x + 0.3, y: 1.75, w: 2.3, color });
    txt(s, sub, { x: x + 0.3, y: 2.35, w: cw - 0.6, h: 0.45, fontSize: 16, bold: true });
    bullets(s, items, { x: x + 0.3, y: 2.95, w: cw - 0.6, h: 1.6, fontSize: 17 });
  });
  card(s, { x: M, y: 5.0, w: W - 2 * M, h: 1.0, fill: C.accent5 });
  txt(s, "Önceden kayıt: örnekleme planı model çıktısı yokken üretilip commit edildi (seed 20261211). Plan commit'i çıktı commit'inden önce — git geçmişinden doğrulanabilir.",
    { x: M + 0.3, y: 5.0, w: W - 2 * M - 0.6, h: 1.0, fontSize: 15, bold: true, color: C.accent1, valign: "middle" });
}

// ================================================================ 6. hakem protokolü
{
  const s = content("LLM hakemi: üç tur, üç hakem, konsey", "Değerlendirme");
  const rounds = [
    ["R1", "Kör A/B", "rastgele sıra"],
    ["R2", "Kör B/A", "sıra ters, yeni süreç"],
    ["R3", "Referanslı", "referans çeviri görünür"],
    ["Konsey", "Oy birliği", "biri farklıysa review"],
  ];
  const bw = 2.55, gap = (W - 2 * M - 4 * bw) / 3;
  rounds.forEach(([k, h, sub], i) => {
    const x = M + i * (bw + gap);
    card(s, { x, y: 1.55, w: bw, h: 1.75, fill: i === 3 ? C.accent5 : C.background2 });
    txt(s, k, { x: x + 0.25, y: 1.7, w: bw - 0.5, h: 0.5, fontSize: 22, bold: true, fontFace: "Cambria", color: i === 3 ? C.accent1 : C.text1 });
    txt(s, h, { x: x + 0.25, y: 2.25, w: bw - 0.5, h: 0.4, fontSize: 16, bold: true });
    txt(s, sub, { x: x + 0.25, y: 2.7, w: bw - 0.5, h: 0.4, fontSize: 13, color: C.accent4 });
    if (i < 3) arrow(s, x + bw + 0.05, 2.42, x + bw + gap - 0.05, 2.42, HEX.accent4);
  });
  const rules = [
    ["R1 ≠ R2", "→ review: karar A/B sırasına bağlı (konum yanlılığı)"],
    ["R3 kör kararla çelişirse", "→ review ve iki dilli inceleme listesine"],
    ["İki çeviri birebir aynı", "→ otomatik tie, hakeme sorulmaz"],
    ["Okunamayan / koşulmamış tur", "→ ayrı nedenle raporlanır, sessizce düşmez"],
  ];
  rules.forEach(([a, b], i) => {
    txt(s, [{ text: a + "  ", options: { bold: true } }, { text: b, options: { color: C.text2 } }],
      { x: M, y: 3.65 + i * 0.5, w: 8.2, h: 0.45, fontSize: 15 });
  });
  card(s, { x: 9.15, y: 3.6, w: W - M - 9.15, h: 1.75 });
  txt(s, [
    { text: "Hakemler", options: { bold: true, fontSize: 16, breakLine: true } },
    { text: "Claude Sonnet 5.5", options: { breakLine: true } },
    { text: "Gemini 4 Hydrogen", options: { breakLine: true } },
    { text: DATA.codex_model ? `Codex (${DATA.codex_model})` : "Codex" },
  ], { x: 9.4, y: 3.8, w: W - M - 9.65, h: 1.45, fontSize: 15, color: C.text1 });
  txt(s, "Hakeme yalnızca kaynak ve iki aday gider; rota adı hiçbir turda gösterilmez.",
    { x: M, y: 6.05, w: W - 2 * M, h: 0.5, fontSize: 14, color: C.accent4 });
}

// ================================================================ 7. insan değerlendirmesi
{
  const s = content("Kör insan değerlendirmesi ve uyum", "Değerlendirme");
  // form maketi
  card(s, { x: M, y: 1.5, w: 6.3, h: 4.6 });
  txt(s, "Değerlendiricinin gördüğü", { x: M + 0.3, y: 1.65, w: 5.7, h: 0.4, fontSize: 16, bold: true });
  const row = (y, k, v, fill) => {
    s.addShape(pres.shapes.RECTANGLE, { x: M + 0.3, y, w: 5.7, h: 0.75, fill: { color: fill }, line: { color: "D5DAE1", width: 0.75 }, objectName: nm("form") });
    txt(s, [{ text: k + "  ", options: { bold: true } }, { text: v, options: { color: C.text2 } }],
      { x: M + 0.45, y, w: 5.4, h: 0.75, fontSize: 14, valign: "middle" });
  };
  row(2.15, "Kaynak", "Almanca ya da Türkçe cümle", HEX.lt1);
  row(2.95, "A", "aday çeviri", HEX.lt1);
  row(3.75, "B", "aday çeviri", HEX.lt1);
  row(4.55, "Karar", "A · B · Berabere · Emin değilim", HEX.accent5);
  txt(s, "Gizli: rota adı, referans, İngilizce ara çeviri, hakem kararları", { x: M + 0.3, y: 5.45, w: 5.7, h: 0.45, fontSize: 13, color: C.accent3, bold: true });
  bullets(s, [
    "Yön başına 40 madde (ilk 30 zorunlu), hakem alt kümesinin içinden; iki yön örtüşmez",
    "A/B dengeli ve seed'li; birebir aynı adaylar formdan atlanır",
    "A/B eşlemesi form gönderilmeden commit edildi",
    "Kararlar rota etiketine çevrilir: direct · pivot · tie · review",
    "Cohen κ her yön için, insan ile konsey arasında; \"emin değilim\" çekimser sayılır",
  ], { x: 7.3, y: 1.6, w: W - M - 7.3, h: 3.6, fontSize: 15 });
  const al = DATA.alignment;
  card(s, { x: 7.3, y: 5.2, w: W - M - 7.3, h: 0.9, fill: al ? C.accent5 : C.background2 });
  txt(s, al ? `Kamu seti hizalama kontrolü (20 çift): ${al.Evet} Evet · ${al["Kısmen"]} Kısmen · ${al["Hayır"]} Hayır`
            : "Kamu seti hizalama kontrolü: 20 çift aynı formda ayrı sayfa — sonuç bekleniyor",
    { x: 7.5, y: 5.2, w: W - M - 7.7, h: 0.9, fontSize: 14, bold: true, color: al ? C.accent1 : C.accent4, valign: "middle" });
}

// ================================================================ 8. otomatik skorlar
pres.addSection({ title: "Sonuçlar" });
{
  const s = content("Otomatik skorlar", "Sonuçlar");
  const sc = DATA.scores;
  if (sc) {
    const labels = DIRS.map(([ds, d]) => label(ds, d));
    const get = (m, sys) => DIRS.map(([ds, d]) => (sc.find((r) => r.set === ds && r.direction === d) || {})[`${m}_${sys}`] ?? 0);
    const chart = (m, x, title) => s.addChart(pres.charts.BAR, [
      { name: "Direct", labels, values: get(m, "direct") },
      { name: "Pivot", labels, values: get(m, "pivot") },
    ], { x, y: 1.45, w: 6.0, h: 3.6, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent1, HEX.accent2],
      showTitle: true, title, titleFontSize: 14, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelFormatCode: "0.0", dataLabelFontFace: "+mn-lt",
      showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt",
      catAxisLabelColor: HEX.accent4, valAxisLabelColor: HEX.accent4, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
      catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "E3E7EC", size: 0.5 }, catGridLine: { style: "none" } });
    chart("bleu", M, "BLEU");
    chart("chrf", M + 6.13, "chrF++");
    const rows = [["", "Δ BLEU (pivot − direct)", "%95 GA", "Δ chrF++", "%95 GA"]].concat(DIRS.map(([ds, d]) => {
      const r = sc.find((q) => q.set === ds && q.direction === d) || {};
      const ci = (a) => (a ? `[${fmt(a[0])}, ${fmt(a[1])}]` + (a[0] <= 0 && a[1] >= 0 ? " ∋ 0" : "") : "—");
      return [label(ds, d), fmt(r.bleu_delta), ci(r.bleu_ci), fmt(r.chrf_delta), ci(r.chrf_ci)];
    }));
    s.addTable(rows.map((r, i) => r.map((v) => ({ text: String(v), options: { bold: i === 0, fill: { color: i === 0 ? HEX.lt2 : HEX.lt1 } } }))),
      { x: M, y: 5.2, w: W - 2 * M, fontSize: 12, rowH: 0.3, color: C.text1, border: { type: "solid", pt: 0.5, color: "D5DAE1" }, margin: [0, 0.1, 0, 0.1] });
  } else {
    pending(s, "BLEU ve chrF++, 4 set × yön, direct ve pivot yan yana; pivot − direct farkı ve %95 güven aralığı (runs/eval/all/scores.md)",
      { x: M, y: 1.5, w: W - 2 * M, h: 4.4 });
    txt(s, "Not: kamu seti DE→TR'de BLEU farkının güven aralığı sıfırı içeriyorsa fark anlamlı değildir. Üretim sınırına takılan çıktılar ayrıca belirtilir.",
      { x: M, y: 6.1, w: W - 2 * M, h: 0.6, fontSize: 13, color: C.accent4 });
  }
  s.addNotes("Güven aralığı sıfırı içeriyorsa farkı 'anlamlı değil' diye söyle. Üretim sınırına takılan kimlikleri (ör. flores-devtest-0469, custom-0224) an.");
}

// ================================================================ 9. hakem tercihleri
{
  const s = content("LLM hakemi: hangi rotayı seçti?", "Sonuçlar");
  const jd = DATA.judge;
  if (jd) {
    const labels = DIRS.map(([ds, d]) => label(ds, d));
    const ser = (k) => DIRS.map(([ds, d]) => (jd.find((r) => r.set === ds && r.direction === d) || {})[k] ?? 0);
    s.addChart(pres.charts.BAR, [
      { name: "Direct", labels, values: ser("direct") }, { name: "Pivot", labels, values: ser("pivot") },
      { name: "Berabere", labels, values: ser("tie") }, { name: "Review", labels, values: ser("review") },
    ], { x: M, y: 1.45, w: 8.0, h: 5.1, barDir: "bar", barGrouping: "percentStacked",
      chartColors: [HEX.accent1, HEX.accent2, "9AA5B4", "D5DAE1"], showValue: true, dataLabelPosition: "ctr",
      dataLabelFontSize: 10, dataLabelColor: "FFFFFF", dataLabelFontFace: "+mn-lt",
      showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt",
      catAxisLabelColor: HEX.accent4, valAxisLabelColor: HEX.accent4, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "E3E7EC", size: 0.5 }, catGridLine: { style: "none" } });
    const notes = (DATA.judge_notes || []).slice(0, 4);
    bullets(s, notes.length ? notes : ["Konsey kararları, 200 madde / set × yön"], { x: 8.9, y: 1.6, w: W - M - 8.9, h: 4.8, fontSize: 15 });
  } else {
    pending(s, "Konsey kararları (direct · pivot · berabere · review), 4 set × yön; hakem başına kapsama, R1–R2 tutarlılığı, geçerli karar sayısı",
      { x: M, y: 1.5, w: W - 2 * M, h: 5.0 });
  }
}

// ================================================================ 10. uyum
{
  const s = content("İnsan ve hakem ne kadar uyuşuyor?", "Sonuçlar");
  const kp = DATA.kappa;
  if (kp) {
    kp.forEach((r, i) => {
      const x = M + i * 6.13;
      card(s, { x, y: 1.55, w: 5.8, h: 3.2 });
      txt(s, DIR_NAME[r.direction] || r.direction, { x: x + 0.35, y: 1.75, w: 5, h: 0.45, fontSize: 18, bold: true });
      txt(s, r.kappa === null ? "—" : fmt(r.kappa, 2), { x: x + 0.35, y: 2.25, w: 3, h: 1.3, fontSize: 66, bold: true, fontFace: "Cambria", color: C.accent1 });
      txt(s, "Cohen κ (insan – konsey)", { x: x + 0.35, y: 3.55, w: 5, h: 0.35, fontSize: 13, color: C.accent4 });
      txt(s, `karşılaştırılan ${r.n} · kapsama ${fmt(100 * r.coverage, 0)}% · doğruluk ${fmt(100 * r.accuracy, 0)}%`,
        { x: x + 0.35, y: 3.95, w: 5.2, h: 0.5, fontSize: 14 });
    });
  } else {
    pending(s, "Her yön için Cohen κ, karşılaştırılan madde sayısı, hakem kapsaması ve karar verilenlerde doğruluk. İnsan formu dönmediyse: κ bekliyor.",
      { x: M, y: 1.5, w: W - 2 * M, h: 3.4 });
  }
  txt(s, "κ yorumu (Landis–Koch): 0,21–0,40 zayıf · 0,41–0,60 orta · 0,61–0,80 iyi · 0,81+ çok iyi. Tek değerlendirici ve yön başına 40 madde: aralık geniş.",
    { x: M, y: 5.3, w: W - 2 * M, h: 0.8, fontSize: 14, color: C.accent4 });
}

// ================================================================ 11–13. hata örnekleri
const examples = DATA.examples && DATA.examples.length ? DATA.examples : [null];
examples.forEach((ex, i) => {
  const s = content(ex ? `Hata örneği ${i + 1}: ${ex.title}` : "Hata örnekleri: anlam hangi adımda değişti?", "Sonuçlar");
  const rows = [["Kaynak", "source", C.background2], ["Direct", "direct", C.accent5], ["İngilizce ara", "pivot_en", C.accent6],
                ["Pivot", "pivot", C.accent6], ["Referans", "reference", C.background2]];
  rows.forEach(([k, f, fill], j) => {
    const y = 1.5 + j * 0.82;
    card(s, { x: M, y, w: 8.6, h: 0.72, fill });
    txt(s, k, { x: M + 0.2, y, w: 1.7, h: 0.72, fontSize: 14, bold: true, valign: "middle",
      color: f === "direct" ? C.accent1 : f.startsWith("pivot") ? C.accent2 : C.text1 });
    txt(s, ex ? ex[f] : "…", { x: M + 1.95, y, w: 6.5, h: 0.72, fontSize: 13, valign: "middle", fit: "shrink" });
  });
  card(s, { x: 9.5, y: 1.5, w: W - M - 9.5, h: 4.0, fill: ex ? C.accent5 : C.background2 });
  txt(s, ex ? [{ text: ex.example_id + " · " + ex.where, options: { bold: true, breakLine: true, color: C.accent1 } },
              { text: ex.explanation }]
            : [{ text: "Sonuç bekleniyor", options: { bold: true, breakLine: true, color: C.accent4 } },
               { text: "Gerçek örnekler, otomatik adaylar içinden elle seçilecek: sayı/tarih kaybı, hitap (Sie ↔ siz/sen), cinsiyet (Ärztin), kurum adları, üretim sınırı.", options: { color: C.accent4 } }],
    { x: 9.75, y: 1.7, w: W - M - 10.0, h: 3.6, fontSize: 14 });
  txt(s, "İngilizce ara çeviriyi sakladığımız için pivot hatasının hangi adımda (DE→EN mi, EN→TR mi) oluştuğunu görebiliyoruz.",
    { x: M, y: 5.75, w: W - 2 * M, h: 0.6, fontSize: 14, color: C.accent4 });
});

// ================================================================ sınırlar
pres.addSection({ title: "Kapanış" });
{
  const s = content("Sınırlar", "Kapanış");
  const items = [
    ["FLORES İngilizce kaynaklı", "Almanca ve Türkçe sürümler İngilizceden çevrildi; bu pivotu kayırabilir. Almanca özgün kamu seti bu yüzden ayrı raporlanıyor."],
    ["Tek model", "600M distilled NLLB; daha büyük bir model farklı sonuç verebilir."],
    ["Küçük ve dar kamu seti", "264 çift, üç belge; güven aralıkları geniş."],
    ["Tek insan değerlendirici", "Yalnızca FLORES'te, yön başına 40 madde."],
    ["LLM hakemleri yanılabilir", "κ ve iki dilli inceleme listesi bunu ölçmek ve görünür kılmak için var."],
  ];
  items.forEach(([h, b], i) => {
    const y = 1.5 + i * 1.0;
    s.addShape(pres.shapes.OVAL, { x: M, y: y + 0.12, w: 0.5, h: 0.5, fill: { color: HEX.accent4 }, line: { color: HEX.accent4, width: 0 }, objectName: nm("no") });
    txt(s, String(i + 1), { x: M, y: y + 0.12, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle" });
    txt(s, h, { x: M + 0.8, y, w: 3.6, h: 0.75, fontSize: 17, bold: true, valign: "middle" });
    txt(s, b, { x: M + 4.5, y, w: W - 2 * M - 4.5, h: 0.75, fontSize: 15, color: C.text2, valign: "middle" });
  });
}

// ================================================================ sonuç
{
  const s = pres.addSlide({ masterName: "KAPAK", sectionTitle: "Kapanış" });
  s.addText(DATA.conclusion_title || "Sonuç", { placeholder: "title" });
  if (DATA.conclusions) {
    bullets(s, DATA.conclusions, { x: M, y: 4.3, w: 11.5, h: 2.2, fontSize: 18, color: C.background1 });
  } else {
    s.addText("Bulgular veriler gelince yazılacak · her sayı depodaki bir dosyadan", { placeholder: "body" });
  }
  txt(s, "Kod, veri, planlar ve koşu kayıtları: github.com/kaanksn1/project4_mt", { x: M, y: 6.6, w: 10, h: 0.35, fontSize: 13, color: C.background2 });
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
