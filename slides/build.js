const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.3 x 7.5
pres.author = "Aumkar Wagle";
pres.title = "Last.fm Music Recommender";

// ---- palette ----
const DARK = "171340";   // deep indigo (title/section/conclusion)
const INK = "1E1B3A";    // body text on light
const MUTE = "6E6B86";   // muted
const ACCENT = "FF4E8B"; // vibrant pink
const TEAL = "00B8A9";   // teal secondary
const TINT = "F4F2FB";   // light lavender card
const WHITE = "FFFFFF";
const LINE = "E4E0F2";

// method identity colors + icons (consistent across deck)
const M = {
  most_popular: { c: "FF8A3D", i: "🔥", n: "Most Popular" },
  random:       { c: "9AA0B5", i: "🎲", n: "Random" },
  user_cf:      { c: "4F63FF", i: "👥", n: "User-User CF" },
  item_cf:      { c: "00A8E8", i: "🎯", n: "Item-Item CF" },
  matrix_fact:  { c: "8E5BFF", i: "🧬", n: "Matrix Factorisation" },
  content_based:{ c: "FF4E8B", i: "🏷️", n: "Content-Based" },
};
const F = "Calibri";
const FH = "Calibri";

const shadow = () => ({ type: "outer", color: "000000", blur: 9, offset: 3, angle: 90, opacity: 0.12 });

let pageNo = 0;
function foot(slide, dark) {
  pageNo++;
  slide.addText("Last.fm Music Recommender · ESADE Recommender Systems", {
    x: 0.6, y: 7.04, w: 9, h: 0.3, fontFace: F, fontSize: 9,
    color: dark ? "8E8AB8" : MUTE, align: "left",
  });
  slide.addText(String(pageNo), {
    x: 12.3, y: 7.04, w: 0.5, h: 0.3, fontFace: F, fontSize: 9,
    color: dark ? "8E8AB8" : MUTE, align: "right",
  });
}
function title(slide, kicker, ttl) {
  slide.addText(kicker.toUpperCase(), { x: 0.6, y: 0.42, w: 12, h: 0.3, fontFace: FH, fontSize: 12, bold: true, color: ACCENT, charSpacing: 2, margin: 0 });
  slide.addText(ttl, { x: 0.6, y: 0.72, w: 12.1, h: 0.7, fontFace: FH, fontSize: 30, bold: true, color: INK, margin: 0 });
}

// =====================================================================
// 1. TITLE
// =====================================================================
let s = pres.addSlide();
s.background = { color: DARK };
// faint equaliser motif (bars) bottom-right
const barsH = [1.1, 1.8, 0.8, 2.3, 1.4, 2.0, 0.9, 1.6, 2.5, 1.2, 1.9, 0.7];
barsH.forEach((h, i) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 8.7 + i * 0.4, y: 6.9 - h, w: 0.24, h: h,
    fill: { color: i % 3 === 0 ? ACCENT : (i % 3 === 1 ? TEAL : "3A327A") }, rectRadius: 0.08, line: { type: "none" },
  });
});
s.addText("ESADE  ·  RECOMMENDER SYSTEMS  ·  INDIVIDUAL PROJECT", { x: 0.7, y: 1.5, w: 11, h: 0.4, fontFace: FH, fontSize: 13, bold: true, color: ACCENT, charSpacing: 2 });
s.addText("Last.fm Music Recommender", { x: 0.7, y: 2.0, w: 12, h: 1.1, fontFace: FH, fontSize: 50, bold: true, color: WHITE, margin: 0 });
s.addText("Comparing five recommendation algorithms for music discovery across a 17,000-artist long tail.", { x: 0.7, y: 3.15, w: 9.5, h: 0.7, fontFace: F, fontSize: 18, color: "CFCBEC" });
s.addText([
  { text: "Aumkar Wagle", options: { bold: true, color: WHITE } },
  { text: "    MSc Business Analytics", options: { color: "9A95C8" } },
], { x: 0.7, y: 5.7, w: 8, h: 0.4, fontFace: F, fontSize: 15 });
s.addText("Prototype: Python · scikit-surprise · Streamlit   |   Data: Last.fm HetRec 2011", { x: 0.7, y: 6.15, w: 9, h: 0.4, fontFace: F, fontSize: 12, color: "8E8AB8" });

