// Build editable 16:9 study decks (.pptx) for every event — uploaded to Drive as Google Slides.
// Usage: node decks.js /tmp/events.json outDir
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const data = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const OUT = process.argv[3];
fs.mkdirSync(OUT, { recursive: true });

const W = 13.333, H = 7.5;
const INK = "0F172A", MUTED = "475569", SOFT = "F1F5F9", WHITE = "FFFFFF";
const FONT = "Arial";

const strip = (s) => String(s).replace(/\*\*(.+?)\*\*/g, "$1");
// rich runs from **bold** markup
function runs(s, base) {
  const parts = String(s).split(/(\*\*.+?\*\*)/g).filter(Boolean);
  return parts.map((p) => {
    const b = /^\*\*.+\*\*$/.test(p);
    return { text: b ? p.slice(2, -2) : p, options: Object.assign({}, base, b ? { bold: true } : {}) };
  });
}
// pick the largest font size (pt) that fits text into a w×h box
function fitSize(text, w, h, max = 20, min = 12, lines = 1) {
  const len = strip(text).length + lines * 14;
  for (let s = max; s >= min; s -= 1) {
    const cap = (w * h * 8294) / (s * s) / 1.15;
    if (len <= cap) return s;
  }
  return min;
}
function tint(hex, amt) { // mix with white
  const n = parseInt(hex, 16), r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  const m = (c) => Math.round(c + (255 - c) * amt).toString(16).padStart(2, "0");
  return (m(r) + m(g) + m(b)).toUpperCase();
}
function shade(hex, amt) { // mix with black
  const n = parseInt(hex, 16), r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  const m = (c) => Math.round(c * (1 - amt)).toString(16).padStart(2, "0");
  return (m(r) + m(g) + m(b)).toUpperCase();
}

