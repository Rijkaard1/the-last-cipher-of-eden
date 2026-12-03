// Builds The Last Cipher of Eden design presentation (.pptx), 26 slides: intro, characters, game design,
// screens grouped by stage, sounds you can play, system design and summary.
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("./apply_theme.js");

// Usage (inside this Presentation folder):  node build_deck.js [output.pptx]
// Default output: The_Last_Cipher_of_Eden_Design.pptx in the DTI413 Project folder.
// After building, run embed_fonts.ps1 so the game fonts travel with the file.
const OUT = process.argv[2] || path.join(__dirname, "..", "The_Last_Cipher_of_Eden_Design.pptx");
const IMG = (n) => path.join(__dirname, "img", n + ".png");
const sizeOf = require("./img/sizes.json");

const THEME = {
  name: "Eden Academic",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "14182B", lt1: "FFFFFF", dk2: "2E3763", lt2: "F7F3E8",
    accent1: "C9A24B", accent2: "D1495B", accent3: "2E3763",
    accent4: "8A6A22", accent5: "3A2D52", accent6: "6B6F80",
    hlink: "2E3763", folHlink: "3A2D52",
  },
};
const BG = "F7F3E8";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.title = "The Last Cipher of Eden - Game and System Design";
pres.author = "Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant";
pres.subject = "DTI413 Innovation Project";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
// named colours
const NAVY = C.text1, BLUE = C.text2, WHITE = C.background1, GOLD = C.accent1, RED = C.accent2,
  GOLDTXT = C.accent4, VIOLET = C.accent5, MUTED = C.accent6;

const shadow = () => ({ type: "outer", color: "14182B", opacity: 0.12, blur: 8, offset: 2, angle: 90 });

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "EDEN_TITLE",
  background: { color: BG },
  objects: [],
});
pres.defineSlideMaster({
  title: "EDEN_CONTENT",
  background: { color: BG },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 10.9, h: 0.85,
        fontFace: THEME.headFontFace, fontSize: 32, bold: true, color: NAVY, valign: "middle", align: "left", margin: 0 },
      text: "Slide title" } },
    { image: { x: 12.15, y: 0.42, w: 0.6, h: 0.6, path: IMG("eden_logo") } },
    { text: { text: "The Last Cipher of Eden  |  Game and System Design",
      options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: MUTED, margin: 0, valign: "top" } } },
  ],
  slideNumber: { x: 12.15, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: MUTED, align: "right", margin: 0 },
});

// ---------- helpers ----------
function img(slide, name, x, y, w, h, opts = {}) {
  // fit inside the box, keep aspect ratio, centre (or bottom-align)
  const [pw, ph] = sizeOf[name];
  const r = Math.min(w / pw, h / ph);
  const iw = pw * r, ih = ph * r;
  const ix = x + (w - iw) / 2;
  const iy = opts.bottom ? y + h - ih : y + (h - ih) / 2;
  slide.addImage({ path: IMG(name), x: ix, y: iy, w: iw, h: ih, altText: opts.alt || name, objectName: "pic_" + name });
}
function card(slide, x, y, w, h, name, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12,
    fill: { color: fill || WHITE }, line: { color: fill || WHITE, width: 0 }, shadow: shadow(), objectName: name });
}
function numberDot(slide, n, x, y, d = 0.42) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: GOLD }, line: { color: GOLD, width: 0 }, objectName: "dot" + n });
  slide.addText(String(n), { x, y, w: d, h: d, align: "center", valign: "middle", fontSize: 14, bold: true,
    color: NAVY, margin: 0, isTextBox: true, fontFace: THEME.headFontFace });
}
// One size scale for every content slide: titles 32 (Cambria), headings 18 (Cambria bold), all body text 18
// (Calibri), small labels in diagrams and captions 12 (Calibri), big numbers 40 (Cambria).
const SIZE = { TITLE: 32, HEAD: 18, BODY: 18, SMALL: 12, STAT: 40 };
function normalise(o) {
  if (!o || o.placeholder) return o;
  const fs = o.fontSize || SIZE.BODY;
  if (o.fontFace === THEME.headFontFace) o.fontSize = fs >= 36 ? SIZE.STAT : SIZE.HEAD;
  else o.fontSize = fs >= 14 ? SIZE.BODY : SIZE.SMALL;
  return o;
}
let SECTION = "Introduction";
function section(name) { SECTION = name; pres.addSection({ title: name }); }
function content(_, title) {
  const s = pres.addSlide({ masterName: "EDEN_CONTENT", sectionTitle: SECTION });
  s.addText(title, { placeholder: "title" });
  const add = s.addText.bind(s);
  s.addText = (text, opts) => add(text, normalise(opts));
  return s;
}

// ---------- helpers for the new slides ----------
const SHOTS = path.join(__dirname, "..", "TheLastCipherOfEden", "Screenshots");
const SOUNDS = path.join(__dirname, "..", "TheLastCipherOfEden", "Assets", "Resources", "Sounds");
function bullets(slide, items, x, y, w, h, o = {}) {
  slide.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { x, y, w, h, fontSize: SIZE.BODY, color: o.color || NAVY, valign: "top", margin: 0, paraSpaceAfter: 10, isTextBox: true });
}
function heading(slide, text, x, y, w, color) {
  slide.addText(text, { x, y, w, h: 0.4, fontSize: SIZE.HEAD, bold: true, color: color || NAVY,
    fontFace: THEME.headFontFace, valign: "middle", margin: 0, isTextBox: true });
}

