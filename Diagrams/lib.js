// Shared helpers for build_diagrams_doc.js: styles, text with **bold** and `code`, tables, figures, captions.
const fs = require("fs");
const path = require("path");
const D = require("docx");

const NAVY = "14182B", BLUE = "2E3763", GOLD = "8A6A22", GOLDLINE = "C9A24B", SLATE = "5B6275", LINE = "DCE0E8",
  LIGHT = "F3F4F7", WHITE = "FFFFFF", RED = "C23B4E", GREEN = "3C8D5A";
const FONT = "Calibri", MONO = "Consolas";

// A4 with 20 mm margins. All widths are in twips (1 mm = 56.7 twips).
const MM = 56.7;
const PAGE = {
  portrait: { w: 11906, h: 16838, margin: 1134, contentW: 11906 - 2 * 1134, contentWmm: 170, contentHmm: 235 },
  landscape: { w: 16838, h: 11906, margin: 1134, contentW: 16838 - 2 * 1134, contentWmm: 257, contentHmm: 158 },
};

let figureNo = 0, tableNo = 0;
const figures = [];   // { no, caption } for the list of diagrams

// ---------- text ----------
// **bold** and `code` inside a string become runs
function runs(text, base = {}) {
  if (Array.isArray(text)) return text;
  return String(text).split(/(\*\*[^*]+\*\*|`[^`]+`)/).filter(Boolean).map((part) => {
    if (part.startsWith("**")) return new D.TextRun({ text: part.slice(2, -2), bold: true, ...base });
    if (part.startsWith("`")) return new D.TextRun({ text: part.slice(1, -1), font: MONO, size: (base.size || 21) - 2, ...base });
    return new D.TextRun({ text: part, ...base });
  });
}
function p(text, o = {}) {
  return new D.Paragraph({ spacing: { after: o.after ?? 120, line: 288 }, alignment: o.align, keepNext: o.keepNext, keepLines: o.keepNext,
    children: runs(text, { size: o.size || 21, color: o.color || NAVY }) });
}
function bullets(items, o = {}) {
  return items.map((t) => new D.Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60, line: 276 },
    children: runs(t, { size: o.size || 21, color: NAVY }) }));
}
function h1(text) {
  return new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new D.TextRun(text)] });
}
const h1nb = (text) => new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, children: [new D.TextRun(text)] });
const h2pb = (text) => new D.Paragraph({ heading: D.HeadingLevel.HEADING_2, pageBreakBefore: true, children: [new D.TextRun(text)] });
const h3pb = (text) => new D.Paragraph({ heading: D.HeadingLevel.HEADING_3, pageBreakBefore: true, children: [new D.TextRun(text)] });
const h2 = (text) => new D.Paragraph({ heading: D.HeadingLevel.HEADING_2, children: [new D.TextRun(text)] });
const h3 = (text) => new D.Paragraph({ heading: D.HeadingLevel.HEADING_3, children: [new D.TextRun(text)] });
// a shaded note
function note(text, label = "Note") {
  return new D.Paragraph({
    spacing: { before: 80, after: 160, line: 276 }, indent: { left: 140, right: 140 },
    shading: { fill: LIGHT, type: D.ShadingType.CLEAR, color: "auto" },
    border: { left: { style: D.BorderStyle.SINGLE, size: 18, color: GOLDLINE, space: 8 } },
    children: [new D.TextRun({ text: label + ": ", bold: true, size: 20, color: GOLD }), ...runs(text, { size: 20, color: NAVY })],
  });
}
function caption(label, text) {
  return new D.Paragraph({ alignment: D.AlignmentType.CENTER, spacing: { before: 60, after: 200 },
    children: [new D.TextRun({ text: label + " ", bold: true, size: 19, color: GOLD }), new D.TextRun({ text, size: 19, color: SLATE })] });
}