// =====================================================================
// 2. THE PROBLEM
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "The problem", "Discovery in the long tail");
s.addText([
  { text: "A listener has played a handful of artists. The catalogue holds ", options: {} },
  { text: "17,632", options: { bold: true, color: ACCENT } },
  { text: " of them — far too many to browse.", options: {} },
], { x: 0.6, y: 1.7, w: 6.4, h: 0.9, fontFace: F, fontSize: 17, color: INK, lineSpacingMultiple: 1.15 });
s.addText([
  { text: "The job is ", options: {} },
  { text: "discovery, not search", options: { bold: true, color: INK } },
  { text: ": surface new artists the listener will love but hasn't found yet.", options: {} },
], { x: 0.6, y: 2.75, w: 6.4, h: 0.75, fontFace: F, fontSize: 15, color: MUTE, lineSpacingMultiple: 1.15 });
s.addText("Each algorithm is just a different way to estimate the same utility function:", { x: 0.6, y: 3.62, w: 6.4, h: 0.5, fontFace: F, fontSize: 15, color: MUTE, margin: 0 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.2, w: 6.0, h: 0.9, fill: { color: TINT }, rectRadius: 0.08, line: { type: "none" } });
s.addText([
  { text: "S(user, artist)", options: { bold: true, italic: true, color: ACCENT } },
  { text: "  →  predicted affinity, scored for every unseen artist", options: { color: INK } },
], { x: 0.85, y: 4.2, w: 5.6, h: 0.9, fontFace: F, fontSize: 16, valign: "middle" });

// stat callouts (right column)
const stats = [
  ["1,892", "listeners", ACCENT],
  ["17,632", "artists (the long tail)", TEAL],
  ["99.7%", "matrix sparsity", "8E5BFF"],
];
stats.forEach((st, i) => {
  const yy = 1.65 + i * 1.72;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.6, y: yy, w: 5.1, h: 1.5, fill: { color: WHITE }, rectRadius: 0.1, line: { color: LINE, width: 1 }, shadow: shadow() });
  s.addText(st[0], { x: 7.85, y: yy + 0.12, w: 4.7, h: 0.85, fontFace: FH, fontSize: 40, bold: true, color: st[2], margin: 0, valign: "middle" });
  s.addText(st[1], { x: 7.87, y: yy + 0.95, w: 4.7, h: 0.4, fontFace: F, fontSize: 14, color: MUTE, margin: 0 });
});
foot(s);

// =====================================================================
// 3. DATA + PSEUDO-RATINGS
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "Data & modelling", "From play counts to pseudo-ratings");
s.addText("Last.fm HetRec 2011 gives implicit feedback — how many times each user played each artist — plus social tags. There are no 1–5 star ratings.", { x: 0.6, y: 1.65, w: 12, h: 0.7, fontFace: F, fontSize: 15, color: MUTE, lineSpacingMultiple: 1.1 });
// transform pipeline (3 steps)
const steps = [
  ["Play counts", "heavily skewed:\na few artists played\nthousands of times", "9AA0B5"],
  ["log(1 + plays)", "compress the\nlong-tail skew", TEAL],
  ["Per-user scale → 1–5", "each user's least-played\nartist ≈ 1, most ≈ 5\n(a pseudo-rating)", ACCENT],
];
steps.forEach((st, i) => {
  const xx = 0.6 + i * 4.25;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: xx, y: 2.6, w: 3.7, h: 1.85, fill: { color: i === 2 ? TINT : WHITE }, rectRadius: 0.1, line: { color: LINE, width: 1 }, shadow: shadow() });
  s.addText(`${i + 1}`, { x: xx + 0.25, y: 2.8, w: 0.6, h: 0.6, fontFace: FH, fontSize: 26, bold: true, color: st[2], margin: 0 });
  s.addText(st[0], { x: xx + 0.9, y: 2.82, w: 2.6, h: 0.6, fontFace: FH, fontSize: 16, bold: true, color: INK, margin: 0, valign: "middle" });
  s.addText(st[1], { x: xx + 0.27, y: 3.5, w: 3.2, h: 0.85, fontFace: F, fontSize: 12.5, color: MUTE, margin: 0, lineSpacingMultiple: 1.05 });
  if (i < 2) s.addText("→", { x: xx + 3.78, y: 2.6, w: 0.45, h: 1.85, fontFace: FH, fontSize: 26, bold: true, color: ACCENT, align: "center", valign: "middle" });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.75, w: 12.1, h: 1.5, fill: { color: DARK }, rectRadius: 0.1, line: { type: "none" } });