section("Introduction");
// =====================================================================
// 1. Title
// =====================================================================
{
  const s = pres.addSlide({ masterName: "EDEN_TITLE", sectionTitle: SECTION });
  s.addText("DTI413 INNOVATION PROJECT", { x: 0.8, y: 1.0, w: 6.8, h: 0.4, fontSize: 14, bold: true,
    color: GOLDTXT, charSpacing: 4, margin: 0, isTextBox: true });
  s.addText([{ text: "The Last Cipher", options: { breakLine: true } }, { text: "of Eden" }], { x: 0.8, y: 1.45, w: 7.0, h: 1.9, fontSize: 50, bold: true,
    color: NAVY, fontFace: THEME.headFontFace, valign: "top", margin: 0, isTextBox: true });
  s.addText("Game and System Design", { x: 0.8, y: 3.3, w: 6.8, h: 0.6, fontSize: 26,
    color: BLUE, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addText("A programming-language adventure quiz game for Windows, made with Unity 6 and C#",
    { x: 0.8, y: 3.95, w: 6.6, h: 0.7, fontSize: 16, color: MUTED, margin: 0, isTextBox: true });

  s.addText([
    { text: "Paing Htoo Kyaw", options: { breakLine: true } },
    { text: "Kaung Htoo Tint", options: { breakLine: true } },
    { text: "Htin Lin Aung", options: { breakLine: true } },
    { text: "Linn Thant" },
  ], { x: 0.8, y: 4.9, w: 3.2, h: 1.3, fontSize: 15, color: NAVY, margin: 0, valign: "top", isTextBox: true,
    paraSpaceAfter: 2 });
  s.addText([
    { text: "Digital Technology Innovation", options: { breakLine: true } },
    { text: "Faculty of Science and Technology", options: { breakLine: true } },
    { text: "Kasem Bundit University" },
  ], { x: 4.2, y: 4.9, w: 3.6, h: 1.0, fontSize: 13, color: MUTED, margin: 0, valign: "top", isTextBox: true,
    paraSpaceAfter: 2 });

  // right side: logo and the two heroes
  img(s, "eden_logo", 8.75, 0.75, 3.4, 3.4, { alt: "The Cipher Wheel logo" });
  img(s, "boy", 8.35, 3.95, 2.2, 3.05, { bottom: true, alt: "The Coder" });
  img(s, "girl", 10.45, 3.95, 2.2, 3.05, { bottom: true, alt: "The Girl of Eden" });
  s.addNotes("Introduce the team and the project: The Last Cipher of Eden, an adventure quiz game that teaches " +
    "programming languages. This presentation covers the game design first, then the system design.");
}

// =====================================================================
// About the Game (the game, why we made it, key numbers)
// =====================================================================
{
  const s = content("", "About the Game");
  const cy = 1.4, ch = 3.1;
  card(s, 0.6, cy, 5.9, ch, "card_game");
  heading(s, "The game", 0.95, cy + 0.25, 5.2, GOLDTXT);
  bullets(s, ["A single-player 2D adventure quiz for Windows, played offline",
    "Rescue the Girl of Eden by answering programming questions",
    "Built with Unity 6 and C#; all art and sound made by our team"], 0.95, cy + 0.8, 5.25, 2.2);
  card(s, 6.833, cy, 5.9, ch, "card_why");
  heading(s, "Why we made it", 7.18, cy + 0.25, 5.2, RED);
  bullets(s, ["Learning to program can feel dull and discouraging",
    "A story with a clear goal keeps players motivated",
    "Every answer matters: a mistake puts a Bug in her cell"], 7.18, cy + 0.8, 5.25, 2.2);
  const stats = [["9", "programming languages"], ["4", "levels, Beginner to Legend"],
    ["495", "questions, 55 per language"], ["9", "final programs to fix"]];
  const sy = 4.8, sw = (12.133 - 0.9) / 4, sh = 1.95, gap = 0.3;
  stats.forEach(([n, label], i) => {
    const x = 0.6 + i * (sw + gap);
    card(s, x, sy, sw, sh, "stat" + i, NAVY);
    s.addText(n, { x, y: sy + 0.2, w: sw, h: 0.85, align: "center", fontSize: SIZE.STAT, bold: true, color: GOLD,
      fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
    s.addText(label, { x: x + 0.2, y: sy + 1.05, w: sw - 0.4, h: 0.7, align: "center", fontSize: SIZE.BODY,
      color: WHITE, margin: 0, isTextBox: true });
  });
  s.addNotes("The Last Cipher of Eden is a single-player, offline adventure quiz game for Windows. The player rescues " +
    "the Girl of Eden by answering programming questions in one of nine languages. Learning to program can feel dull, " +
    "so we placed every question inside a story with a clear goal. The game has 9 languages, 4 levels, 495 questions " +
    "and 9 final programs.");
}

// =====================================================================
// 3. The Story
// =====================================================================
{
  const s = content("Game Design", "The Story: Rescue the Girl of Eden");
  const beats = [
    ["boy_sad", "A world built from code", "The Bugs have taken the girl the Coder loves. He asks the player for help."],
    ["cell_0", "Locked on the Firewall", "She waits in the Cipher Cage. Every wrong answer lets one more Bug in."],
    ["boss_evil", "The Overlord", "After four levels, the Boss Bug hands the Coder a broken program."],
    ["hug", "The rescue", "Fixing the program reveals the passcode that opens her cell."],
  ];
  const y = 1.45, w = (12.133 - 0.9) / 4, h = 5.25, gap = 0.3;
  beats.forEach(([pic, head, body], i) => {
    const x = 0.6 + i * (w + gap);
    card(s, x, y, w, h, "beat" + (i + 1));
    img(s, pic, x + 0.25, y + 0.25, w - 0.5, 2.35, { alt: head });
    numberDot(s, i + 1, x + 0.25, y + 2.85);
    s.addText(head, { x: x + 0.8, y: y + 2.77, w: w - 1.0, h: 0.6, fontSize: 16, bold: true, color: NAVY,
      fontFace: THEME.headFontFace, valign: "middle", margin: 0, isTextBox: true });
    s.addText(body, { x: x + 0.25, y: y + 3.5, w: w - 0.5, h: 1.55, fontSize: 14, color: NAVY, valign: "top",
      margin: 0, isTextBox: true });
  });
  s.addNotes("The story gives every question a purpose. The Coder's girlfriend, the Girl of Eden, is locked in the " +
    "Cipher Cage. Wrong answers add Bugs to her cell. After the Legend level the Overlord gives a broken program; " +
    "fixing it reveals the passcode and she is rescued.");
}

section("Characters");
// =====================================================================
// Characters: two per slide
// =====================================================================
{
  const C2 = [
    [{ name: "The Coder", pic: "boy", points: ["The hero and the player's guide", "Gold hoodie, cipher-wheel emblem, laptop",
      "Eight faces on one body"], versions: [["boy", "Normal"], ["boy_sad", "Sad"], ["boy_worried", "Worried"],
      ["boy_happy", "Happy"], ["boy_serious", "Serious"], ["boy_panic", "Panic"], ["boy_confident", "Confident"], ["boy_cry", "Crying"]] },
     { name: "The Girl of Eden", pic: "girl", points: ["Held prisoner by the Bugs", "Gold headband, cream dress, red apple",
      "Shown in her cell before every level"], versions: [["girl", "Normal"], ["girl_sad", "Sad"], ["girl_happy", "Happy"],
      ["cell_0", "In her cell"], ["hug", "Free"]] }],
    [{ name: "The Byte Spider", pic: "bug", points: ["One of the Bugs that fill her cell", "One red eye, gold circuit lines",
      "Warns the player after a wrong answer"], versions: [["bug", "Normal"], ["bug_evil", "Grinning"], ["bug_icon", "Bug counter"],
      ["web", "Its web"]] },
     { name: "The Overlord", pic: "boss", points: ["The Boss Bug, master of every Bug", "Crown of circuit spikes, three red eyes",
      "Gives the final program"], versions: [["boss", "Normal"], ["boss_evil", "Evil grin"], ["boss_hurt", "Injured"]] }],
  ];
  const titles = ["The Coder and the Girl of Eden", "The Byte Spider and the Overlord"];
  C2.forEach((pair, k) => {
    const s = content("", titles[k]);
    const hw = (12.133 - 0.3) / 2;
    pair.forEach((c, j) => {
      const x = 0.6 + j * (hw + 0.3);
      card(s, x, 1.4, hw, 5.35, "char_" + c.pic);
      heading(s, c.name, x + 0.3, 1.6, hw - 0.6, GOLDTXT);
      img(s, c.pic, x + 0.2, 2.1, 1.9, 2.85, { alt: c.name });
      bullets(s, c.points, x + 2.3, 2.2, hw - 2.55, 2.75);
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.2, y: 5.1, w: hw - 0.4, h: 1.45, rectRadius: 0.08,
        fill: { color: NAVY }, line: { color: NAVY, width: 0 }, objectName: "versions" });
      const n = c.versions.length, vw = Math.min(1.1, (hw - 0.6) / n), vx0 = x + (hw - n * vw) / 2;
      c.versions.forEach(([pic, lab], i) => {
        const vx = vx0 + i * vw;
        img(s, pic, vx + 0.04, 5.18, vw - 0.08, 0.95, { alt: c.name + ", " + lab });
        s.addText(lab, { x: vx, y: 6.18, w: vw, h: 0.28, align: "center", fontSize: SIZE.SMALL, color: WHITE,
          margin: 0, isTextBox: true });
      });
    });
    s.addNotes(pair.map((c) => c.name + ": " + c.points.join("; ") + ".").join(" ") +
      " Every character was drawn by our team as SVG code in the colours of the logo.");
  });
}

section("Game Design");
// =====================================================================
// 5. Game Flow
// =====================================================================
{
  const s = content("Game Design", "How an Adventure Works");
  const steps = [
    ["eden_logo", "Main Menu", "Start, How to Play, Sound On/Off, Exit"],
    ["boy_sad", "Briefing", "The Coder tells the story, the rules and the warning"],
    ["bug_evil", "Language", "1 of 9, kept for the whole adventure"],
    ["map_route_beginner", "Four Levels", "Beginner, Amateur, Professional, Legend"],
    ["boss_evil", "Final Challenge", "Fix the Overlord's broken program"],
    ["hug", "Ending", "Victory, bad ending or game over"],
  ];
  const y = 1.4, gap = 0.3, w = (12.133 - 5 * gap) / 6, h = 3.05;
  steps.forEach(([pic, head, body], i) => {
    const x = 0.6 + i * (w + gap);
    card(s, x, y, w, h, "step" + (i + 1));
    img(s, pic, x + 0.2, y + 0.2, w - 0.4, 1.2, { alt: head });
    s.addText(head, { x: x + 0.15, y: y + 1.45, w: w - 0.3, h: 0.65, align: "center", fontSize: 15, bold: true,
      color: NAVY, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
    s.addText(body, { x: x + 0.15, y: y + 2.15, w: w - 0.3, h: 0.8, align: "center", fontSize: 12, color: MUTED,
      valign: "top", margin: 0, isTextBox: true });
    if (i < 5) {
      s.addShape(pres.shapes.ISOSCELES_TRIANGLE, { x: x + w + 0.06, y: y + h / 2 - 0.09, w: 0.18, h: 0.16, rotate: 90,
        fill: { color: GOLD }, line: { color: GOLD, width: 0 }, objectName: "arrow" + i });
    }
  });

  // inside one level
  const ly = 4.75, lh = 2.0;
  card(s, 0.6, ly, 12.133, lh, "level_loop", NAVY);
  s.addText("Inside each level", { x: 0.9, y: ly + 0.25, w: 2.4, h: 0.4, fontSize: 16, bold: true, color: GOLD,
    fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addText("Repeat for every question, then the Treasure Map shows the way to the next level",
    { x: 0.9, y: ly + 0.7, w: 2.4, h: 1.1, fontSize: 12, color: WHITE, valign: "top", margin: 0, isTextBox: true });
  const loop = [["Warning card", "Type, time limit and her cell"], ["Question", "Code, 4 answers, timer, hint"],
    ["Result", "Right or wrong, with an explanation"], ["Treasure Map", "The Coder walks to the next stop"]];
  const px0 = 3.6, pg = 0.45, pw = (12.433 - px0 - 3 * pg) / 4;
  loop.forEach(([head, body], i) => {
    const x = px0 + i * (pw + pg);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: ly + 0.35, w: pw, h: 1.3, rectRadius: 0.1,
      fill: { color: BLUE }, line: { color: BLUE, width: 0 }, objectName: "loop" + i });
    s.addText(head, { x: x + 0.15, y: ly + 0.5, w: pw - 0.3, h: 0.4, fontSize: 15, bold: true, color: GOLD,
      align: "center", margin: 0, isTextBox: true });
    s.addText(body, { x: x + 0.15, y: ly + 0.92, w: pw - 0.3, h: 0.6, fontSize: 12, color: WHITE, align: "center",
      valign: "top", margin: 0, isTextBox: true });
    if (i < 3) {
      s.addText(i === 2 ? "then" : "→", { x: x + pw, y: ly + 0.8, w: pg, h: 0.4, align: "center",
        fontSize: i === 2 ? 11 : 18, color: GOLD, margin: 0, isTextBox: true });
    }
  });
  s.addText("next question ↺", { x: px0 + pw + pg, y: ly + 1.68, w: 2 * pw + pg, h: 0.25, align: "center",
    fontSize: 11, color: GOLD, margin: 0, isTextBox: true });
  s.addNotes("The whole game in one line: main menu, briefing, language choice, four levels, the final challenge and " +
    "one of three endings. Inside each level the same loop repeats: a warning card, the question with its timer, the " +
    "result, and after the last question the Treasure Map.");
}

// =====================================================================
// 6. Levels and Rules
// =====================================================================
{
  const s = content("Game Design", "Four Levels: Fewer Questions, Harder Ones");
  const hdr = (t) => ({ text: t, options: { bold: true, color: GOLD, fill: { color: NAVY }, align: "center" } });
  const cell = (t, o = {}) => ({ text: t, options: Object.assign({ align: "center" }, o) });
  const rows = [
    [hdr("Level"), hdr("Questions per play"), hdr("Question pool"), hdr("Time per question"), hdr("Hint")],
    [cell("Beginner", { align: "left", bold: true }), cell("12"), cell("17"), cell("40 seconds"), cell("No")],
    [cell("Amateur", { align: "left", bold: true }), cell("10"), cell("15"), cell("30 seconds"), cell("No")],
    [cell("Professional", { align: "left", bold: true }), cell("8"), cell("13"), cell("25 seconds"), cell("One per question")],
    [cell("Legend", { align: "left", bold: true }), cell("5"), cell("10"), cell("20 seconds"), cell("One per question")],
  ];
  card(s, 0.6, 1.4, 7.6, 5.35, "levels_card");
  s.addTable(rows, { x: 0.85, y: 1.65, w: 7.1, colW: [1.7, 1.3, 1.15, 1.35, 1.6], rowH: 0.7,
    fontSize: SIZE.BODY, color: NAVY, fontFace: THEME.bodyFontFace, valign: "middle",
    border: { type: "solid", pt: 0.75, color: "E2DCCB" }, fill: { color: "FFFFFF" }, margin: [0, 0.1, 0, 0.1] });
  // key points under the table
  s.addText([
    { text: "35 questions, then the final challenge", options: { bullet: true, breakLine: true } },
    { text: "Every play draws a new random mix", options: { bullet: true } },
  ], { x: 0.85, y: 5.75, w: 7.1, h: 0.85, fontSize: 14, color: NAVY, valign: "top", margin: 0, paraSpaceAfter: 6,
    isTextBox: true });

  // question types
  card(s, 8.5, 1.4, 4.233, 5.35, "types_card", NAVY);
  s.addText("Six question types", { x: 8.8, y: 1.65, w: 3.7, h: 0.45, fontSize: 18, bold: true, color: GOLD,
    fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  const types = ["Multiple choice", "Find the error", "Correct module or import", "Correct loop",
    "Correct data structure", "Quick question"];
  types.forEach((t, i) => {
    const ty = 2.3 + i * 0.68;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.8, y: ty, w: 3.65, h: 0.52, rectRadius: 0.08,
      fill: { color: BLUE }, line: { color: BLUE, width: 0 }, objectName: "type" + i });
    s.addText(t, { x: 9.0, y: ty, w: 3.3, h: 0.52, fontSize: 14, color: WHITE, valign: "middle", margin: 0,
      isTextBox: true });
  });
  s.addNotes("The four levels are played in order. Each level asks fewer questions than the one before, but they are " +
    "harder and the time is shorter. Hints appear from the Professional level. Every level has five extra questions " +
    "in its pool, so every play is a different mix. There are six question types.");
}

// =====================================================================
// 7. The Bug Cell
// =====================================================================
{
  const s = content("Game Design", "The Bug Cell: Every Answer Matters");
  // strip of the six cells
  const cy = 1.4, ch = 2.55;
  card(s, 0.6, cy, 12.133, ch, "cells_card");
  const cw = (12.133 - 0.5) / 6;
  for (let n = 0; n <= 5; n++) {
    const x = 0.85 + n * cw;
    img(s, "cell_" + n, x + 0.15, cy + 0.15, cw - 0.3, 1.8, { alt: n + " Bugs in her cell" });
    s.addText(n === 5 ? "5 Bugs: game over" : n === 1 ? "1 Bug" : n + " Bugs", { x, y: cy + 2.05, w: cw, h: 0.35,
      align: "center", fontSize: 13, bold: n === 5, color: n === 5 ? RED : NAVY, margin: 0, isTextBox: true });
  }

  // three rules
  const rules = [
    ["bug_evil", "Wrong answer or time up", "+1 Bug", "The Byte Spider drops down: \"Boy... be careful.\"", RED],
    ["boy_happy", "Three correct in a row", "−1 Bug", "Only while a Bug is in the cell. The happy Coder praises the player.", GOLDTXT],
    ["boy_cry", "Five Bugs in the cell", "Game over", "She can no longer be saved and all progress is lost.", RED],
  ];
  const ry = 4.2, gap = 0.3, rw = (12.133 - 2 * gap) / 3, rh = 2.55;
  rules.forEach(([pic, head, big, body, col], i) => {
    const x = 0.6 + i * (rw + gap);
    card(s, x, ry, rw, rh, "rule" + i);
    img(s, pic, x + 0.15, ry + 0.3, 1.05, 1.95, { alt: head });
    s.addText(big, { x: x + 1.35, y: ry + 0.2, w: rw - 1.5, h: 0.4, fontSize: 26, bold: true, color: col,
      fontFace: THEME.headFontFace, valign: "middle", margin: 0, isTextBox: true });
    s.addText(head, { x: x + 1.35, y: ry + 0.65, w: rw - 1.5, h: 0.65, fontSize: 14, bold: true, color: NAVY,
      valign: "top", margin: 0, isTextBox: true });
    s.addText(body, { x: x + 1.35, y: ry + 1.4, w: rw - 1.5, h: 1.0, fontSize: 12, color: MUTED, valign: "top",
      margin: 0, isTextBox: true });
  });
  s.addNotes("The Bug cell replaces a plain score. Her cell is shown with the current number of Bugs, from zero to " +
    "five. A wrong answer adds a Bug; three correct answers in a row drive one out. Bugs stay from level to level, and " +
    "five Bugs mean game over. This makes the player think carefully instead of guessing.");
}

// ---------- diagram helpers ----------
const GREEN = "3C8D5A";
// straight segment; arrow at (x2, y2) when arrow is true
function seg(slide, x1, y1, x2, y2, opt = {}) {
  const ln = { color: opt.color || NAVY, width: opt.width || 1.25 };
  if (opt.dash) ln.dashType = "dash";
  const x = Math.min(x1, x2), y = Math.min(y1, y2), w = Math.abs(x2 - x1), h = Math.abs(y2 - y1);
  const flipH = x2 < x1, flipV = y2 < y1;
  // the shape's end point is bottom-right, mirrored by the flips
  if (opt.arrow) ln.endArrowType = "triangle";
  if (opt.startArrow) ln.beginArrowType = "triangle";
  slide.addShape(pres.shapes.LINE, { x, y, w, h, flipH, flipV, line: ln, objectName: opt.name || "line" });
}
// polyline through points [[x,y],...], arrow on the last segment
function poly(slide, pts, opt = {}) {
  for (let i = 0; i < pts.length - 1; i++) {
    seg(slide, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
      Object.assign({}, opt, { arrow: opt.arrow !== false && i === pts.length - 2 }));
  }
}
function box(slide, cx, cy, w, h, text, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx - w / 2, y: cy - h / 2, w, h, rectRadius: 0.08,
    fill: { color: o.fill || WHITE }, line: { color: o.line || NAVY, width: 1 }, objectName: "box_" + text.slice(0, 12) });
  slide.addText(text, { x: cx - w / 2 + 0.05, y: cy - h / 2, w: w - 0.1, h, align: "center", valign: "middle",
    fontSize: o.size || 11, bold: !!o.bold, color: o.color || NAVY, margin: 0, isTextBox: true });
}
function diamond(slide, cx, cy, text, w = 1.15, h = 0.8) {
  slide.addShape(pres.shapes.DIAMOND, { x: cx - w / 2, y: cy - h / 2, w, h, fill: { color: "FBF3DD" },
    line: { color: GOLDTXT, width: 1 }, objectName: "dec_" + text.slice(0, 10) });
  slide.addText(text, { x: cx - w / 2 + 0.12, y: cy - h / 2, w: w - 0.24, h, align: "center", valign: "middle",
    fontSize: 10, bold: true, color: NAVY, margin: 0, isTextBox: true });
}
function label(slide, x, y, text, o = {}) {
  slide.addText(text, { x, y, w: o.w || 0.45, h: 0.22, fontSize: 10, color: o.color || GOLDTXT, bold: true,
    align: o.align || "left", margin: 0, isTextBox: true });
}

// =====================================================================
// 8. Final Challenge and Endings
// =====================================================================
{
  const s = content("Game Design", "The Final Challenge and Three Endings");
  // the program
  const px = 0.6, py = 1.4, pw = 6.55, ph = 5.35;
  card(s, px, py, pw, ph, "program_card", NAVY);
  s.addText("The Overlord's broken program (Python)", { x: px + 0.3, y: py + 0.22, w: pw - 0.6, h: 0.4,
    fontSize: 16, bold: true, color: GOLD, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  const lines = ["import math", "", "cipher = [72, 79, 80, 69]", "", "def decode(numbers):", "    letters = ()",
    "    for n in range(numbers):", "        letters.append(chr(n))", "    return \"\".join(letters)", "",
    "code = math.factorial(7)", "print(decode(cipher) + \"-\" + code)"];
  const ly0 = py + 0.8, lh = 0.3;
  lines.forEach((t, i) => {
    const y = ly0 + i * lh;
    const st = i === 0 ? "fixed" : i === 5 ? "hint" : null;
    if (st) s.addShape(pres.shapes.RECTANGLE, { x: px + 0.25, y, w: pw - 0.5, h: lh,
      fill: { color: st === "fixed" ? GREEN : GOLD, transparency: 70 }, line: { color: NAVY, width: 0 }, objectName: "hl" + i });
    s.addText(String(i + 1), { x: px + 0.3, y, w: 0.35, h: lh, fontSize: 12, color: MUTED, align: "right",
      fontFace: "JetBrains Mono", valign: "middle", margin: 0, isTextBox: true });
    if (t) s.addText(t, { x: px + 0.85, y, w: pw - 1.2, h: lh, fontSize: 12, color: WHITE, fontFace: "JetBrains Mono",
      valign: "middle", margin: 0, isTextBox: true });
  });
  // legend
  const gy = py + ph - 0.62;
  [[GREEN, "Fixed: the right fix turns the line green"], [GOLD, "Hint: the line turns gold with a clue"]].forEach(([c, t], i) => {
    const x = px + 0.3 + i * 3.1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: gy + 0.06, w: 0.28, h: 0.22, rectRadius: 0.04, fill: { color: c },
      line: { color: c, width: 0 }, objectName: "leg" + i });
    s.addText(t, { x: x + 0.38, y: gy, w: 2.65, h: 0.34, fontSize: 11, color: WHITE, valign: "middle", margin: 0, isTextBox: true });
  });

  // rules
  const rx = 7.45, rw = 12.733 - rx;
  card(s, rx, 1.4, rw, 3.25, "rules_card");
  s.addText("How to fix it", { x: rx + 0.3, y: 1.62, w: rw - 0.6, h: 0.4, fontSize: 18, bold: true, color: NAVY,
    fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addText([
    { text: "Click a wrong line, then choose 1 of 4 fixes", options: { bullet: true, breakLine: true } },
    { text: "3 wrong fixes allowed; the 4th ends the game", options: { bullet: true, breakLine: true } },
    { text: "A line with no error adds a Bug", options: { bullet: true, breakLine: true } },
    { text: "Fix them all to get the passcode", options: { bullet: true } },
  ], { x: rx + 0.3, y: 2.1, w: rw - 0.55, h: 2.45, fontSize: 14, color: NAVY, valign: "top", margin: 0,
    paraSpaceAfter: 6, isTextBox: true });

  // endings
  // the bad ending screen shows spider webs and a grinning Byte Spider (EdenSceneBuilder.DecorateDefeat)
  const ends = [["hug", "Victory", "Every error fixed", GREEN], ["bug_evil", "Bad ending", "The 4th wrong fix", RED],
    ["boy_cry", "Game over", "Five Bugs in her cell", RED]];
  const ey = 4.9, eg = 0.25, ew = (rw - 2 * eg) / 3, eh = 1.85;
  ends.forEach(([pic, name, when, col], i) => {
    const x = rx + i * (ew + eg);
    card(s, x, ey, ew, eh, "end" + i);
    if (pic === "bug_evil") {
      // the web in the card's top-left corner, as on the defeat screens
      // the web is drawn light for the game's dark screens, so it sits on a small navy corner here
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.15, y: ey + 0.15, w: ew - 0.3, h: 1.0, rectRadius: 0.08,
        fill: { color: NAVY }, line: { color: NAVY, width: 0 }, objectName: "defeat_screen" });
      s.addImage({ path: IMG("web"), x: x + 0.15, y: ey + 0.15, w: 0.7, h: 0.7, altText: "Spider web", objectName: "pic_web" });
      img(s, pic, x + 0.3, ey + 0.2, ew - 0.6, 0.9, { alt: "A grinning Byte Spider" });
    } else {
      img(s, pic, x + 0.2, ey + 0.12, ew - 0.4, 1.0, { alt: name });
    }
    s.addText(name, { x: x + 0.1, y: ey + 1.15, w: ew - 0.2, h: 0.32, align: "center", fontSize: 15, bold: true,
      color: col, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
    s.addText(when, { x: x + 0.1, y: ey + 1.47, w: ew - 0.2, h: 0.3, align: "center", fontSize: 11, color: MUTED,
      valign: "top", margin: 0, isTextBox: true });
  });
  s.addNotes("After the Legend level the Overlord gives a program in the chosen language with several errors: a wrong " +
    "module, a wrong data structure, a wrong loop and a type error. The player clicks a line and chooses a fix. One free " +
    "hint turns a broken line gold. Fixing everything reveals the passcode and leads to the victory; the fourth wrong " +
    "fix leads to the bad ending, and five Bugs still mean game over.");
}

section("Screens");
// =====================================================================
// Screens: 2 to 4 screenshots per slide, grouped by stage
// =====================================================================
{
  const RATIO = 977 / 1737;
  function shot(s, file, cap, x, y, w, capBox) {
    const h = w * RATIO;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x - 0.06, y: y - 0.06, w: w + 0.12, h: h + 0.12, rectRadius: 0.06,
      fill: { color: NAVY }, line: { color: NAVY, width: 0 }, shadow: shadow(), objectName: "frame_" + file });
    s.addImage({ path: path.join(SHOTS, file + ".png"), x, y, w, h, altText: "Screenshot: " + cap, objectName: "shot_" + file });
    s.addText(cap, Object.assign({ fontSize: SIZE.BODY, color: NAVY, valign: "top", margin: 0, isTextBox: true }, capBox));
    return h;
  }
  const groups = [
    ["The Briefing", [["01_Briefing_Story", "The sad Coder tells the story"], ["02_Briefing_HowItWorks", "He explains how it works"],
      ["03_Briefing_Warning", "The Byte Spider gives the warning"]],
      "Three pages told by the characters: the story, how the adventure works, and the warning about Bugs."],
    ["Starting the Adventure", [["04_LanguageChoice", "Choose 1 of 9 languages"],
      ["05_LevelIntro", "Each level shows its rules and her cell"]],
      "The language cannot be changed during the adventure. Each level introduction shows the questions, the time, the hints and the Bugs in her cell."],
    ["Answering Questions", [["06_QuestionWarning", "A warning card before each question"],
      ["07_Result_Wrong_SpiderReaction", "Wrong: the Byte Spider warns"], ["08_Result_Correct_CoderPraise", "Right: the Coder praises"]],
      "Before each question a warning card shows the type and the time. A wrong answer turns red and the spider drops down; three correct in a row drive a Bug out."],
    ["Between Levels", [["09_Map_BeginnerComplete", "The Treasure Map leads to the next level"],
      ["10_Story_LegendComplete", "After Legend, the Coder thinks Eden is saved"]],
      "After every level the Coder walks along the Treasure Map. After the Legend level he believes Eden is saved, until the screen goes dark."],
    ["The Final Challenge", [["11_Story_Overlord", "The Overlord appears in the dark"],
      ["12_Final_Start", "Fix the broken program line by line"]],
      "The Overlord introduces himself and gives the broken program. The player clicks a wrong line and chooses its fix; three wrong fixes are allowed."],
    ["Defeating the Overlord", [["13_Victory_PowerBall", "The Coder throws a white power ball"],
      ["14_Victory_OverlordDefeated", "The Overlord is defeated"]],
      "When the program is repaired, the Coder throws a power ball. The injured Overlord gives up the passcode."],
    ["The Rescue", [["15_Rescue_FoundHer", "He finds her in the dungeon"], ["16_Rescue_Passcode", "He types the passcode"],
      ["17_Rescue_CellOpen", "The cell opens"], ["18_Rescue_Hug", "They hug under a red heart"]],
      "In the Firewall Dungeon the Coder types the passcode, HOPE-5040 for Python, the cell opens and they hug."],
    ["Victory: She Is Free", [["19_Victory_SheIsFree", "The passcode, the results, and Main Menu or Try Again"]],
      "The victory screen shows the passcode of the cell, the results of the adventure, and Main Menu or Try Again."],
  ];
  groups.forEach(([title, shots, notes]) => {
    const s = content("", title);
    const n = shots.length;
    if (n === 1) {
      const w = 8.4, x = (13.333 - w) / 2;
      const h = shot(s, shots[0][0], shots[0][1], x, 1.45, w, { x, y: 1.45 + w * RATIO + 0.2, w, h: 0.45, align: "center" });
    } else if (n === 2) {
      const w = 5.85;
      shots.forEach(([f, c], i) => {
        const x = 0.66 + i * (w + 0.3);
        const y = 1.4 + (5.4 - (w * RATIO + 1.0)) / 2; // centred in the space under the title
        shot(s, f, c, x, y, w, { x, y: y + w * RATIO + 0.25, w, h: 0.75, align: "center" });
      });
    } else if (n === 3) {
      const w = 3.8;
      shots.forEach(([f, c], i) => {
        const x = 0.66 + i * (w + 0.33);
        const y = 1.4 + (5.4 - (w * RATIO + 1.0)) / 2; // centred in the space under the title
        shot(s, f, c, x, y, w, { x, y: y + w * RATIO + 0.25, w, h: 0.75, align: "center" });
      });
    } else {
      const w = 3.75, cw = 1.95;
      shots.forEach(([f, c], i) => {
        const x = 0.66 + (i % 2) * (w + 0.25 + cw + 0.3), y = 1.5 + Math.floor(i / 2) * 2.6;
        shot(s, f, c, x, y, w, { x: x + w + 0.25, y, w: cw, h: w * RATIO, valign: "middle" });
      });
    }
    s.addNotes(notes);
  });
}

section("Look and Sound");
// =====================================================================
// The Look
// =====================================================================
{
  const s = content("", "The Look");
  card(s, 0.6, 1.4, 5.9, 3.2, "colours_card");
  heading(s, "Colours from the logo", 0.9, 1.6, 5.3, GOLDTXT);
  const sw = [["14182B", "Night blue"], ["C9A24B", "Gold"], ["E8E2CF", "Paper"], ["D1495B", "Red"]];
  sw.forEach(([hex, name], i) => {
    const x = 0.9 + i * 1.33;
    s.addShape(pres.shapes.OVAL, { x: x + 0.2, y: 2.25, w: 0.9, h: 0.9, fill: { color: hex },
      line: { color: "D9D2BE", width: 0.75 }, objectName: "swatch" + i });
    s.addText(name, { x, y: 3.3, w: 1.3, h: 0.4, align: "center", fontSize: SIZE.BODY, bold: true, color: NAVY, margin: 0, isTextBox: true });
    s.addText("#" + hex, { x, y: 3.72, w: 1.3, h: 0.3, align: "center", fontSize: SIZE.SMALL, color: MUTED, margin: 0, isTextBox: true });
  });
  card(s, 6.833, 1.4, 5.9, 3.2, "fonts_card");
  heading(s, "Three fonts", 7.13, 1.6, 5.3, GOLDTXT);
  [["Orbitron", "Titles"], ["Chakra Petch", "Text and buttons"], ["JetBrains Mono", "Code"]].forEach(([f, use], i) => {
    const y = 2.2 + i * 0.7;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.13, y, w: 5.3, h: 0.55, rectRadius: 0.06, fill: { color: BG },
      line: { color: BG, width: 0 }, objectName: "font" + i });
    // the name is written in the font itself (installed from TheLastCipherOfEden/Assets/Fonts)
    s.addText(f, { x: 7.3, y, w: 3.0, h: 0.55, fontSize: SIZE.BODY, bold: f === "Orbitron", color: NAVY, fontFace: f,
      valign: "middle", margin: 0, isTextBox: true });
    s.addText(use, { x: 10.3, y, w: 1.95, h: 0.55, fontSize: SIZE.BODY, color: MUTED, align: "right", valign: "middle",
      margin: 0, isTextBox: true });
  });
  card(s, 0.6, 4.85, 12.133, 1.9, "style_card");
  heading(s, "Style", 0.9, 5.0, 11.5, GOLDTXT);
  bullets(s, ["Round corners, gold frames and soft fades between screens", "The logo in the top-left corner of every screen",
    "All art drawn as SVG code by our team"], 0.9, 5.45, 11.5, 1.25);
  s.addNotes("Every screen uses the colours of our logo: night blue, gold, paper and red. Titles use Orbitron, text " +
    "and buttons use Chakra Petch, and code uses JetBrains Mono. All the art was drawn by our team as SVG code.");
}

