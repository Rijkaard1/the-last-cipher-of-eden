// Builds ../Eden_Design_Diagrams.docx: the design diagrams as pictures, each with a full explanation.
// First run:  node render_diagrams.js   (draws the pictures into ./png)
// Then:       node build_diagrams_doc.js [output.docx]
// The "Contents" page is a Word field: after building, update_toc.ps1 lets Word fill in the page numbers.
const fs = require("fs");
const path = require("path");
const L = require("./lib.js");
const { D, PAGE, NAVY, GOLD, GOLDLINE, SLATE, LINE, FONT } = L;

const OUT = process.argv[2] || path.join(__dirname, "..", "Eden_Design_Diagrams.docx");

// the sections are built in document order, so the figures and tables are numbered in order
const front = require("./sec_front.js")(L);
const useCaseAndSequences = require("./sec_usecase_seq.js")(L);
const activity = require("./sec_activity.js")(L);
const classes = require("./sec_class.js")(L);

const all = [
  { orient: "portrait", first: true, children: [...front.cover, ...front.contents(), ...front.body] },
  ...useCaseAndSequences, ...activity, ...classes,
];
// neighbours with the same page orientation share one section (no empty page between them)
const merged = [];
all.forEach((s) => {
  const last = merged[merged.length - 1];
  if (last && last.orient === s.orient && !s.first) last.children.push(...s.children);
  else merged.push({ orient: s.orient, first: !!s.first, children: [...s.children] });
});

const footer = (orient) => new D.Footer({ children: [new D.Paragraph({
  tabStops: [{ type: D.TabStopType.RIGHT, position: PAGE[orient].contentW }],
  border: { top: { style: D.BorderStyle.SINGLE, size: 4, color: LINE, space: 6 } },
  children: [new D.TextRun({ text: "The Last Cipher of Eden  |  Design Diagrams", size: 17, color: SLATE }),
    new D.TextRun({ children: ["\t", D.PageNumber.CURRENT], size: 17, color: SLATE })] })] });

const sections = merged.map((s) => ({
  properties: {
    titlePage: s.first,
    page: { size: { width: 11906, height: 16838, orientation: s.orient === "landscape" ? D.PageOrientation.LANDSCAPE : D.PageOrientation.PORTRAIT },
      margin: { top: 1134, bottom: 1134, left: 1134, right: 1134, footer: 560 } },
  },
  footers: s.first ? { default: footer(s.orient), first: new D.Footer({ children: [new D.Paragraph({ children: [] })] }) } : { default: footer(s.orient) },
  children: s.children,
}));

const doc = new D.Document({
  creator: "Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant",
  title: "The Last Cipher of Eden - Design Diagrams",
  description: "Use case, sequence, activity and class diagrams of The Last Cipher of Eden, each with a full explanation",
  styles: {
    default: { document: { run: { font: FONT, size: 21, color: NAVY } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 38, bold: true, color: NAVY },
        paragraph: { spacing: { before: 0, after: 200 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: D.BorderStyle.SINGLE, size: 12, color: GOLDLINE, space: 6 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true, color: NAVY }, paragraph: { spacing: { before: 280, after: 100 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 23, bold: true, color: GOLD }, paragraph: { spacing: { before: 220, after: 80 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [{ reference: "bullets", levels: [{ level: 0, format: D.LevelFormat.BULLET, text: "\u2022", alignment: D.AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 500, hanging: 260 } } } }] }] },
  sections,
});

D.Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(OUT, buf);
  console.log("written", OUT, (buf.length / 1048576).toFixed(1) + " MB;", L.figures.length, "figures;", merged.length, "sections");
});