s.addText("Why this matters", { x: 0.95, y: 4.95, w: 11, h: 0.4, fontFace: FH, fontSize: 14, bold: true, color: ACCENT, margin: 0 });
s.addText("Pseudo-ratings let the rating-prediction methods taught in class — Pearson CF, SVD — and the MAE/RMSE metrics apply directly to implicit music data. Per-user scaling captures relative preference, exactly what mean-centred collaborative filtering exploits.", { x: 0.95, y: 5.35, w: 11.5, h: 0.85, fontFace: F, fontSize: 14, color: "DCD9F0", lineSpacingMultiple: 1.1, margin: 0 });
foot(s);

// =====================================================================
// 4. METHODS
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "Methods implemented", "Five algorithms behind one interface");
s.addText("Every recommender exposes the same .fit() / .predict() / .recommend() API, so the evaluator and the app treat them interchangeably. Each maps to a course topic.", { x: 0.6, y: 1.62, w: 12.1, h: 0.6, fontFace: F, fontSize: 14, color: MUTE });
const methodRows = [
  ["most_popular", "Rank artists by how many users played them", "Topic 1 · Non-personalised"],
  ["user_cf", "Pearson similarity over users, mean-centred", "Topic 2a · Collaborative"],
  ["item_cf", "Adjusted-cosine similarity over artists", "Topic 2b · Collaborative"],
  ["matrix_fact", "SVD latent factors (users × artists)", "Topic 2c · Collaborative"],
  ["content_based", "TF-IDF over tags + cosine to a user profile", "Topic 3 · Content-based"],
];
methodRows.forEach((r, i) => {
  const yy = 2.35 + i * 0.88;
  const m = M[r[0]];
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: yy, w: 12.1, h: 0.76, fill: { color: TINT }, rectRadius: 0.08, line: { type: "none" } });
  s.addShape(pres.shapes.OVAL, { x: 0.82, y: yy + 0.16, w: 0.44, h: 0.44, fill: { color: m.c } });
  s.addText(m.i, { x: 0.82, y: yy + 0.13, w: 0.44, h: 0.44, fontSize: 16, align: "center", valign: "middle", margin: 0 });
  s.addText(m.n, { x: 1.45, y: yy, w: 3.3, h: 0.76, fontFace: FH, fontSize: 16, bold: true, color: INK, valign: "middle", margin: 0 });
  s.addText(r[1], { x: 4.8, y: yy, w: 5.2, h: 0.76, fontFace: F, fontSize: 13.5, color: "4A4763", valign: "middle", margin: 0 });
  s.addText(r[2], { x: 10.1, y: yy, w: 2.5, h: 0.76, fontFace: F, fontSize: 12, bold: true, color: m.c, valign: "middle", align: "right", margin: 0 });
});
foot(s);