// =====================================================================
// Sound effects (all 29, clickable) and music (4, clickable)
// =====================================================================
{
  const cover = "data:image/png;base64," + require("fs").readFileSync(IMG("speaker")).toString("base64");
  const fx = [
    ["Buttons and answers", [["click", "Click", "every button"], ["correct", "Correct", "a right answer or fix"],
      ["wrong", "Wrong", "a wrong answer or fix"], ["bug_out", "Bug out", "three correct in a row"],
      ["level_complete", "Level done", "the map after a level"]]],
    ["The timer", [["clock_tick", "Tick", "every second"], ["clock_tock", "Tock", "between the ticks"],
      ["tick", "Last seconds", "the last 5 seconds"], ["time_up", "Time up", "the time runs out"]]],
    ["Story and defeat", [["tension", "Tension", "the Professional scene"], ["hint_unlock", "Hints", "hints are unlocked"],
      ["step", "Footstep", "walking on the map"], ["hop", "Hop", "reaching the next stop"], ["defeat_scene", "Bell", "the defeat scene"],
      ["girl_cry", "She cries", "the defeat screens"], ["defeat", "Defeat", "game over and bad ending"]]],
    ["The Overlord battle", [["boss", "Boss Bug", "the Overlord appears"], ["overlord_laugh", "Laugh", "he talks to the Coder"],
      ["power_ball", "Power ball", "the ball charges"], ["ball_throw", "Throw", "the ball flies"], ["ball_hit", "Hit", "the white flash"],
      ["overlord_growl", "Growl", "he is injured"], ["battle_won", "Battle won", "he is beaten"]]],
    ["Rescue and victory", [["key_beep", "Key beep", "each passcode letter"], ["access_granted", "Access", "the passcode is accepted"],
      ["cell_open", "Cell opens", "the door opens"], ["eden_saved", "Eden saved", "she is free"], ["laugh", "Laugh", "they hug"],
      ["victory", "Victory", "the victory screen"]]],
  ];
  const s = content("", "Sound Effects: 29 Sounds Made by Our Script");
  card(s, 0.6, 1.4, 12.133, 5.35, "fx_card");
  const rowH = 0.95, y0 = 1.55, tw = 1.33;
  fx.forEach(([group, items], r) => {
    const y = y0 + r * rowH;
    if (r % 2 === 0) s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.75, y: y - 0.02, w: 11.833, h: rowH - 0.08,
      rectRadius: 0.06, fill: { color: BG }, line: { color: BG, width: 0 }, objectName: "fxrow" + r });
    s.addText(group, { x: 0.95, y, w: 2.2, h: rowH - 0.12, fontSize: SIZE.HEAD, bold: true, color: GOLDTXT,
      fontFace: THEME.headFontFace, valign: "middle", margin: 0, isTextBox: true });
    items.forEach(([file, name], i) => {
      const x = 3.25 + i * tw;
      s.addMedia({ type: "audio", path: path.join(SOUNDS, file + ".wav"), x, y: y + 0.17, w: 0.48, h: 0.48, cover });
      s.addText(name, { x: x + 0.53, y, w: tw - 0.58, h: rowH - 0.12, fontSize: SIZE.SMALL, bold: true, color: NAVY,
        valign: "middle", margin: 0, isTextBox: true });
    });
  });
  s.addText("Click a speaker icon during the slide show to hear the sound from the game.", { x: 0.95, y: 6.38, w: 11.5,
    h: 0.3, fontSize: SIZE.SMALL, color: MUTED, margin: 0, isTextBox: true });
  s.addNotes("All 29 sound effects were made by our own Python script, even the voices. " +
    fx.map(([g, items]) => g + ": " + items.map((t) => t[1] + " (" + t[2] + ")").join(", ")).join(". ") + ".");
}
{
  const cover = "data:image/png;base64," + require("fs").readFileSync(IMG("speaker")).toString("base64");
  const s = content("", "Music: It Grows with the Difficulty");
  card(s, 0.6, 1.4, 12.133, 5.35, "music_card");
  const rows = [["music_main", "Calm", "Menus, Beginner and Amateur"], ["music_professional", "Steady", "The Professional level"],
    ["music_legend", "Dark", "The Legend level, faster"], ["music_boss", "Drums", "The final challenge, the most intense"]];
  const y0 = 1.55, rh = 0.62;
  s.addText("Music", { x: 1.75, y: y0, w: 3.2, h: 0.4, fontSize: SIZE.HEAD, bold: true, color: GOLDTXT,
    fontFace: THEME.headFontFace, valign: "middle", margin: 0, isTextBox: true });
  s.addText("When it plays", { x: 5.2, y: y0, w: 7.0, h: 0.4, fontSize: SIZE.HEAD, bold: true, color: GOLDTXT,
    fontFace: THEME.headFontFace, valign: "middle", margin: 0, isTextBox: true });
  rows.forEach(([file, name, when], i) => {
    const y = y0 + 0.5 + i * rh;
    if (i % 2 === 0) s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y: y - 0.04, w: 11.733, h: rh - 0.04,
      rectRadius: 0.06, fill: { color: BG }, line: { color: BG, width: 0 }, objectName: "mrow" + i });
    s.addMedia({ type: "audio", path: path.join(SOUNDS, file + ".wav"), x: 1.0, y: y + 0.02, w: 0.5, h: 0.5, cover });
    s.addText(name, { x: 1.75, y, w: 3.3, h: rh - 0.08, fontSize: SIZE.BODY, bold: true, color: NAVY, valign: "middle", margin: 0, isTextBox: true });
    s.addText(when, { x: 5.2, y, w: 7.2, h: rh - 0.08, fontSize: SIZE.BODY, color: NAVY, valign: "middle", margin: 0, isTextBox: true });
  });
  bullets(s, ["The music fades to the next piece when a level begins", "It becomes quieter while the game is paused",
    "It stops on the ending screens"], 0.95, 4.75, 11.5, 1.5);
  s.addText("Click a speaker icon during the slide show to hear the music.", { x: 0.95, y: 6.38, w: 11.5, h: 0.3,
    fontSize: SIZE.SMALL, color: MUTED, margin: 0, isTextBox: true });
  s.addNotes("The music grows with the difficulty: calm for the menus, Beginner and Amateur, steadier for Professional, " +
    "darker and faster for Legend, and drums for the final challenge. All four pieces were made by our own script.");
}

