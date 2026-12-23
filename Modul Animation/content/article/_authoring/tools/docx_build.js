// Build the reviewer Word file for one article from out/<ID>/<ID>.json.
// usage: node tools/docx_build.js <ID> <visual_assets_dir>
const fs = require("fs"), path = require("path");
const { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType,
        AlignmentType, BorderStyle, ImageRun, LevelFormat, Footer, PageNumber } = require("docx");

const [, , ID, ASSETS] = process.argv;
const ROOT = path.dirname(__dirname);
const d = JSON.parse(fs.readFileSync(path.join(ROOT, "out", ID, ID + ".json"), "utf8"));
const FONT = "Arial";
const W = 9026; // A4 width 11906 - 2*1440 margins (DXA)

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
function image(rel, maxWidthPx) {
  if (!rel || !ASSETS) return null;
  const f = path.join(ASSETS, rel);
  if (!fs.existsSync(f) || !f.endsWith(".png")) return null;
  const s = pngSize(f), w = Math.min(maxWidthPx, s.w), h = Math.round(s.h * w / s.w);
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 },
    children: [new ImageRun({ type: "png", data: fs.readFileSync(f), transformation: { width: w, height: h },
      altText: { title: rel, description: rel, name: rel } })] });
}
const srcRun = ids => (ids && ids.length) ? [new TextRun({ text: "  [" + ids.join(", ") + "]", size: 16, color: "7F7F7F", font: FONT })] : [];
const p = (text, opts = {}) => new Paragraph({ spacing: { after: 140, line: 300 }, ...opts.para,
  children: [new TextRun({ text, font: FONT, size: 22, ...opts.run }), ...(opts.after || [])] });
const cell = (text, bold, fill, width) => new TableCell({ width: { size: width, type: WidthType.DXA },
  shading: fill ? { fill, type: ShadingType.CLEAR, color: "auto" } : undefined,
  margins: { top: 60, bottom: 60, left: 100, right: 100 },
  children: [new Paragraph({ children: [new TextRun({ text, bold, font: FONT, size: 18 })] })] });

const children = [];
children.push(new Paragraph({ shading: { fill: "FBE3E8", type: ShadingType.CLEAR, color: "auto" }, spacing: { after: 200 },
  border: { left: { style: BorderStyle.SINGLE, size: 18, color: "D63A67", space: 6 } },
  children: [new TextRun({ text: d.review_status + " · Draf untuk review tim dan klinisi; bukan untuk publikasi.", bold: true, font: FONT, size: 20, color: "8A1538" })] }));

const meta = [["Content ID", d.article_id], ["Judul kanonik", d.title], ["Judul ramah pengguna", d.alt_title],
  ["Modul / kategori", d.module + " · " + d.category_id], ["Prioritas", String(d.priority)],
  ["Video pasangan", d.paired_video_topic_ids.join(", ")], ["Status review", d.review_status], ["Versi", d.version + " (" + d.created + ")"],
  ["Estimasi baca", d.read_minutes + " menit (" + d.word_count + " kata isi)"], ["Audio", d.audio.voice_profile + " — " + d.audio.status]];
if (d.legacy_ids.length) meta.push(["ID lama yang dialihkan", d.legacy_ids.join(", ")]);
children.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [2600, W - 2600],
  rows: meta.map(([k, v]) => new TableRow({ children: [cell(k, true, "F3F0F5", 2600), cell(v, false, null, W - 2600)] })) }));

children.push(new Paragraph({ heading: HeadingLevel.TITLE, spacing: { before: 360, after: 120 }, children: [new TextRun({ text: d.title })] }));
children.push(p(d.deck, { run: { italics: true, size: 24, color: "444444" } }));
const hero = image(d.hero.file, 560); if (hero) { children.push(hero); children.push(p(d.hero.credit, { run: { size: 16, color: "666666", italics: true }, para: { alignment: AlignmentType.CENTER } })); }