// =====================================================================
// 5. EVALUATION METHODOLOGY — TEMPORAL SPLIT
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "Evaluation methodology", "A temporal split — train on the past");
s.addText([
  { text: "The Evaluation deck is explicit (Pitfall #2): ", options: { color: MUTE } },
  { text: "“A random split may use future behaviour to predict past behaviour. For realistic evaluation, use a temporal split.”", options: { italic: true, color: INK } },
], { x: 0.6, y: 1.62, w: 12.1, h: 0.7, fontFace: F, fontSize: 14.5, lineSpacingMultiple: 1.1 });
// timeline diagram
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 2.55, w: 8.0, h: 1.25, fill: { color: "EAF6F4" }, rectRadius: 0.08, line: { type: "none" } });
s.addText([{ text: "TRAIN", options: { bold: true } }, { text: "   ~80% of each user's datable history", options: { bold: false, color: "3A5A55" } }], { x: 0.85, y: 2.7, w: 7.5, h: 0.4, fontFace: FH, fontSize: 14, color: TEAL, margin: 0 });
s.addText("each user's earlier interactions  +  all undated plays (known background)", { x: 0.85, y: 3.12, w: 7.6, h: 0.5, fontFace: F, fontSize: 12.5, color: "3A5A55", margin: 0 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.8, y: 2.55, w: 3.9, h: 1.25, fill: { color: "FDEAF1" }, rectRadius: 0.08, line: { type: "none" } });
s.addText([{ text: "TEST", options: { bold: true } }, { text: "   ~20%", options: { bold: false, color: "8A3A5A" } }], { x: 9.05, y: 2.7, w: 3.4, h: 0.4, fontFace: FH, fontSize: 14, color: ACCENT, margin: 0 });
s.addText("each user's latest interactions", { x: 9.05, y: 3.12, w: 3.4, h: 0.5, fontFace: F, fontSize: 12.5, color: "8A3A5A", margin: 0 });
s.addText("time  →", { x: 0.6, y: 3.95, w: 12, h: 0.3, fontFace: F, fontSize: 11, italic: true, color: MUTE, margin: 0 });
// the catch + fix
s.addText("The data challenge", { x: 0.6, y: 4.35, w: 6, h: 0.35, fontFace: FH, fontSize: 15, bold: true, color: ACCENT, margin: 0 });
s.addText([
  { text: "The listening file has no timestamps", options: { bullet: true, breakLine: true, bold: true, color: INK } },
  { text: "Only tag assignments are dated → just ~22% of interactions are datable", options: { bullet: true, breakLine: true, color: "4A4763" } },
  { text: "Garbage dates (e.g. 1956) filtered to 2005–2011", options: { bullet: true, color: "4A4763" } },
], { x: 0.6, y: 4.75, w: 6.0, h: 1.9, fontFace: F, fontSize: 13.5, paraSpaceAfter: 6 });
s.addText("The solution", { x: 7.0, y: 4.35, w: 6, h: 0.35, fontFace: FH, fontSize: 15, bold: true, color: TEAL, margin: 0 });
s.addText([
  { text: "Per-user temporal split using tag-derived times", options: { bullet: true, breakLine: true, bold: true, color: INK } },
  { text: "Undated plays → train (known background history)", options: { bullet: true, breakLine: true, color: "4A4763" } },
  { text: "Every test user stays in train (required by CF/MF); no cold-start leakage", options: { bullet: true, color: "4A4763" } },
], { x: 7.0, y: 4.75, w: 5.7, h: 1.9, fontFace: F, fontSize: 13.5, paraSpaceAfter: 6 });
foot(s);