section("System Design");
// =====================================================================
// 10. Use Case Diagram (simplified)
// =====================================================================
{
  const s = content("System Design", "Use Case Diagram");
  // system boundary
  const bx = 2.55, by = 1.35, bw = 12.733 - bx, bh = 5.45;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: bx, y: by, w: bw, h: bh, rectRadius: 0.1, fill: { color: WHITE },
    line: { color: NAVY, width: 1.25 }, shadow: shadow(), objectName: "system_boundary" });
  s.addText("The Last Cipher of Eden", { x: bx + 0.2, y: by + 0.1, w: 4, h: 0.3, fontSize: 12, bold: true,
    color: NAVY, margin: 0, isTextBox: true });
  // legend
  seg(s, 9.6, by + 0.25, 10.1, by + 0.25, { dash: true, color: NAVY, arrow: true, name: "legend_include" });
  label(s, 10.15, by + 0.14, "include", { color: NAVY, w: 0.7 });
  seg(s, 10.95, by + 0.25, 11.45, by + 0.25, { dash: true, color: GOLDTXT, arrow: true, name: "legend_extend" });
  label(s, 11.5, by + 0.14, "extend", { w: 0.7 });

  // actor
  img(s, "boy", 0.75, 3.0, 1.2, 1.75, { alt: "Player" });
  s.addText("Player", { x: 0.6, y: 4.8, w: 1.5, h: 0.35, align: "center", fontSize: 14, bold: true, color: NAVY,
    margin: 0, isTextBox: true });
  const ax = 2.0, ay = 3.9; // where the lines leave the actor

  const A = ["Start Adventure", "Answer Question", "Fix Final Program", "Pause Game", "View How to Play",
    "Resume Game", "Turn Sound On or Off", "Try Again", "Return to Main Menu", "Exit Game"];
  const aX = 3.35, aW = 2.85, aH = 0.4, aY0 = 1.85, aStep = 0.48;
  const aY = (i) => aY0 + i * aStep;
  A.forEach((t, i) => {
    seg(s, ax, ay, aX, aY(i) + aH / 2, { color: MUTED, width: 0.75, name: "assoc" + i });
  });
  A.forEach((t, i) => {
    s.addShape(pres.shapes.OVAL, { x: aX, y: aY(i), w: aW, h: aH, fill: { color: "EEF3FB" },
      line: { color: BLUE, width: 1 }, objectName: "uc_" + i });
    s.addText(t, { x: aX, y: aY(i), w: aW, h: aH, align: "center", valign: "middle", fontSize: 11, color: NAVY,
      margin: 0, isTextBox: true });
  });

  const B = ["Read Story and Briefing", "Choose Programming Language", "View Question Warning", "Receive Map Reward",
    "Use Hint", "Watch Story Scene", "Leave Adventure"];
  const bX = 8.6, bW = 3.6, bY0 = 1.95, bStep = 0.7;
  const bY = (i) => bY0 + i * bStep;
  // relations: [A index, B index, kind]  include: A -> B ; extend: B -> A
  const rel = [[0, 0, "inc"], [0, 1, "inc"], [1, 2, "inc"], [1, 3, "ext"], [1, 4, "ext"], [2, 4, "ext"],
    [2, 5, "inc"], [3, 6, "ext"]];
  rel.forEach(([a, b, k], i) => {
    const x1 = aX + aW, y1 = aY(a) + aH / 2, x2 = bX, y2 = bY(b) + aH / 2;
    if (k === "inc") seg(s, x1, y1, x2, y2, { dash: true, color: NAVY, arrow: true, name: "include" + i });
    else seg(s, x2, y2, x1, y1, { dash: true, color: GOLDTXT, arrow: true, name: "extend" + i });
  });
  B.forEach((t, i) => {
    s.addShape(pres.shapes.OVAL, { x: bX, y: bY(i), w: bW, h: aH, fill: { color: "EEF3FB" },
      line: { color: BLUE, width: 1 }, objectName: "uc_b" + i });
    s.addText(t, { x: bX, y: bY(i), w: bW, h: aH, align: "center", valign: "middle", fontSize: 11, color: NAVY,
      margin: 0, isTextBox: true });
  });
  s.addNotes("The player is the only actor and uses ten use cases directly. Start Adventure always includes the " +
    "briefing and the language choice; Answer Question always includes the warning card. Use Hint and Receive Map " +
    "Reward extend Answer Question only in some cases, Use Hint also extends Fix Final Program, and Leave Adventure " +
    "extends Pause Game. 17 use cases in total.");
}