// ---------- tables ----------
// rows: arrays of strings (with **bold** / `code`) ; widths: relative numbers
function table(headers, rows, widths, o = {}) {
  const total = o.total || PAGE.portrait.contentW;
  const sum = widths.reduce((a, b) => a + b, 0);
  const cols = widths.map((w) => Math.round((w / sum) * total));
  cols[cols.length - 1] += total - cols.reduce((a, b) => a + b, 0);
  const size = o.size || 18;
  const border = { style: D.BorderStyle.SINGLE, size: 4, color: LINE };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (text, i, head, band) => new D.TableCell({
    borders, width: { size: cols[i], type: D.WidthType.DXA },
    shading: head ? { fill: NAVY, type: D.ShadingType.CLEAR, color: "auto" } : band ? { fill: LIGHT, type: D.ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 50, bottom: 50, left: 100, right: 100 }, verticalAlign: D.VerticalAlign.CENTER,
    children: String(text).split("\n").map((line, k, all) => new D.Paragraph({ spacing: { after: k < all.length - 1 ? 40 : 0, line: 252 },
      alignment: o.center && o.center.includes(i) ? D.AlignmentType.CENTER : undefined,
      children: runs(line, head ? { size, bold: true, color: WHITE } : { size, color: NAVY }) })),
  });
  const t = new D.Table({
    width: { size: total, type: D.WidthType.DXA }, columnWidths: cols,
    rows: [
      new D.TableRow({ tableHeader: true, cantSplit: true, children: headers.map((h, i) => cell(h, i, true, false)) }),
      ...rows.map((r, ri) => new D.TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, i, false, ri % 2 === 1)) })),
    ],
  });
  const out = [];
  if (o.caption) { tableNo++; out.push(new D.Paragraph({ keepNext: true, pageBreakBefore: !!o.pageBreak, spacing: { before: 120, after: 80 },
    children: [new D.TextRun({ text: `Table ${tableNo}. `, bold: true, size: 19, color: GOLD }), new D.TextRun({ text: o.caption, size: 19, color: SLATE })] })); }
  out.push(t, new D.Paragraph({ spacing: { after: 120 }, children: [] }));
  return out;
}

// ---------- figures ----------
// The PNG files are drawn at 3 times their size, so the picture is sharp when zoomed on screen.
function pngSize(file) { const b = fs.readFileSync(file); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }
function image(name, orient, o = {}) {
  const file = path.join(__dirname, "png", name + ".png");
  const [w, h] = pngSize(file);
  const cssW = w / 3, cssH = h / 3;
  const maxW = o.maxWmm || PAGE[orient].contentWmm, maxH = o.maxHmm || PAGE[orient].contentHmm;
  const mmPerPx = Math.min(maxW / cssW, maxH / cssH, o.cap || 0.22);   // never bigger than about 10 pt text
  const pxW = Math.round(cssW * mmPerPx * 96 / 25.4), pxH = Math.round(cssH * mmPerPx * 96 / 25.4);
  return new D.ImageRun({ type: "png", data: fs.readFileSync(file), transformation: { width: pxW, height: pxH },
    altText: { title: o.alt || name, description: o.alt || name, name } });
}
// a framed picture with a numbered caption
function figure(name, orient, captionText, o = {}) {
  figureNo++;
  figures.push({ no: figureNo, caption: captionText });
  return [
    new D.Paragraph({ alignment: D.AlignmentType.CENTER, keepNext: true, spacing: { before: 80, after: 40 },
      border: { top: { style: D.BorderStyle.SINGLE, size: 4, color: LINE, space: 6 }, bottom: { style: D.BorderStyle.SINGLE, size: 4, color: LINE, space: 6 },
        left: { style: D.BorderStyle.SINGLE, size: 4, color: LINE, space: 6 }, right: { style: D.BorderStyle.SINGLE, size: 4, color: LINE, space: 6 } },
      children: [image(name, orient, { ...o, alt: captionText })] }),
    caption(`Figure ${figureNo}.`, captionText),
  ];
}

// the picture on the left, text on the right (for tall, narrow pictures)
function figureBeside(name, captionText, sideChildren, o = {}) {
  figureNo++;
  figures.push({ no: figureNo, caption: captionText });
  const total = PAGE.portrait.contentW, left = Math.round(total * (o.leftShare || 0.42));
  const none = { style: D.BorderStyle.NONE, size: 0, color: "auto" };
  const noBorders = { top: none, bottom: none, left: none, right: none };
  return [new D.Table({
    width: { size: total, type: D.WidthType.DXA }, columnWidths: [left, total - left],
    borders: { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none },
    rows: [new D.TableRow({ cantSplit: true, children: [
      new D.TableCell({ borders: noBorders, width: { size: left, type: D.WidthType.DXA }, margins: { top: 0, bottom: 0, left: 0, right: 160 },
        children: [new D.Paragraph({ alignment: D.AlignmentType.CENTER, spacing: { after: 40 }, children: [image(name, "portrait", { maxWmm: (left / MM) - 4, maxHmm: o.maxHmm || 190, alt: captionText })] }),
          caption(`Figure ${figureNo}.`, captionText)] }),
      new D.TableCell({ borders: noBorders, width: { size: total - left, type: D.WidthType.DXA }, margins: { top: 0, bottom: 0, left: 160, right: 0 },
        children: sideChildren }),
    ] })],
  }), new D.Paragraph({ spacing: { after: 80 }, children: [] })];
}

module.exports = { D, p, bullets, h1, h1nb, h2, h3, h2pb, h3pb, note, caption, table, figure, figureBeside, runs, figures, PAGE, MM,
  NAVY, BLUE, GOLD, GOLDLINE, SLATE, LINE, LIGHT, WHITE, RED, GREEN, FONT, MONO };