// =====================================================================
// 6. TECHNICAL CHALLENGES
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "Technical challenges", "Four problems the data threw up");
const chal = [
  ["Temporal split with no timestamps", "Derived interaction times from tag-assignment dates; per-user hold-out of the latest interactions.", "🕒"],
  ["Mixed file encodings", "artists.dat is UTF-8 but tags.dat is Latin-1 — wrong codec corrupted artist names (“FranÃ§ois”).", "🔤"],
  ["Spurious SVD matmul warnings", "NumPy's matmul flagged phantom FP errors; replaced with an element-wise multiply-and-sum.", "🧮"],
  ["Collaborative filtering collapse", "KNN ranked only obscure 1–2 listener artists. Fixed with min_k, min_support and support-aware ranking.", "📉"],
];
chal.forEach((c, i) => {
  const xx = 0.6 + (i % 2) * 6.15;
  const yy = 1.75 + Math.floor(i / 2) * 2.45;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: xx, y: yy, w: 5.95, h: 2.2, fill: { color: WHITE }, rectRadius: 0.1, line: { color: LINE, width: 1 }, shadow: shadow() });
  s.addShape(pres.shapes.OVAL, { x: xx + 0.32, y: yy + 0.32, w: 0.62, h: 0.62, fill: { color: TINT } });
  s.addText(c[2], { x: xx + 0.32, y: yy + 0.3, w: 0.62, h: 0.62, fontSize: 20, align: "center", valign: "middle", margin: 0 });
  s.addText(c[0], { x: xx + 1.15, y: yy + 0.32, w: 4.6, h: 0.65, fontFace: FH, fontSize: 15.5, bold: true, color: INK, valign: "middle", margin: 0 });
  s.addText(c[1], { x: xx + 0.34, y: yy + 1.1, w: 5.3, h: 0.95, fontFace: F, fontSize: 13, color: MUTE, margin: 0, lineSpacingMultiple: 1.08 });
});
foot(s);

// =====================================================================
// 7. RESULTS TABLE
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "Results", "One comparison, every metric");
s.addText("Temporal split · top-10 · 1,517 test users. Best in each column highlighted.", { x: 0.6, y: 1.58, w: 12, h: 0.35, fontFace: F, fontSize: 13, color: MUTE });
const hdr = ["Method", "MAE↓", "RMSE↓", "Recall@10↑", "NDCG↑", "MRR↑", "Novelty↑", "Diversity↑", "Coverage↑", "PopBias↓"];
const rows = [
  ["random",        "1.406", "1.727", "0.000", "0.000", "0.000", "9.93", "0.99", "0.16", "0.10"],
  ["most_popular",  "0.832", "1.055", "0.092", "0.057", "0.066", "2.19", "0.65", "0.00", "1.00"],
  ["user_cf",       "0.807", "1.017", "0.065", "0.037", "0.044", "5.27", "0.87", "0.04", "0.89"],
  ["item_cf",       "0.834", "1.063", "0.026", "0.017", "0.028", "4.59", "0.86", "0.04", "0.96"],
  ["matrix_fact",   "0.791", "1.013", "0.020", "0.010", "0.012", "4.45", "0.88", "0.01", "0.99"],
  ["content_based", "0.833", "1.040", "0.084", "0.056", "0.070", "8.03", "0.34", "0.10", "0.42"],
];
// best cell per column (by direction): index -> winning method row
const best = { 1:"matrix_fact",2:"matrix_fact",3:"most_popular",4:"most_popular",5:"content_based",6:"random",7:"random",8:"random",9:"random" };
const headRow = hdr.map((h,i)=>({ text:h, options:{ fill:{color:DARK}, color:"FFFFFF", bold:true, fontSize:12, align: i===0?"left":"center", valign:"middle" }}));
const body = rows.map(r => r.map((cell,i) => {
  if (i===0) {
    const m = M[cell];
    return { text: `${m.i} ${m.n}`, options:{ bold:true, color: m.c, fontSize:12.5, align:"left", valign:"middle", fill:{color:"FFFFFF"} } };
  }
  const isBest = best[i] === r[0];
  return { text: cell, options:{ align:"center", valign:"middle", fontSize:12.5, bold:isBest, color: isBest?INK:"4A4763", fill:{ color: isBest? "FFE3EE" : "FFFFFF" } } };
}));
s.addTable([headRow, ...body], {
  x: 0.6, y: 2.05, w: 12.1, colW: [2.5,1.04,1.04,1.28,0.94,0.94,1.06,1.16,1.16,1.0],
  rowH: 0.52, border: { pt: 0.5, color: LINE }, valign: "middle", fontFace: F,
});
s.addText([
  { text: "Read it as a trade-off, not a leaderboard:  ", options: { bold: true, color: INK } },
  { text: "Matrix Factorisation wins rating accuracy · Most-Popular wins raw recall · Content-Based wins discovery (novelty, coverage, low popularity bias).", options: { color: MUTE } },
], { x: 0.6, y: 6.05, w: 12.1, h: 0.7, fontFace: F, fontSize: 13.5, lineSpacingMultiple: 1.1 });
foot(s);