// =====================================================================
// 11. Activity Diagram (simplified)
// =====================================================================
{
  const s = content("System Design", "Activity Diagram: The Whole Game");
  card(s, 0.6, 1.35, 12.133, 5.45, "activity_card");
  // row 1: setup
  const r1 = 1.85, bh = 0.5;
  s.addShape(pres.shapes.OVAL, { x: 0.95, y: r1 - 0.15, w: 0.3, h: 0.3, fill: { color: NAVY }, line: { color: NAVY, width: 0 },
    objectName: "start_node" });
  const row1 = [["Main menu", 2.45], ["Briefing", 4.45], ["Choose 1 of 9 languages", 6.65], ["Bugs = 0, level = Beginner", 9.25]];
  seg(s, 1.25, r1, 2.45 - 0.75, r1, { arrow: true });
  row1.forEach(([t, cx], i) => {
    const w = i >= 2 ? 2.0 : 1.5;
    box(s, cx, r1, w, bh, t);
    if (i < row1.length - 1) {
      const nw = (i + 1) >= 2 ? 2.0 : 1.5;
      seg(s, cx + w / 2, r1, row1[i + 1][1] - nw / 2, r1, { arrow: true });
    }
  });

  // row 2: one level
  const r2 = 3.55;
  const X = { draw: 1.75, ask: 3.75, correct: 5.55, streak: 7.3, more: 9.05, map: 10.6, legend: 11.95 };
  box(s, X.draw, r2, 1.6, 0.62, "Draw this level's questions at random");
  box(s, X.ask, r2, 1.65, 0.62, "Warning card, question and timer");
  diamond(s, X.correct, r2, "Correct?");
  box(s, X.streak, r2, 1.6, 0.62, "Streak + 1 (3 in a row: −1 Bug)");
  diamond(s, X.more, r2, "More questions?", 1.25, 0.85);
  box(s, X.map, r2, 1.2, 0.62, "Treasure Map");
  diamond(s, X.legend, r2, "Legend done?", 1.15, 0.85);
  // row 1 -> draw
  poly(s, [[9.25, r1 + bh / 2], [9.25, 2.45], [X.draw, 2.45], [X.draw, r2 - 0.31]]);
  seg(s, X.draw + 0.8, r2, X.ask - 0.825, r2, { arrow: true });
  seg(s, X.ask + 0.825, r2, X.correct - 0.575, r2, { arrow: true });
  seg(s, X.correct + 0.575, r2, X.streak - 0.8, r2, { arrow: true });
  label(s, X.correct + 0.6, r2 - 0.25, "Yes");
  seg(s, X.streak + 0.8, r2, X.more - 0.625, r2, { arrow: true });
  seg(s, X.more + 0.625, r2, X.map - 0.6, r2, { arrow: true });
  label(s, X.more + 0.65, r2 - 0.25, "No");
  seg(s, X.map + 0.6, r2, X.legend - 0.575, r2, { arrow: true });
  // more questions? yes -> back to ask
  poly(s, [[X.more, r2 - 0.425], [X.more, 2.85], [X.ask, 2.85], [X.ask, r2 - 0.31]]);
  label(s, X.more + 0.08, 2.9, "Yes");
  // legend? no -> next level -> draw
  poly(s, [[X.legend, r2 - 0.425], [X.legend, 2.65], [X.draw + 0.3, 2.65], [X.draw + 0.3, r2 - 0.31]]);
  label(s, X.legend + 0.08, 2.75, "No");
  s.addText("next level", { x: 10.4, y: 2.42, w: 1.1, h: 0.22, fontSize: 10, color: MUTED, align: "center", margin: 0, isTextBox: true });

  // wrong branch
  const r2b = 4.65;
  box(s, X.correct, r2b, 1.4, 0.5, "+1 Bug", { fill: "FBE9EB", line: RED, color: RED, bold: true });
  seg(s, X.correct, r2 + 0.4, X.correct, r2b - 0.25, { arrow: true });
  label(s, X.correct + 0.08, r2 + 0.42, "No");
  diamond(s, X.more, r2b, "5 Bugs?", 1.15, 0.75);
  seg(s, X.correct + 0.7, r2b, X.more - 0.575, r2b, { arrow: true });
  seg(s, X.more, r2b - 0.375, X.more, r2 + 0.425, { arrow: true });
  label(s, X.more + 0.08, r2b - 0.6, "No");
  box(s, X.legend - 0.15, r2b, 1.3, 0.5, "Game over", { fill: RED, line: RED, color: WHITE, bold: true });
  seg(s, X.more + 0.575, r2b, X.legend - 0.8, r2b, { arrow: true });
  label(s, X.more + 0.62, r2b - 0.25, "Yes");

  // row 3: final challenge (right to left)
  const r3 = 5.95;
  poly(s, [[X.legend + 0.575, r2], [12.55, r2], [12.55, r3], [11.55, r3]]);
  label(s, 12.1, r2 + 0.55, "Yes", { align: "right", w: 0.4 });
  box(s, 10.75, r3, 1.6, 0.55, "The Overlord in the dark");
  seg(s, 9.95, r3, 9.0, r3, { arrow: true });
  box(s, 8.0, r3, 2.0, 0.55, "Fix the program (3 mistakes allowed)");
  seg(s, 7.0, r3, 6.3, r3, { arrow: true });
  diamond(s, 5.7, r3, "Result?", 1.15, 0.75);
  box(s, 3.3, r3 - 0.42, 2.2, 0.36, "Victory: the cell opens", { fill: "E6F2EA", line: GREEN, color: GREEN, bold: true, size: 10 });
  box(s, 3.3, r3, 2.2, 0.36, "Bad ending: 4th wrong fix", { fill: "FBE9EB", line: RED, color: RED, bold: true, size: 10 });
  box(s, 3.3, r3 + 0.42, 2.2, 0.36, "Game over: 5 Bugs", { fill: "FBE9EB", line: RED, color: RED, bold: true, size: 10 });
  poly(s, [[5.125, r3], [4.75, r3], [4.75, r3 - 0.42], [4.4, r3 - 0.42]]);
  seg(s, 4.75, r3, 4.4, r3, { arrow: true });
  poly(s, [[4.75, r3], [4.75, r3 + 0.42], [4.4, r3 + 0.42]]);
  box(s, 1.25, r3, 1.1, 0.5, "Main Menu or Try Again", { size: 10 });
  seg(s, 2.2, r3, 1.8, r3, { arrow: true });
  s.addNotes("The activity diagram shows the whole game. Setup: menu, briefing, language. Then each level draws its " +
    "questions; a wrong answer adds a Bug and five Bugs mean game over; three right answers in a row remove a Bug. " +
    "After each level the Treasure Map appears. After the Legend level the Overlord gives the final program, which ends " +
    "in victory, the bad ending or game over. Every ending offers Main Menu or Try Again.");
}

