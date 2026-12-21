// Build study-guide .docx files (one per event + a Coaches & Families guide) — uploaded to Drive as Google Docs.
// Usage: node guides.js /tmp/events.json outDir
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType,
  LevelFormat, AlignmentType, BorderStyle, Footer, PageNumber,
} = require("docx");

const data = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const OUT = process.argv[3];
fs.mkdirSync(OUT, { recursive: true });
const FONT = "Arial";
const PAGE_W = 12240, MARGIN = 1080, CONTENT_W = PAGE_W - 2 * MARGIN; // 0.75" margins

const strip = (s) => String(s).replace(/\*\*(.+?)\*\*/g, "$1");
function runs(s, base = {}) {
  return String(s).split(/(\*\*.+?\*\*)/g).filter(Boolean).map((p) => {
    const b = /^\*\*.+\*\*$/.test(p);
    return new TextRun(Object.assign({ text: b ? p.slice(2, -2) : p, font: FONT }, base, b ? { bold: true } : {}));
  });
}
const P = (s, opts = {}) => new Paragraph(Object.assign({ children: runs(s, opts.run || {}), spacing: { after: 120 } }, opts.para || {}));
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: t, font: FONT })] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t, font: FONT })] });
const bullet = (s) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(s), spacing: { after: 60 } });
const numbered = (s, ref) => new Paragraph({ numbering: { reference: ref, level: 0 }, children: runs(s), spacing: { after: 80 } });
const check = (s) => new Paragraph({ children: [new TextRun({ text: "☐  ", font: FONT, size: 24 }), ...runs(s)], spacing: { after: 80 } });

function table(header, rows, widths, accent) {
  const cell = (content, w, opts = {}) => new TableCell({
    width: { size: w, type: WidthType.DXA },
    shading: opts.fill ? { type: ShadingType.CLEAR, color: "auto", fill: opts.fill } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({ children: runs(content, opts.run || {}) })],
  });
  const trs = [];
  if (header) trs.push(new TableRow({ tableHeader: true, children: header.map((h, i) => cell(h, widths[i], { fill: accent, run: { bold: true, color: "FFFFFF" } })) }));
  rows.forEach((r, ri) => trs.push(new TableRow({ children: r.map((c, i) => cell(c, widths[i], { fill: ri % 2 ? undefined : "F1F5F9", run: i === 0 ? { bold: true } : {} })) })));
  return new Table({ width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths, rows: trs });
}

function doc(title, children, accent) {
  return new Document({
    creator: "VA Division A Science Olympiad Student Portal",
    title,
    styles: {
      default: { document: { run: { font: FONT, size: 22 } } },
      paragraphStyles: [
        { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 52, bold: true, color: "0F172A" }, paragraph: { spacing: { before: 0, after: 120 } } },
        { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 32, bold: true, color: accent }, paragraph: { spacing: { before: 320, after: 120 }, keepNext: true, outlineLevel: 0 } },
        { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 26, bold: true, color: "0F172A" }, paragraph: { spacing: { before: 220, after: 80 }, keepNext: true, outlineLevel: 1 } },
      ],
    },
    numbering: {
      config: [
        { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
        ...["n1", "n2", "n3"].map((r) => ({ reference: r, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] })),
      ],
    },
    sections: [{
      properties: { page: { size: { width: PAGE_W, height: 15840 }, margin: { top: MARGIN, right: MARGIN, bottom: MARGIN, left: MARGIN } } },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: `${title} · Page `, font: FONT, size: 16, color: "94A3B8" }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: "94A3B8" })] })] }) },
      children,
    }],
  });
}