// =====================================================================
// 8. ACCURACY CHARTS
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "Accuracy", "Who predicts and ranks best?");
const order = ["random","most_popular","user_cf","item_cf","matrix_fact","content_based"];
const labels = order.map(k => M[k].n.replace("Matrix Factorisation","SVD").replace("Content-Based","Content").replace("User-User CF","User-CF").replace("Item-Item CF","Item-CF").replace("Most Popular","Popular"));
const colors = order.map(k => M[k].c);
const rmseVals = { random:1.727, most_popular:1.055, user_cf:1.017, item_cf:1.063, matrix_fact:1.013, content_based:1.040 };
const recallVals = { random:0.000, most_popular:0.092, user_cf:0.065, item_cf:0.026, matrix_fact:0.020, content_based:0.084 };
s.addText("RMSE — rating accuracy (lower is better)", { x: 0.6, y: 1.7, w: 6, h: 0.35, fontFace: FH, fontSize: 14, bold: true, color: INK });
s.addChart(pres.charts.BAR, [{ name:"RMSE", labels, values: order.map(k=>rmseVals[k]) }], {
  x: 0.5, y: 2.1, w: 6.1, h: 4.4, barDir:"col", chartColors: colors,
  showValue:true, dataLabelPosition:"outEnd", dataLabelColor:"4A4763", dataLabelFontSize:10, dataLabelFormatCode:"0.00",
  catAxisLabelColor:"64748B", catAxisLabelFontSize:10, valAxisHidden:true, valGridLine:{style:"none"},
  showLegend:false, barGapWidthPct:45, chartArea:{fill:{color:"FFFFFF"}},
});
s.addText("Recall@10 — ranking quality (higher is better)", { x: 6.9, y: 1.7, w: 6, h: 0.35, fontFace: FH, fontSize: 14, bold: true, color: INK });
s.addChart(pres.charts.BAR, [{ name:"Recall@10", labels, values: order.map(k=>recallVals[k]) }], {
  x: 6.8, y: 2.1, w: 6.1, h: 4.4, barDir:"col", chartColors: colors,
  showValue:true, dataLabelPosition:"outEnd", dataLabelColor:"4A4763", dataLabelFontSize:10, dataLabelFormatCode:"0.000",
  catAxisLabelColor:"64748B", catAxisLabelFontSize:10, valAxisHidden:true, valGridLine:{style:"none"},
  showLegend:false, barGapWidthPct:45, chartArea:{fill:{color:"FFFFFF"}},
});
foot(s);