// =====================================================================
// 12. Sequence Diagram: Answer a Question (simplified)
// =====================================================================
{
  const s = content("System Design", "Sequence Diagram: Answering a Question");
  card(s, 0.6, 1.35, 12.133, 5.45, "sequence_card");
  const names = ["Player", "QuestionUI", "GameManager", "GameSession", "BugCell"];
  const X = names.map((_, i) => 1.75 + i * 2.45);
  const hy = 1.55, hh = 0.48, top = hy + hh, bottom = 6.6;
  names.forEach((n, i) => {
    seg(s, X[i], top, X[i], bottom, { dash: true, color: "B8B2A2", width: 1, name: "lifeline" + i });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X[i] - 0.9, y: hy, w: 1.8, h: hh, rectRadius: 0.08,
      fill: { color: i === 0 ? GOLD : NAVY }, line: { color: i === 0 ? GOLD : NAVY, width: 0 }, objectName: "head_" + n });
    s.addText(n, { x: X[i] - 0.9, y: hy, w: 1.8, h: hh, align: "center", valign: "middle", fontSize: 13, bold: true,
      color: i === 0 ? NAVY : GOLD, margin: 0, isTextBox: true });
  });
  // [from, to, text, return?]
  const msgs = [
    [0, 1, "Ready (after the warning card)"],
    [1, 2, "BeginQuestion()"],
    [2, 3, "BeginQuestion(): the timer starts"],
    [1, 0, "Question, code and 4 answers", true],
    [0, 1, "Choose an answer"],
    [1, 2, "SubmitAnswer(choice)"],
    [2, 3, "SubmitAnswer(choice)"],
    [3, 4, "AddBug() or AddCorrect()"],
    [3, 2, "AnswerResult", true],
    [2, 1, "AnswerResolved(result)", true],
    [1, 0, "Result, explanation, reaction", true],
  ];
  const y0 = 2.5, step = 0.38;
  msgs.forEach(([a, b, t, ret], i) => {
    const y = y0 + i * step;
    seg(s, X[a], y, X[b], y, { arrow: true, dash: !!ret, color: ret ? GOLDTXT : NAVY, width: 1.25, name: "msg" + i });
    const lx = Math.min(X[a], X[b]), lw = Math.abs(X[b] - X[a]);
    s.addText(t, { x: lx + 0.05, y: y - 0.25, w: lw - 0.1, h: 0.22, align: "center", fontSize: 11,
      color: ret ? GOLDTXT : NAVY, margin: 0, isTextBox: true });
  });
  // legend
  seg(s, 7.0, 6.55, 7.4, 6.55, { arrow: true, color: NAVY, name: "leg_call" });
  label(s, 7.5, 6.44, "call", { color: NAVY, w: 0.4 });
  seg(s, 7.95, 6.55, 8.35, 6.55, { arrow: true, dash: true, color: GOLDTXT, name: "leg_return" });
  label(s, 8.45, 6.44, "reply", { w: 0.5 });
  s.addNotes("This is the core loop of the game. The screen never changes the rules itself: QuestionUI passes the " +
    "player's choice to the GameManager, which asks the GameSession to check it. The GameSession updates the BugCell " +
    "and sends back an AnswerResult, and the GameManager tells the screens with the AnswerResolved event. The design " +
    "file also has sequence diagrams for starting an adventure, the final challenge and pausing.");
}