function eventDoc(e) {
  const A0 = e.accent.replace("#", "");
  const A = [0, 2, 4].map((i) => Math.round(parseInt(A0.slice(i, i + 2), 16) * 0.68).toString(16).padStart(2, "0")).join("").toUpperCase();
  const c = [];
  c.push(new Paragraph({ style: "Title", children: [new TextRun({ text: `${e.icon} ${e.name}`, font: FONT })] }));
  c.push(P(`Study Guide · VA Division A Science Olympiad · ${data.season}`, { run: { color: "64748B", bold: true } }));
  c.push(P(e.hero, { run: { size: 24 } }));
  const facts = [e.kind === "build" ? "Build Event" : "Written Event", e.grade === "3rd" ? "3rd grade only" : "Grades 3–5", `${e.team} students per team`, `${e.minutes}-minute session`, e.eye_label];
  c.push(new Paragraph({ children: [new TextRun({ text: facts.join("  ·  "), font: FONT, bold: true, color: A })], border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "CBD5E1", space: 6 } }, spacing: { after: 200 } }));

  c.push(H1("Overview"));
  c.push(P(e.challenge));
  if (e.kind === "build") c.push(table(["Fact", "Value"], e.stats.map(([v, l]) => [l, v]), [4600, CONTENT_W - 4600], A));
  c.push(H2("⏰ Scheduling (Division A Handbook)"));
  e.schedule.forEach((s) => c.push(bullet(s)));
  c.push(H2("🥽 Eye Protection"));
  e.eye_items.forEach((s) => c.push(bullet(s)));

  if (e.kind === "build") {
    c.push(H2("🚫 Key Rules & Restrictions"));
    e.restrictions.forEach((s) => c.push(bullet(s)));
    c.push(H1("Materials"));
    c.push(table(["Item", "Notes", "Qty"], e.materials.map((m) => [`${m[0]} ${m[1]}`, m[2], m[3]]), [3800, CONTENT_W - 3800 - 1500, 1500], A));
    c.push(H2("🎒 Your Team Must Bring"));
    e.bring.forEach((s) => c.push(bullet(s)));
    if (e.may_bring.length) { c.push(H2("➕ Optional — You May Bring")); e.may_bring.forEach((s) => c.push(bullet(s))); }
    c.push(H1("Scoring"));
    c.push(P(e.formula, { run: { bold: true, size: 24 } }));
    c.push(table(["Part", "How it's calculated", "Notes"], e.score_rows, [2600, 3400, CONTENT_W - 6000], A));
    c.push(H2("★ Worked Example (from the manual)"));
    c.push(P(e.example));
  } else {
    c.push(H2("🎒 Bring"));
    e.bring.forEach((s) => c.push(bullet(s)));
    if (e.may_bring.length) { c.push(H2("➕ You May Bring")); e.may_bring.forEach((s) => c.push(bullet(s))); }
    if (e.not_bring.length) { c.push(H2("🚫 You May NOT Bring")); e.not_bring.forEach((s) => c.push(bullet(s))); }
    for (const [title, kind, items] of e.extra || []) {
      c.push(H2(title));
      if (kind === "table") c.push(table(["Source", "Facilities"], items, [2400, CONTENT_W - 2400], A));
      else items.forEach((s) => c.push(bullet(s)));
    }
    c.push(H1("Scoring"));
    if (e.score_rows) c.push(table(["Part", "How it's calculated", "Notes"], e.score_rows, [2600, 3400, CONTENT_W - 6000], A));
    c.push(P(e.scoring));
  }
  c.push(H2("🤝 Tiebreakers (in order)"));
  e.tiebreakers.forEach((t) => c.push(numbered(t, "n1")));
  if (e.rules_notes.length) { c.push(H2("🔎 Note on the Rules Manual")); e.rules_notes.forEach((s) => c.push(bullet(s))); }

  c.push(H1("Study Guide"));
  if (e.kind === "build") { c.push(H2("📝 Written Assessment Topics")); e.assessment.forEach((s) => c.push(bullet(s))); }
  else { c.push(H2("📖 Official Topic List")); e.manual_topics.forEach((s) => c.push(bullet(s))); }
  for (const [title, rows] of e.topics) {
    c.push(H2(title));
    rows.forEach(([t, d]) => c.push(bullet(`**${t}** — ${d}`)));
  }
  c.push(H1("Vocabulary"));
  c.push(table(["Term", "Definition"], e.vocab, [2800, CONTENT_W - 2800], A));

  if (e.kind === "build") {
    c.push(H1(`Build Strategy (${e.build_min}-minute build)`));
    c.push(P("The written test happens at the same time as the build. Decide before the clock starts who builds and who starts the test — then trade ideas often."));
    e.steps.forEach(([t, time, text, extra]) => c.push(numbered(`**${t}** (${time}) — ${text}${extra.length ? " " + extra.map((x) => "• " + x).join(" ") : ""}`, "n2")));
  } else {
    c.push(H1("Skills Practice"));
    c.push(P("Example tasks from the rules manual — practice each one:"));
    e.examples.forEach((s) => c.push(bullet(s)));
  }
  c.push(H1("Competition Tips"));
  e.tips.forEach(([i, t, p]) => c.push(bullet(`${i} **${t}** — ${p}`)));
  if (e.kind === "build") {
    c.push(H1("Practice Shopping List"));
    c.push(P("All build materials are provided at the tournament. This list is for practicing at home; prices are rough estimates."));
    const rows = [["ANSI Z87+ impact safety glasses (kids' size)", "Must show Z87+", "Vision center / sporting goods", "~$12"], ...e.shopping];
    c.push(table(["Item", "Note", "Where", "Est."], rows, [3600, 2900, CONTENT_W - 3600 - 2900 - 1000, 1000], A));
  }
  c.push(H1("Pre-Competition Checklist"));
  e.checklist.forEach((s) => c.push(check(s)));
  c.push(P(`Unofficial study aid based on the ${data.manual}. The official rules manual is the final word.`, { run: { italics: true, color: "64748B" }, para: { spacing: { before: 240 } } }));
  return doc(`${e.name} — Study Guide ${data.season}`, c, A);
}

function coachesDoc() {
  const A = "0E7490";
  const c = [new Paragraph({ style: "Title", children: [new TextRun({ text: "🧭 Coaches & Families Guide", font: FONT })] }),
    P(`VA Division A Science Olympiad · ${data.season} · summary of the Division A Handbook (updated Sept 5, 2026)`, { run: { color: "64748B", bold: true } }),
    P("The official handbook on the VASO website is the final word. This guide collects the essentials in one place.")];
  for (const [title, items] of data.guide) {
    c.push(H1(title));
    items.forEach((s) => c.push(s.startsWith("☐") ? check(s.replace(/^☐\s*/, "")) : bullet(s)));
  }
  return doc(`Coaches & Families Guide ${data.season}`, c, A);
}

(async () => {
  for (const e of data.events) {
    fs.writeFileSync(path.join(OUT, `${e.file}_StudyGuide.docx`), await Packer.toBuffer(eventDoc(e)));
  }
  fs.writeFileSync(path.join(OUT, "Coaches_and_Families_Guide.docx"), await Packer.toBuffer(coachesDoc()));
  console.log("wrote", data.events.length + 1, "documents");
})();