// =====================================================================
// 9. BEYOND ACCURACY
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "Beyond accuracy", "Accuracy is not enough");
const novVals = { random:9.93, most_popular:2.19, user_cf:5.27, item_cf:4.59, matrix_fact:4.45, content_based:8.03 };
const popVals = { random:0.10, most_popular:1.00, user_cf:0.89, item_cf:0.96, matrix_fact:0.99, content_based:0.42 };
s.addText("Novelty — are recs non-obvious? (higher is better)", { x: 0.6, y: 1.7, w: 6, h: 0.35, fontFace: FH, fontSize: 14, bold: true, color: INK });
s.addChart(pres.charts.BAR, [{ name:"Novelty", labels, values: order.map(k=>novVals[k]) }], {
  x: 0.5, y: 2.1, w: 6.1, h: 4.4, barDir:"col", chartColors: colors,
  showValue:true, dataLabelPosition:"outEnd", dataLabelColor:"4A4763", dataLabelFontSize:10, dataLabelFormatCode:"0.0",
  catAxisLabelColor:"64748B", catAxisLabelFontSize:10, valAxisHidden:true, valGridLine:{style:"none"},
  showLegend:false, barGapWidthPct:45, chartArea:{fill:{color:"FFFFFF"}},
});
s.addText("Popularity bias — % from top-10% popular (lower = fairer)", { x: 6.9, y: 1.7, w: 6, h: 0.35, fontFace: FH, fontSize: 14, bold: true, color: INK });
s.addChart(pres.charts.BAR, [{ name:"PopBias", labels, values: order.map(k=>popVals[k]) }], {
  x: 6.8, y: 2.1, w: 6.1, h: 4.4, barDir:"col", chartColors: colors,
  showValue:true, dataLabelPosition:"outEnd", dataLabelColor:"4A4763", dataLabelFontSize:10, dataLabelFormatCode:"0.00",
  catAxisLabelColor:"64748B", catAxisLabelFontSize:10, valAxisHidden:true, valGridLine:{style:"none"},
  showLegend:false, barGapWidthPct:45, chartArea:{fill:{color:"FFFFFF"}},
});
foot(s);

// =====================================================================
// 10. METHOD COMPARISON NARRATIVE
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "Method comparison", "Each algorithm has a personality");
const persona = [
  ["matrix_fact", "The accurate one", "Best MAE/RMSE — but optimising squared error pins it to popular artists (PopBias 0.99). Great predictions, dull discovery."],
  ["most_popular", "The safe one", "Strongest raw recall, because popular artists are a hard baseline to beat. Zero personalisation, zero surprise."],
  ["content_based", "The explorer", "Nearly matches Popular's recall, wins MRR, 4× more novel, least popularity-biased — but lowest diversity (it tunnels within a genre)."],
];
persona.forEach((p, i) => {
  const yy = 1.8 + i * 1.62;
  const m = M[p[0]];
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: yy, w: 12.1, h: 1.45, fill: { color: TINT }, rectRadius: 0.1, line: { type: "none" } });
  s.addShape(pres.shapes.OVAL, { x: 0.95, y: yy + 0.42, w: 0.62, h: 0.62, fill: { color: m.c } });
  s.addText(m.i, { x: 0.95, y: yy + 0.4, w: 0.62, h: 0.62, fontSize: 22, align: "center", valign: "middle", margin: 0 });
  s.addText([
    { text: m.n + "   ", options: { bold: true, color: INK, fontSize: 17 } },
    { text: p[1], options: { italic: true, color: m.c, fontSize: 15 } },
  ], { x: 1.85, y: yy + 0.18, w: 10.4, h: 0.5, fontFace: FH, margin: 0, valign: "middle" });
  s.addText(p[2], { x: 1.85, y: yy + 0.68, w: 10.5, h: 0.65, fontFace: F, fontSize: 13.5, color: "4A4763", margin: 0, lineSpacingMultiple: 1.05 });
});
foot(s);