// =====================================================================
// 13. Class Design: three layers
// =====================================================================
{
  const s = content("System Design", "Class Design: Three Layers, One Job Each");
  const cols = [
    ["Screens", "Assets/Scripts/UI", ["UIManager", "QuestionUI", "FinalUI", "StoryUI", "BriefingScene", "ReactionUI",
      "MapWalker", "PauseUI", "GameText"], "Shows everything and passes the player's clicks on", 2],
    ["Game manager", "Assets/Scripts/Game", ["GameManager", "QuestionLoader", "AudioManager"],
      "Connects the rules to Unity: loads a language, runs the timer, raises events, plays sound", 1],
    ["Game rules", "Assets/Scripts/Core", ["GameRules", "GameSession", "BugCell", "CountdownTimer", "QuestionBank",
      "FinalChallenge", "Question"], "Plain C# with no Unity code, so it can be tested alone", 2],
  ];
  const y = 1.4, h = 3.65, gap = 0.75;
  const ws = [4.2, 2.8, 3.633];
  let x = 0.6;
  const xs = [];
  cols.forEach(([head, folder, classes, job, nc], i) => {
    const w = ws[i];
    xs.push([x, w]);
    card(s, x, y, w, h, "layer" + i, i === 1 ? NAVY : WHITE);
    const tc = i === 1 ? GOLD : NAVY, sc = i === 1 ? "C9CCD8" : MUTED;
    s.addText(head, { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: 0.4, fontSize: 18, bold: true, color: tc,
      fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
    s.addText(folder, { x: x + 0.25, y: y + 0.6, w: w - 0.5, h: 0.28, fontSize: 11, color: sc, fontFace: "JetBrains Mono",
      margin: 0, isTextBox: true });
    const cw = (w - 0.5 - (nc - 1) * 0.15) / nc;
    classes.forEach((c, k) => {
      const cx = x + 0.25 + (k % nc) * (cw + 0.15), cy = y + 1.05 + Math.floor(k / nc) * 0.42;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y: cy, w: cw, h: 0.34, rectRadius: 0.06,
        fill: { color: i === 1 ? BLUE : "EEF3FB" }, line: { color: i === 1 ? BLUE : "EEF3FB", width: 0 }, objectName: "cls_" + c });
      s.addText(c, { x: cx, y: cy, w: cw, h: 0.34, align: "center", valign: "middle", fontSize: 11,
        color: i === 1 ? WHITE : NAVY, fontFace: "JetBrains Mono", margin: 0, isTextBox: true });
    });
    s.addText(job, { x: x + 0.25, y: y + h - 0.95, w: w - 0.5, h: 0.8, fontSize: 12, color: i === 1 ? WHITE : NAVY,
      valign: "bottom", margin: 0, isTextBox: true });
    x += w + gap;
  });
  // arrows between the layers
  const [ux, uw] = xs[0], [gx, gw] = xs[1], [cx2] = xs[2];
  seg(s, ux + uw + 0.08, 2.55, gx - 0.08, 2.55, { arrow: true, color: NAVY, width: 1.5, name: "clicks" });
  label(s, ux + uw, 2.25, "clicks", { color: NAVY, w: gap, align: "center" });
  seg(s, gx - 0.08, 3.45, ux + uw + 0.08, 3.45, { arrow: true, color: GOLDTXT, width: 1.5, name: "events" });
  label(s, ux + uw, 3.5, "events", { w: gap, align: "center" });
  seg(s, gx + gw + 0.08, 3.0, cx2 - 0.08, 3.0, { arrow: true, color: NAVY, width: 1.5, name: "runs" });
  label(s, gx + gw, 2.7, "runs", { color: NAVY, w: gap, align: "center" });

  // three design rules
  const rules = [["One place for the numbers", "GameRules.cs holds every rule value: 5 Bugs, 3 in a row, the time limits"],
    ["One place for the words", "GameText.cs holds every line the player reads, all in formal English"],
    ["The scene is built by code", "EdenSceneBuilder.cs creates every screen, so the layout stays consistent"]];
  const ry = 5.3, rw = (12.133 - 2 * 0.3) / 3, rh = 1.45;
  rules.forEach(([head, body], i) => {
    const rx = 0.6 + i * (rw + 0.3);
    card(s, rx, ry, rw, rh, "design_rule" + i);
    numberDot(s, i + 1, rx + 0.25, ry + 0.25);
    s.addText(head, { x: rx + 0.8, y: ry + 0.15, w: rw - 1.0, h: 0.65, fontSize: 15, bold: true, color: NAVY,
      fontFace: THEME.headFontFace, valign: "middle", margin: 0, isTextBox: true });
    s.addText(body, { x: rx + 0.25, y: ry + 0.85, w: rw - 0.5, h: 0.55, fontSize: 12, color: MUTED, valign: "top",
      margin: 0, isTextBox: true });
  });
  s.addNotes("The code has 26 C# scripts in three layers. The game rules are plain C# with no Unity code, so a small " +
    "rules test checks them without opening Unity. The GameManager runs the rules and raises events; the screens " +
    "listen to those events and send the player's clicks back. Every number is in GameRules.cs and every word in " +
    "GameText.cs. The full class diagrams are in Eden_Design_Diagrams.md.");
}