function buildDeck(e) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.title = `${e.name} — Study Slides ${data.season}`;
  pres.author = "VA Division A Science Olympiad Student Portal";
  pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
  const ACC = e.accent.replace("#", "").toUpperCase();
  const ACC_DARK = shade(ACC, 0.35), ACC_TINT = tint(ACC, 0.86), ACC_MID = tint(ACC, 0.6);

  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: WHITE },
    objects: [
      { text: { text: `${e.name} · VA Division A · ${data.season}`, options: { x: 0.6, y: H - 0.45, w: 8, h: 0.3, fontSize: 10, color: "94A3B8", fontFace: FONT } } },
    ],
    slideNumber: { x: W - 1.2, y: H - 0.45, w: 0.6, h: 0.3, fontSize: 10, color: "94A3B8", fontFace: FONT, align: "right" },
    placeholders: [],
  });

  let n = 0;
  function content(title, tag) {
    const s = pres.addSlide({ masterName: "CONTENT" });
    n++;
    s.addShape(pres.ShapeType.ellipse, { x: 0.55, y: 0.38, w: 0.75, h: 0.75, fill: { color: ACC_TINT }, line: { color: ACC_TINT }, objectName: "Icon circle" });
    s.addText(e.icon, { x: 0.55, y: 0.38, w: 0.75, h: 0.75, fontSize: 22, align: "center", valign: "middle", isTextBox: true, margin: 0, objectName: "Icon" });
    s.addText(title, { x: 1.5, y: 0.38, w: 9.2, h: 0.75, fontSize: 30, bold: true, color: INK, fontFace: FONT, valign: "middle", isTextBox: true, margin: 0, objectName: "Title" });
    if (tag) s.addText(tag.toUpperCase(), { x: W - 2.9, y: 0.55, w: 2.3, h: 0.42, fontSize: 11, bold: true, color: ACC_DARK, align: "center", valign: "middle", isTextBox: true, charSpacing: 2, shape: pres.ShapeType.roundRect, rectRadius: 0.2, fill: { color: ACC_TINT }, objectName: "Tag" });
    return s;
  }
  function bulletBox(s, items, x, y, w, h, opts = {}) {
    const text = items.map(strip).join(" ");
    const size = opts.size || fitSize(text, w - 0.3, h - 0.2, opts.max || 18, 12, items.length);
    const paras = [];
    items.forEach((it, i) => {
      const r = [{ text: strip(it), options: { fontSize: size, color: INK, fontFace: FONT, bullet: opts.numbered ? { type: "number" } : { indent: 18 }, paraSpaceAfter: 8 } }];
      if (i < items.length - 1) r[r.length - 1].options.breakLine = true;
      paras.push(...r);
    });
    s.addText(paras, { x, y, w, h, valign: "top", isTextBox: true, margin: 0.12, fit: "shrink", objectName: opts.name || "List" });
  }
  function card(s, x, y, w, h, heading, items, color, opts = {}) {
    s.addShape(pres.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.12, fill: { color: color || SOFT }, line: { color: color || SOFT }, objectName: (opts.name || "Card") + " background" });
    s.addText(heading, { x: x + 0.2, y: y + 0.12, w: w - 0.4, h: 0.4, fontSize: 13, bold: true, color: opts.headColor || ACC_DARK, fontFace: FONT, isTextBox: true, margin: 0, charSpacing: 1, objectName: (opts.name || "Card") + " heading" });
    bulletBox(s, items, x + 0.1, y + 0.55, w - 0.2, h - 0.65, { max: opts.max || 16, numbered: opts.numbered, name: (opts.name || "Card") + " text" });
  }

  // 1 — Title (dark)
  {
    const s = pres.addSlide(); n++;
    s.background = { color: INK };
    s.addText(`VA DIVISION A · STUDY SLIDES · ${data.season}`, { x: 0.9, y: 1.2, w: 11, h: 0.4, fontSize: 14, bold: true, color: ACC_MID, charSpacing: 4, fontFace: FONT, isTextBox: true, margin: 0 });
    s.addText(e.icon, { x: 0.9, y: 1.9, w: 1.5, h: 1.5, fontSize: 60, align: "center", valign: "middle", isTextBox: true, shape: pres.ShapeType.roundRect, rectRadius: 0.25, fill: { color: shade(ACC, 0.55) } });
    s.addText(e.name, { x: 2.7, y: 1.9, w: 9.8, h: 1.5, fontSize: e.name.length > 24 ? 40 : 52, bold: true, color: WHITE, fontFace: FONT, valign: "middle", isTextBox: true, margin: 0 });
    s.addText(e.hero, { x: 0.9, y: 3.8, w: 11.2, h: 1.2, fontSize: 20, color: "CBD5E1", fontFace: FONT, isTextBox: true, margin: 0, valign: "top" });
    const badges = [e.kind === "build" ? "Build Event" : "Written Event", e.grade === "3rd" ? "3rd Grade Only" : "Grades 3–5", `${e.team} students`, `${e.minutes} minutes`];
    if (e.eye) badges.push(e.eye_label);
    let bx = 0.9;
    badges.forEach((b, i) => {
      const w = 0.35 + b.length * 0.115;
      s.addText(b, { x: bx, y: 5.4, w, h: 0.45, fontSize: 12, bold: true, color: i < 2 ? INK : WHITE, align: "center", valign: "middle", isTextBox: true, shape: pres.ShapeType.roundRect, rectRadius: 0.22, fill: { color: i < 2 ? ACC_MID : "334155" }, objectName: "Badge" });
      bx += w + 0.18;
    });
    s.addText(`Unofficial study aid based on the ${data.manual}`, { x: 0.9, y: 6.7, w: 11, h: 0.3, fontSize: 11, color: "64748B", fontFace: FONT, isTextBox: true, margin: 0 });
  }

  // 2 — Overview
  {
    const s = content(e.kind === "build" ? "The Challenge" : "The Competition", "Overview");
    s.addText(runs(e.challenge, { fontSize: fitSize(e.challenge, 12, 1.8, 20, 14), color: INK, fontFace: FONT }), { x: 0.6, y: 1.45, w: 12.1, h: 1.9, valign: "top", isTextBox: true, margin: 0.05, fit: "shrink", objectName: "Challenge" });
    if (e.kind === "build") {
      const st = e.stats.slice(0, 6), cw = (12.1 - 0.3 * (st.length - 1)) / st.length;
      st.forEach(([v, l], i) => {
        const x = 0.6 + i * (cw + 0.3);
        s.addShape(pres.ShapeType.roundRect, { x, y: 3.7, w: cw, h: 2.6, rectRadius: 0.15, fill: { color: ACC_TINT }, line: { color: ACC_TINT }, objectName: "Stat background" });
        s.addText(v, { x, y: 4.0, w: cw, h: 1.1, fontSize: v.length > 6 ? 26 : 40, bold: true, color: ACC_DARK, align: "center", valign: "middle", isTextBox: true, fontFace: FONT, objectName: "Stat value" });
        s.addText(l, { x: x + 0.1, y: 5.2, w: cw - 0.2, h: 0.8, fontSize: 14, color: MUTED, align: "center", valign: "top", isTextBox: true, fontFace: FONT, objectName: "Stat label" });
      });
    } else {
      const bring = [...e.bring.map((b) => "**Bring:** " + b), ...e.may_bring.map((b) => "**May bring:** " + b), ...e.not_bring.map((b) => "**Not allowed:** " + b)];
      card(s, 0.6, 3.6, 5.9, 3.0, "WHAT TO BRING", bring, SOFT);
      card(s, 6.8, 3.6, 5.9, 3.0, "FORMAT & SCORING", [`${e.format} · ${e.minutes} minutes · ${e.team} students per team`, e.scoring], SOFT);
    }
  }

  // 3 — Schedule & safety
  {
    const s = content("Schedule & Safety", "Tournament day");
    card(s, 0.6, 1.5, 5.9, 5.1, "⏰ SCHEDULING (HANDBOOK)", e.schedule, SOFT, { max: 18 });
    card(s, 6.8, 1.5, 5.9, 5.1, "🥽 EYE PROTECTION", e.eye_items, "FEF3C7", { max: 18, headColor: "92400E" });
  }

  if (e.kind === "build") {
    // 4 — Rules
    {
      const s = content("Rules & Restrictions", "Rules");
      card(s, 0.6, 1.5, 7.4, 5.1, "🚫 KEY RULES", e.restrictions, "FEE2E2", { headColor: "991B1B" });
      const bring = [...e.bring, ...e.may_bring.map((b) => "Optional: " + b)];
      card(s, 8.3, 1.5, 4.4, 5.1, "🎒 BRING", bring, SOFT);
    }
    // 5 — Materials (two columns of rows)
    {
      const s = content("Materials Kit", "Provided");
      const mats = e.materials, half = Math.ceil(mats.length / 2), rowH = Math.min(1.0, 5.0 / half);
      mats.forEach((m, i) => {
        const col = i < half ? 0 : 1, row = i < half ? i : i - half;
        const x = 0.6 + col * 6.2, y = 1.5 + row * (rowH + 0.08);
        s.addShape(pres.ShapeType.roundRect, { x, y, w: 5.9, h: rowH, rectRadius: 0.1, fill: { color: SOFT }, line: { color: SOFT }, objectName: "Material background" });
        s.addText(m[0], { x: x + 0.1, y, w: 0.6, h: rowH, fontSize: 20, align: "center", valign: "middle", isTextBox: true });
        s.addText([{ text: m[1], options: { bold: true, fontSize: 15, color: INK, breakLine: true } }, { text: strip(m[2]), options: { fontSize: 13, color: MUTED } }], { x: x + 0.75, y, w: 3.85, h: rowH, valign: "middle", isTextBox: true, margin: 0.03, fontFace: FONT, fit: "shrink", objectName: "Material text" });
        s.addText(m[3], { x: x + 4.65, y: y + rowH / 2 - 0.2, w: 1.15, h: 0.4, fontSize: 11, bold: true, color: ACC_DARK, align: "center", valign: "middle", isTextBox: true, shape: pres.ShapeType.roundRect, rectRadius: 0.2, fill: { color: ACC_TINT }, objectName: "Quantity" });
      });
    }
    // 6 — Scoring table
    {
      const s = content("Scoring", "Scoring");
      s.addText(e.formula, { x: 0.6, y: 1.45, w: 12.1, h: 0.65, fontSize: 20, bold: true, color: ACC_DARK, align: "center", valign: "middle", isTextBox: true, shape: pres.ShapeType.roundRect, rectRadius: 0.12, fill: { color: ACC_TINT }, objectName: "Formula" });
      const hdr = ["Part", "Calculation", "Notes"].map((t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: ACC_DARK }, fontSize: 13 } }));
      const rows = e.score_rows.map((r) => r.map((c, j) => ({ text: strip(c), options: { fontSize: e.score_rows.length > 5 ? 12 : 13, bold: j === 0, color: INK } })));
      s.addTable([hdr, ...rows], { x: 0.6, y: 2.3, w: 12.1, colW: [3.0, 4.2, 4.9], fontFace: FONT, border: { type: "solid", pt: 0.75, color: "CBD5E1" }, fill: { color: WHITE }, valign: "middle", margin: 0.06, objectName: "Scoring table" });
    }
    // 7 — Example + tiebreakers
    {
      const s = content("Worked Example & Tiebreakers", "Scoring");
      card(s, 0.6, 1.5, 6.6, 5.1, "★ WORKED EXAMPLE (FROM THE MANUAL)", [e.example], "FEF9C3", { headColor: "854D0E", max: 18 });
      const right = e.tiebreakers.map((t, i) => `${i + 1}. ${t}`);
      const h1 = e.rules_notes.length ? 2.3 : 5.1;
      card(s, 7.5, 1.5, 5.2, h1, "🤝 TIEBREAKERS", right, "DCFCE7", { headColor: "166534" });
      if (e.rules_notes.length) card(s, 7.5, 4.0, 5.2, 2.6, "🔎 NOTE ON THE MANUAL", e.rules_notes, "EDE9FE", { headColor: "5B21B6", max: 14 });
    }
    // 8 — Written test topics
    {
      const s = content("Written Test Topics", "Study");
      card(s, 0.6, 1.5, 12.1, 5.1, "THE WRITTEN ASSESSMENT HAPPENS DURING THE BUILD. IT CAN COVER:", e.assessment, ACC_TINT, { max: 20 });
    }
  } else {
    // Official topics
    {
      const s = content("Official Topics", "Topics");
      card(s, 0.6, 1.5, 12.1, 5.1, "FROM THE RULES MANUAL", e.manual_topics, ACC_TINT, { max: 18 });
    }
    for (const [title, kind, items] of e.extra || []) {
      const s = content(title.replace(/^\S+\s/, ""), "Key facts");
      const its = kind === "table" ? items.map(([a, b]) => `**${a}:** ${b}`) : items;
      card(s, 0.6, 1.5, 12.1, 5.1, title.split(" ")[0] + " " + title.replace(/^\S+\s/, "").toUpperCase(), its, SOFT, { max: 17 });
    }
    if (e.score_rows) {
      const s = content("Scoring", "Scoring");
      const hdr = ["Part", "Calculation", "Notes"].map((t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: ACC_DARK }, fontSize: 13 } }));
      const rows = e.score_rows.map((r) => r.map((c, j) => ({ text: strip(c), options: { fontSize: 13, bold: j === 0, color: INK } })));
      s.addTable([hdr, ...rows], { x: 0.6, y: 1.5, w: 12.1, colW: [3.0, 4.2, 4.9], fontFace: FONT, border: { type: "solid", pt: 0.75, color: "CBD5E1" }, valign: "middle", margin: 0.06, objectName: "Scoring table" });
      if (e.rules_notes.length) card(s, 0.6, 4.6, 12.1, 2.0, "🔎 NOTE ON THE MANUAL", e.rules_notes, "EDE9FE", { headColor: "5B21B6", max: 15 });
    } else if (e.rules_notes.length) {
      const s = content("Note on the Rules Manual", "Rules");
      card(s, 0.6, 1.5, 12.1, 3.0, "🔎 WHAT TO KNOW", e.rules_notes, "EDE9FE", { headColor: "5B21B6", max: 18 });
    }
  }

  // Topic slides: term cards in a grid
  for (const [title, rows] of e.topics) {
    const icon = title.split(" ")[0], name = title.replace(/^\S+\s/, "");
    const s = content(name, "Study " + icon);
    const nRows = rows.length, cols = nRows > 3 ? 2 : 1, perCol = Math.ceil(nRows / cols);
    const cw = cols === 2 ? 5.95 : 12.1, gap = 0.2, ch = (5.1 - gap * (perCol - 1)) / perCol;
    rows.forEach(([term, def], i) => {
      const c = Math.floor(i / perCol), r = i % perCol;
      const x = 0.6 + c * (cw + 0.2), y = 1.5 + r * (ch + gap);
      s.addShape(pres.ShapeType.roundRect, { x, y, w: cw, h: ch, rectRadius: 0.1, fill: { color: r % 2 ? SOFT : ACC_TINT }, line: { color: r % 2 ? SOFT : ACC_TINT }, objectName: "Term background" });
      const size = fitSize(term + " " + def, cw - 0.4, ch - 0.15, 17, 12);
      s.addText([{ text: term, options: { bold: true, color: ACC_DARK, fontSize: size + 1, breakLine: true } }, ...runs(strip(def), { color: INK, fontSize: size })], { x: x + 0.15, y, w: cw - 0.3, h: ch, valign: "middle", isTextBox: true, margin: 0.05, fontFace: FONT, fit: "shrink", objectName: "Term" });
    });
  }

  // Vocabulary tables (10 per slide)
  for (let i = 0; i < e.vocab.length; i += 10) {
    const chunk = e.vocab.slice(i, i + 10);
    const s = content("Key Vocabulary" + (e.vocab.length > 10 ? ` (${i / 10 + 1})` : ""), "Vocab");
    const rows = chunk.map(([t, d], j) => [{ text: t, options: { bold: true, color: ACC_DARK, fontSize: 14, fill: { color: j % 2 ? WHITE : SOFT } } }, { text: d, options: { color: INK, fontSize: 14, fill: { color: j % 2 ? WHITE : SOFT } } }]);
    s.addTable(rows, { x: 0.6, y: 1.45, w: 12.1, colW: [3.2, 8.9], fontFace: FONT, border: { type: "none" }, valign: "middle", rowH: 0.49, margin: 0.08, objectName: "Vocabulary table" });
  }

  if (e.kind === "build") {
    const s = content("Build Strategy", "Plan");
    const steps = e.steps, rowH = (5.2 - 0.12 * (steps.length - 1)) / steps.length;
    steps.forEach(([t, time, text], i) => {
      const y = 1.45 + i * (rowH + 0.12);
      s.addText(String(i + 1), { x: 0.6, y: y + rowH / 2 - 0.3, w: 0.6, h: 0.6, fontSize: 18, bold: true, color: WHITE, align: "center", valign: "middle", isTextBox: true, shape: pres.ShapeType.ellipse, fill: { color: ACC_DARK }, objectName: "Step number" });
      s.addText([{ text: t + "  ", options: { bold: true, fontSize: 15, color: INK } }, { text: time, options: { bold: true, fontSize: 12, color: ACC_DARK, breakLine: true } }, { text: strip(text), options: { fontSize: 13, color: MUTED } }], { x: 1.4, y, w: 11.3, h: rowH, valign: "middle", isTextBox: true, margin: 0.03, fontFace: FONT, fit: "shrink", objectName: "Step" });
    });
  } else {
    const s = content("Skills to Practice", "Practice");
    card(s, 0.6, 1.5, 12.1, 5.1, "EXAMPLE TASKS FROM THE RULES MANUAL", e.examples, SOFT, { max: 18 });
  }

  // Tips grid 3×2
  {
    const s = content("Competition Tips", "Tips");
    const cw = (12.1 - 0.4) / 3, chh = 2.45;
    e.tips.slice(0, 6).forEach(([ic, t, p], i) => {
      const x = 0.6 + (i % 3) * (cw + 0.2), y = 1.5 + Math.floor(i / 3) * (chh + 0.2);
      s.addShape(pres.ShapeType.roundRect, { x, y, w: cw, h: chh, rectRadius: 0.12, fill: { color: i % 2 ? SOFT : ACC_TINT }, line: { color: i % 2 ? SOFT : ACC_TINT }, objectName: "Tip background" });
      s.addText(ic, { x: x + 0.15, y: y + 0.15, w: 0.6, h: 0.6, fontSize: 22, isTextBox: true, margin: 0 });
      s.addText(t, { x: x + 0.85, y: y + 0.15, w: cw - 1.0, h: 0.6, fontSize: 15, bold: true, color: INK, valign: "middle", isTextBox: true, margin: 0, fontFace: FONT, objectName: "Tip title" });
      s.addText(strip(p), { x: x + 0.2, y: y + 0.85, w: cw - 0.4, h: chh - 1.0, fontSize: fitSize(p, cw - 0.4, chh - 1.0, 16, 12), color: MUTED, valign: "top", isTextBox: true, margin: 0, fontFace: FONT, fit: "shrink", objectName: "Tip text" });
    });
  }

  // Checklist
  {
    const s = content("Pre-Competition Checklist", "Checklist");
    const items = e.checklist, half = Math.ceil(items.length / 2), rh = Math.min(1.0, 5.1 / half);
    items.forEach((c, i) => {
      const col = i < half ? 0 : 1, row = i < half ? i : i - half;
      const x = 0.6 + col * 6.2, y = 1.5 + row * rh;
      s.addShape(pres.ShapeType.roundRect, { x, y: y + rh / 2 - 0.17, w: 0.34, h: 0.34, rectRadius: 0.06, fill: { color: WHITE }, line: { color: ACC_DARK, width: 1.5 }, objectName: "Checkbox" });
      s.addText(runs(c, { fontSize: 15, color: INK, fontFace: FONT }), { x: x + 0.5, y, w: 5.5, h: rh, valign: "middle", isTextBox: true, margin: 0, fit: "shrink", objectName: "Checklist item" });
    });
  }

  // Closing (dark)
  {
    const s = pres.addSlide(); n++;
    s.background = { color: INK };
    s.addText(`${e.icon}  Ready to practice?`, { x: 0.9, y: 2.0, w: 11.5, h: 1.0, fontSize: 44, bold: true, color: WHITE, fontFace: FONT, isTextBox: true, margin: 0 });
    s.addText([
      { text: "Take the auto-graded practice quiz (Google Forms) and read the full study guide (Google Docs) — both are linked on the event page of the Google Site and the student portal.", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: `The official ${data.manual} is the final word. Check the VASO website for any rule clarifications.` },
    ], { x: 0.9, y: 3.3, w: 11.3, h: 2.2, fontSize: 20, color: "CBD5E1", fontFace: FONT, isTextBox: true, margin: 0, valign: "top" });
    s.addText("science-portal.github.io  ·  virginiaso.org/div-a", { x: 0.9, y: 6.2, w: 11, h: 0.4, fontSize: 14, bold: true, color: ACC_MID, fontFace: FONT, isTextBox: true, margin: 0 });
  }
  return pres;
}

(async () => {
  for (const e of data.events) {
    const pres = buildDeck(e);
    const file = path.join(OUT, `${e.file}_StudySlides.pptx`);
    await pres.writeFile({ fileName: file });
    console.log(e.slug, "->", path.basename(file));
  }
})();