// =====================================================================
// 11. THE APP / UX  (recreated comparison for User 2)
// =====================================================================
s = pres.addSlide(); s.background = { color: WHITE }; title(s, "The prototype", "A Streamlit app that makes the trade-off visible");
s.addText([
  { text: "User 2 — an electronic / trip-hop listener: ", options: { color: MUTE } },
  { text: "Air · Morcheeba · Thievery Corporation · Goldfrapp · Daft Punk", options: { italic: true, color: INK } },
], { x: 0.6, y: 1.6, w: 12.1, h: 0.4, fontFace: F, fontSize: 13.5 });
const cols = [
  ["most_popular", ["Britney Spears","Rihanna","The Beatles","Katy Perry","Avril Lavigne"]],
  ["user_cf", ["Regina Spektor","Patrick Wolf","John Foxx","P!nk","Radiohead"]],
  ["matrix_fact", ["Britney Spears","Autechre","The Beatles","Porcupine Tree","Boards of Canada"]],
  ["content_based", ["Massive Attack","J.Viewz","Pogo","Emancipator","Zero 7"]],
];
cols.forEach((c, i) => {
  const xx = 0.6 + i * 3.05;
  const m = M[c[0]];
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: xx, y: 2.15, w: 2.85, h: 4.15, fill: { color: WHITE }, rectRadius: 0.1, line: { color: LINE, width: 1 }, shadow: shadow() });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: xx, y: 2.15, w: 2.85, h: 0.7, fill: { color: m.c }, rectRadius: 0.1, line: { type: "none" } });
  s.addText(`${m.i}  ${m.n}`, { x: xx + 0.12, y: 2.15, w: 2.6, h: 0.7, fontFace: FH, fontSize: 12.5, bold: true, color: "FFFFFF", valign: "middle", margin: 0 });
  c[1].forEach((a, j) => {
    s.addText([{ text: `${j+1}. `, options: { color: m.c, bold: true } }, { text: a, options: { color: INK } }],
      { x: xx + 0.18, y: 2.98 + j * 0.62, w: 2.55, h: 0.56, fontFace: F, fontSize: 12.5, valign: "middle", margin: 0 });
  });
});
s.addText([
  { text: "Same listener, four philosophies. ", options: { bold: true, color: INK } },
  { text: "Content-Based surfaces on-taste discoveries (Massive Attack, Zero 7); Most-Popular and SVD fall back to chart hits.", options: { color: MUTE } },
], { x: 0.6, y: 6.5, w: 12.1, h: 0.35, fontFace: F, fontSize: 13, margin: 0 });
foot(s);

// =====================================================================
// 12. FINAL REMARKS
// =====================================================================
s = pres.addSlide(); s.background = { color: DARK };
s.addText("FINAL REMARKS", { x: 0.7, y: 0.7, w: 11, h: 0.4, fontFace: FH, fontSize: 13, bold: true, color: ACCENT, charSpacing: 2 });
s.addText("What the build taught me", { x: 0.7, y: 1.1, w: 12, h: 0.8, fontFace: FH, fontSize: 32, bold: true, color: WHITE, margin: 0 });
const takeaways = [
  ["No single winner", "The “best” recommender depends on the business goal — safe clicks, discovery, or fairness — not one accuracy number."],
  ["Accuracy hides bias", "RMSE rewarded the most popularity-biased model. Beyond-accuracy metrics exposed what it was really doing."],
  ["The data fights back", "Honest evaluation (a real temporal split) meant engineering around missing timestamps, encodings, and CF degeneracy."],
];
takeaways.forEach((t, i) => {
  const yy = 2.35 + i * 1.42;
  s.addShape(pres.shapes.OVAL, { x: 0.7, y: yy + 0.05, w: 0.5, h: 0.5, fill: { color: ACCENT } });
  s.addText(String(i+1), { x: 0.7, y: yy + 0.02, w: 0.5, h: 0.5, fontFace: FH, fontSize: 18, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0 });
  s.addText(t[0], { x: 1.45, y: yy, w: 11, h: 0.5, fontFace: FH, fontSize: 19, bold: true, color: WHITE, margin: 0 });
  s.addText(t[1], { x: 1.45, y: yy + 0.5, w: 11.2, h: 0.7, fontFace: F, fontSize: 14, color: "C9C5E8", margin: 0, lineSpacingMultiple: 1.08 });
});
s.addText("Next: an implicit-feedback ALS comparison · a hybrid model (Topic 5) · a diversity-control slider in the UI.", { x: 0.7, y: 6.75, w: 12, h: 0.4, fontFace: F, fontSize: 13, italic: true, color: "8E8AB8" });

pres.writeFile({ fileName: "/Users/aum_wagle/Downloads/recsys_individual/slides/Recommender_Systems_Individual_Project.pptx" }).then(f => console.log("WROTE", f));