// =====================================================================
// 14. Question Bank
// =====================================================================
{
  const s = content("System Design", "The Question Bank: 495 Questions, All Checked");
  // pipeline
  const py = 1.4, ph = 1.6;
  card(s, 0.6, py, 12.133, ph, "pipeline", NAVY);
  const steps = [["Write", "A Python script for each language"], ["Check", "Run every answer with the real compiler"],
    ["Save", "The JSON file, only if every check passes"], ["Play", "QuestionBank shuffles each level and draws 12, 10, 8 or 5"]];
  const sg = 0.45, sw = (12.133 - 0.5 - 3 * sg) / 4;
  steps.forEach(([head, body], i) => {
    const x = 0.85 + i * (sw + sg);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: py + 0.25, w: sw, h: ph - 0.5, rectRadius: 0.08,
      fill: { color: BLUE }, line: { color: BLUE, width: 0 }, objectName: "pipe" + i });
    s.addText(head, { x: x + 0.15, y: py + 0.35, w: sw - 0.3, h: 0.38, fontSize: 16, bold: true, color: GOLD,
      align: "center", fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
    s.addText(body, { x: x + 0.15, y: py + 0.75, w: sw - 0.3, h: 0.55, fontSize: i % 2 === 0 && i < 3 ? 11 : 12, color: WHITE, align: "center",
      valign: "top", margin: 0, isTextBox: true });
    if (i < 3) s.addText("→", { x: x + sw, y: py + 0.55, w: sg, h: 0.4, align: "center", fontSize: 20, color: GOLD,
      margin: 0, isTextBox: true });
  });

  // languages grid
  const langs = [["Python", "Python"], ["Java", "javac (JDK 25)"], ["C#", ".NET 11 compiler"], ["JavaScript", "Node.js"],
    ["TypeScript", "tsc (strict) and Node.js"], ["C++", "g++ (C++20)"], ["Rust", "rustc (edition 2021)"],
    ["SQL", "SQLite"], ["PHP", "PHP 8.5"]];
  const gy = 3.3, gx = 0.6, tw = (7.4 - 2 * 0.2) / 3, th = 1.0;
  langs.forEach(([n, chk], i) => {
    const x = gx + (i % 3) * (tw + 0.2), y = gy + Math.floor(i / 3) * (th + 0.2);
    card(s, x, y, tw, th, "lang_" + n);
    s.addText(n, { x: x + 0.2, y: y + 0.15, w: tw - 0.4, h: 0.38, fontSize: 16, bold: true, color: NAVY,
      fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
    s.addText("55 questions, checked with " + chk, { x: x + 0.2, y: y + 0.52, w: tw - 0.4, h: 0.4, fontSize: 11,
      color: MUTED, valign: "top", margin: 0, isTextBox: true });
  });

  // what the checker tests
  const cx = 8.3, cw = 12.733 - cx;
  card(s, cx, gy, cw, 3.4, "checks_card");
  s.addText("What the checker tests", { x: cx + 0.3, y: gy + 0.2, w: cw - 0.6, h: 0.4, fontSize: 16, bold: true,
    color: NAVY, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addText([
    { text: "\"What does this print?\" code really prints the marked answer", options: { bullet: true, breakLine: true } },
    { text: "\"Does not compile\" code really fails", options: { bullet: true, breakLine: true } },
    { text: "The fixed final program prints the passcode; no single wrong fix does", options: { bullet: true, breakLine: true } },
    { text: "4 different answers, an explanation, and hints from Professional up", options: { bullet: true, breakLine: true } },
    { text: "Every snippet fits the code box on screen", options: { bullet: true } },
  ], { x: cx + 0.3, y: gy + 0.7, w: cw - 0.55, h: 2.55, fontSize: 12, color: NAVY, valign: "top", margin: 0,
    paraSpaceAfter: 5, isTextBox: true });
  s.addNotes("The questions are data, not code. For each of the nine languages a Python script lists the 55 questions " +
    "and the final program, runs every code answer with the real compiler or runtime, and writes the JSON file only " +
    "when every check passes. In the game, QuestionLoader reads the file and QuestionBank draws a new random mix for " +
    "each level.");
}

section("Summary");
// =====================================================================
// Summary and Thank You
// =====================================================================
{
  const s = content("", "Summary");
  card(s, 0.6, 1.4, 7.3, 5.35, "summary_card");
  heading(s, "What we built", 0.95, 1.6, 6.7, GOLDTXT);
  const built = ["A complete adventure quiz game in 9 languages", "495 questions, every answer checked",
    "4 characters, story scenes and 33 sounds", "Tested on other computers and with students"];
  s.addText(built.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < built.length - 1 } })),
    { x: 0.95, y: 2.3, w: 6.7, h: 4.1, fontSize: SIZE.BODY, color: NAVY, valign: "top", margin: 0, paraSpaceAfter: 30,
      isTextBox: true });
  card(s, 8.2, 1.4, 4.533, 5.35, "thanks_card", NAVY);
  img(s, "hug", 8.6, 1.6, 3.733, 2.9, { alt: "The Coder and the Girl of Eden" });
  s.addText("Thank you", { x: 8.4, y: 4.7, w: 4.133, h: 0.8, align: "center", fontSize: SIZE.STAT, bold: true, color: GOLD,
    fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addText("Any questions?", { x: 8.4, y: 5.6, w: 4.133, h: 0.5, align: "center", fontSize: SIZE.BODY, color: WHITE,
    margin: 0, isTextBox: true });
  s.addNotes("To sum up: the game is complete in nine languages, with 495 checked questions, four characters, story " +
    "scenes and 33 sounds, and it has been tested on other computers and with students. Thank you for your attention; we are happy to answer your questions.");
}
(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
})();