for (const b of d.content_blocks) {
  if (b.type === "lead") children.push(p(b.text, { run: { size: 24 }, after: srcRun(b.source_ids) }));
  else if (b.type === "paragraph") children.push(p(b.text, { after: srcRun(b.source_ids) }));
  else if (b.type === "heading") children.push(new Paragraph({ heading: b.level === 2 ? HeadingLevel.HEADING_1 : HeadingLevel.HEADING_2, children: [new TextRun({ text: b.text })] }));
  else if (b.type === "list") b.items.forEach((it, i) => children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 80, line: 300 },
      children: [new TextRun({ text: it, font: FONT, size: 22 }), ...(i === b.items.length - 1 ? srcRun(b.source_ids) : [])] })));
  else if (b.type === "checklist") {
    children.push(p(b.title, { run: { bold: true } }));
    b.items.forEach((it) => children.push(new Paragraph({ spacing: { after: 80, line: 300 }, children: [new TextRun({ text: "\u2610  " + it })] })));
  }
  else if (b.type === "callout") {
    const box = { shading: { fill: "EEF0FA", type: ShadingType.CLEAR, color: "auto" }, border: { left: { style: BorderStyle.SINGLE, size: 18, color: "6C7BC4", space: 6 } } };
    children.push(new Paragraph({ ...box, spacing: { before: 120, after: 0 }, children: [new TextRun({ text: b.title, bold: true, font: FONT, size: 22 })] }));
    children.push(new Paragraph({ ...box, spacing: { after: 160, line: 300 }, children: [new TextRun({ text: b.text, font: FONT, size: 22 }), ...srcRun(b.source_ids)] }));
  } else if (b.type === "figure") {
    const im = image(b.file, 520); if (im) children.push(im);
    children.push(p(b.asset_id + " — " + b.caption, { run: { size: 18, italics: true, color: "444444" }, para: { alignment: AlignmentType.CENTER } }));
    children.push(p("Alt text: " + b.alt + " · " + b.credit, { run: { size: 16, color: "7F7F7F" }, para: { alignment: AlignmentType.CENTER } }));
  }
}
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: "Istilah dalam Artikel" })] }));
for (const g of d.glossary_terms) children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 80 },
  children: [new TextRun({ text: g.term + ": ", bold: true, font: FONT, size: 22 }), new TextRun({ text: g.definition, font: FONT, size: 22 }),
             new TextRun({ text: g.glossary_id ? "  (" + g.glossary_id + ")" : "  (istilah tambahan, belum di GLS-01)", font: FONT, size: 16, color: "7F7F7F" })] }));
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: "Sumber Informasi" })] }));
for (const r of d.references) children.push(new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { after: 80 },
  children: [new TextRun({ text: "[" + r.id + "] " + r.author + ". ", font: FONT, size: 20 }), new TextRun({ text: r.title, italics: true, font: FONT, size: 20 }),
             new TextRun({ text: ". " + r.year + ". " + r.url, font: FONT, size: 20 }),
             new TextRun({ text: "  — status: " + r.verification_status + "; peran: " + r.role, font: FONT, size: 16, color: "7F7F7F" })] }));

const ir = d.internal_review;
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun({ text: "Untuk ditinjau klinisi" })] }));
children.push(p("Bagian ini hanya untuk tim dan peninjau; tidak ditampilkan kepada pembaca di aplikasi.", { run: { italics: true, size: 20, color: "8A1538" } }));
ir.questions.forEach(q => children.push(new Paragraph({ numbering: { reference: "qnum", level: 0 }, spacing: { after: 100, line: 300 }, children: [new TextRun({ text: q, font: FONT, size: 22 })] })));
if (ir.notes.length) {
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "Catatan peninjau di dalam naskah" })] }));
  ir.notes.forEach(n => children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 100, line: 300 },
    children: [new TextRun({ text: (n.section || "Pembuka") + ": ", bold: true, font: FONT, size: 20 }), new TextRun({ text: n.note, font: FONT, size: 20 })] })));
}
if (ir.sources_not_for_final_claims.length) {
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: "Sumber yang belum boleh dipakai untuk klaim final" })] }));
  children.push(p(ir.sources_not_for_final_claims.join(", ") + " — berlabel REQUIRES PRIMARY SOURCE / REQUIRES UPDATE di File 04. Klaim yang memakainya harus dicek ke dokumen primer sebelum disetujui.", { run: { size: 20 } }));
}
children.push(p("Peta klaim–sumber lengkap ada di " + ID + "_source_map.csv.", { run: { size: 18, color: "7F7F7F" } }));

const doc = new Document({
  creator: "Modul Edukasi dan Animasi DTK-BABY", title: d.article_id + " " + d.title, description: d.review_status,
  styles: { default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 40, bold: true, color: "3B0A1E" }, paragraph: { spacing: { before: 360, after: 120 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 30, bold: true, color: "3B0A1E" }, paragraph: { spacing: { before: 320, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 25, bold: true, color: "5A2440" }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 1 } }] },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
    { reference: "qnum", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
      new TextRun({ text: d.article_id + " · " + d.review_status + " · halaman ", font: FONT, size: 16, color: "7F7F7F" }),
      new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: "7F7F7F" })] })] }) },
    children }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync(path.join(ROOT, "out", ID, ID + ".docx"), buf); console.log(ID + ".docx", buf.length, "bytes"); });
