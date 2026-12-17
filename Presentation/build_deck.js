// Builds The Last Cipher of Eden design presentation (.pptx), 26 slides: intro, characters, game design,
// screens grouped by stage, sounds you can play, system design and summary.
//
// Design system (the same on every slide):
//   - white slides; header = small section label, title (28 pt), thin rule with a short gold accent
//   - one card style: white, thin grey border, small round corners; light grey for inner panels
//   - dark navy only where it means something: the code, the screenshots, the title and closing panels
//   - one font (Calibri): title 28, card headings 18, body 15-16, captions 13-15, small labels 11-12
//   - content always inside the same area: x 0.6 to 12.733, y 1.55 to 6.7
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("./apply_theme.js");

// Usage (inside this Presentation folder):  node build_deck.js [output.pptx]
// Default output: The_Last_Cipher_of_Eden_Design.pptx in the DTI413 Project folder.
// After building, run embed_fonts.ps1 so the game fonts (shown on "The Look") travel with the file.
const OUT = process.argv[2] || path.join(__dirname, "..", "The_Last_Cipher_of_Eden_Design.pptx");
const IMG = (n) => path.join(__dirname, "img", n + ".png");
const sizeOf = require("./img/sizes.json");
const SHOTS = path.join(__dirname, "..", "TheLastCipherOfEden", "Screenshots");
const SOUNDS = path.join(__dirname, "..", "TheLastCipherOfEden", "Assets", "Resources", "Sounds");

// ---------- colours ----------
const NAVY = "14182B";    // text and dark panels
const BLUE = "2E3763";    // subtitles
const SLATE = "5B6275";   // secondary text
const GOLD = "C9A24B";    // accents
const GOLDDK = "8A6A22";  // gold text on white
const RED = "C23B4E";     // danger text and fills
const REDBG = "FBECEE";
const GREEN = "3C8D5A";
const GREENBG = "E8F3EC";
const LIGHT = "F3F4F7";   // inner panels, table stripes
const LINE = "DCE0E8";    // card borders, rules
const WHITE = "FFFFFF";
const FONT = "Calibri";
const MONO = "JetBrains Mono";

const THEME = {
  name: "Eden Professional",
  headFontFace: FONT,
  bodyFontFace: FONT,
  colors: {
    dk1: NAVY, lt1: WHITE, dk2: BLUE, lt2: LIGHT,
    accent1: GOLD, accent2: "D1495B", accent3: BLUE,
    accent4: GOLDDK, accent5: "3A2D52", accent6: SLATE,
    hlink: BLUE, folHlink: "3A2D52",
  },
};

// ---------- the grid ----------
const X0 = 0.6, XW = 12.133, X1 = X0 + XW;   // content left, width, right
const Y0 = 1.55, Y1 = 6.7, YH = Y1 - Y0;      // content top, bottom, height
const GAP = 0.25;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.title = "The Last Cipher of Eden - Game and System Design";
pres.author = "Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant";
pres.subject = "DTI413 Innovation Project";
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };

pres.defineSlideMaster({ title: "EDEN_TITLE", background: { color: WHITE }, objects: [] });
pres.defineSlideMaster({
  title: "EDEN_CONTENT",
  background: { color: WHITE },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: X0, y: 0.52, w: 10.9, h: 0.62,
        fontFace: FONT, fontSize: 28, bold: true, color: NAVY, valign: "middle", align: "left", margin: 0 },
      text: "Slide title" } },
    // the header rule: a thin grey line with a short gold accent at its start
    { line: { x: X0, y: 1.27, w: XW, h: 0, line: { color: LINE, width: 1 } } },
    { rect: { x: X0, y: 1.25, w: 0.9, h: 0.045, fill: { color: GOLD }, line: { color: GOLD, width: 0 } } },
    { image: { x: 12.28, y: 0.55, w: 0.45, h: 0.45, path: IMG("eden_logo") } },
    { line: { x: X0, y: 6.93, w: XW, h: 0, line: { color: LINE, width: 0.75 } } },
    { text: { text: "The Last Cipher of Eden  |  Game and System Design",
      options: { x: X0, y: 7.0, w: 8, h: 0.28, fontFace: FONT, fontSize: 10, color: SLATE, margin: 0, valign: "top" } } },
  ],
  slideNumber: { x: 12.133, y: 7.0, w: 0.6, h: 0.28, fontFace: FONT, fontSize: 10, color: SLATE, align: "right", margin: 0 },
});

// ---------- helpers ----------
let SECTION = "Introduction";
function section(name) { SECTION = name; pres.addSection({ title: name }); }
function content(_, title) {
  const s = pres.addSlide({ masterName: "EDEN_CONTENT", sectionTitle: SECTION });
  s.addText(SECTION.toUpperCase(), { x: X0, y: 0.28, w: 8, h: 0.24, fontFace: FONT, fontSize: 11, bold: true,
    color: GOLDDK, charSpacing: 2, margin: 0, valign: "middle", isTextBox: true });
  s.addText(title, { placeholder: "title" });
  return s;
}
function text(slide, t, x, y, w, h, o = {}) {
  slide.addText(t, Object.assign({ x, y, w, h, fontFace: FONT, fontSize: 15, color: NAVY, margin: 0,
    valign: "top", isTextBox: true }, o));
}
function img(slide, name, x, y, w, h, opts = {}) {
  // fit inside the box, keep the aspect ratio, centre (or bottom-align)
  const [pw, ph] = sizeOf[name];
  const r = Math.min(w / pw, h / ph);
  const iw = pw * r, ih = ph * r;
  const ix = x + (w - iw) / 2;
  const iy = opts.bottom ? y + h - ih : y + (h - ih) / 2;
  slide.addImage({ path: IMG(name), x: ix, y: iy, w: iw, h: ih, altText: opts.alt || name, objectName: "pic_" + name });
}
// the one card style
function card(slide, x, y, w, h, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06,
    fill: { color: WHITE }, line: { color: LINE, width: 1 }, objectName: name });
}
// an inner panel (light grey, no border)
function panel(slide, x, y, w, h, name, color) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.05,
    fill: { color: color || LIGHT }, line: { color: color || LIGHT, width: 0 }, objectName: name });
}
// a dark panel
function dark(slide, x, y, w, h, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06,
    fill: { color: NAVY }, line: { color: NAVY, width: 0 }, objectName: name });
}
// a card heading with a short gold underline
function head(slide, t, x, y, w, o = {}) {
  text(slide, t, x, y, w, 0.4, Object.assign({ fontSize: 18, bold: true, valign: "middle" }, o));
  slide.addShape(pres.shapes.RECTANGLE, { x, y: y + 0.44, w: 0.45, h: 0.035, fill: { color: GOLD },
    line: { color: GOLD, width: 0 }, objectName: "head_rule" });
}
function bullets(slide, items, x, y, w, h, o = {}) {
  slide.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: i < items.length - 1 } })),
    Object.assign({ x, y, w, h, fontFace: FONT, fontSize: 16, color: NAVY, valign: "top", margin: 0,
      paraSpaceAfter: 8, isTextBox: true }, o));
}
function numberDot(slide, n, x, y, d = 0.4) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: NAVY }, line: { color: NAVY, width: 0 }, objectName: "dot" + n });
  text(slide, String(n), x, y, d, d, { align: "center", valign: "middle", fontSize: 14, bold: true, color: WHITE });
}
// a right-pointing chevron between steps
function chevron(slide, cx, cy, name) {
  slide.addShape(pres.shapes.CHEVRON, { x: cx - 0.09, y: cy - 0.12, w: 0.18, h: 0.24, fill: { color: GOLD },
    line: { color: GOLD, width: 0 }, objectName: name || "chevron" });
}

section("Introduction");
// =====================================================================
// 1. Title
// =====================================================================
{
  const s = pres.addSlide({ masterName: "EDEN_TITLE", sectionTitle: SECTION });
  // the game logo in the top-right corner, in the same place as on every other slide
  s.addImage({ path: IMG("eden_logo"), x: 12.28, y: 0.55, w: 0.45, h: 0.45, altText: "The Cipher Wheel logo",
    objectName: "pic_eden_logo" });
  // a thin gold line along the bottom edge
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 7.44, w: 13.333, h: 0.06, fill: { color: GOLD },
    line: { color: GOLD, width: 0 }, objectName: "title_bottom_rule" });

  // the title block
  text(s, "DTI413 INNOVATION PROJECT", 0.8, 1.2, 6.8, 0.35, { fontSize: 13, bold: true, color: GOLDDK, charSpacing: 4,
    valign: "middle" });
  s.addText([{ text: "The Last Cipher", options: { breakLine: true } }, { text: "of Eden" }],
    { x: 0.8, y: 1.65, w: 7.0, h: 1.9, fontFace: FONT, fontSize: 52, bold: true, color: NAVY, valign: "top", margin: 0,
      lineSpacingMultiple: 0.9, isTextBox: true });
  text(s, "Game and System Design", 0.8, 3.35, 6.8, 0.55, { fontSize: 26, color: BLUE, valign: "middle" });
  text(s, "A programming-language adventure quiz game for Windows, made with Unity 6 and C#",
    0.8, 3.95, 6.6, 0.7, { fontSize: 16, color: SLATE });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.8, y: 4.85, w: 0.9, h: 0.05, fill: { color: GOLD },
    line: { color: GOLD, width: 0 }, objectName: "title_rule" });
  // the team, with student IDs
  text(s, "PROJECT TEAM", 0.8, 5.1, 3.0, 0.28, { fontSize: 11, bold: true, color: GOLDDK, charSpacing: 2, valign: "middle" });
  [["Paing Htoo Kyaw", "24-07024-04711"], ["Kaung Htoo Tint", "24-07024-04707"], ["Htin Lin Aung", "24-07024-04612"],
   ["Linn Thant", "24-07024-03222"]].forEach(([name, id], i) => {
    const y = 5.45 + i * 0.32;
    text(s, name, 0.8, y, 2.4, 0.3, { fontSize: 15, valign: "middle" });
    text(s, "ID " + id, 3.25, y, 2.4, 0.3, { fontSize: 13, color: SLATE, valign: "middle" });
  });

  // right: the project at a glance
  const gx = 7.55, gy = 1.2, gw = 13.333 - 0.6 - gx, gh = 5.85;
  card(s, gx, gy, gw, gh, "glance_card");
  head(s, "Project at a glance", gx + 0.35, gy + 0.3, gw - 0.7);
  const facts = [
    ["Project advisor", "Ajarn Somchai Thangsathityangkul"],
    ["Program", "Digital Technology Innovation"],
    ["Faculty", "Faculty of Science and Technology"],
    ["University", "Kasem Bundit University"],
    ["Academic year", "2026"],
    ["Built with", "Unity 6 and C#; all art and sound made by our team"],
    ["Platforms", "Windows (offline) and Android"],
    ["Content", "9 programming languages, 4 levels, 495 questions"],
  ];
  const fy0 = gy + 1.0, fh = 0.58, lx = gx + 0.35, lw = 1.55, vx = lx + lw + 0.15, vw = gx + gw - 0.35 - vx;
  facts.forEach(([k, v], i) => {
    const y = fy0 + i * fh;
    if (i > 0) s.addShape(pres.shapes.LINE, { x: lx, y, w: gw - 0.7, h: 0, line: { color: LINE, width: 0.75 },
      objectName: "glance_rule" + i });
    text(s, k, lx, y, lw, fh, { fontSize: 12, bold: true, color: SLATE, valign: "middle" });
    text(s, v, vx, y, vw, fh, { fontSize: 14, valign: "middle" });
  });
  s.addNotes("Introduce the team and the project: The Last Cipher of Eden, an adventure quiz game that teaches " +
    "programming languages. This presentation covers the game design first, then the system design.");
}

// =====================================================================
// About the Game (the game, why we made it, key numbers)
// =====================================================================
{
  const s = content("", "About the Game");
  // three cards: the game, why we made it, and how we tested it before publishing
  const cw = (XW - 2 * GAP) / 3, ch = 3.35;
  [["The game", ["A single-player 2D adventure quiz for Windows, played offline",
      "Rescue the Girl of Eden by answering programming questions",
      "Built with Unity 6 and C#; all art and sound made by our team"]],
   ["Why we made it", ["Learning to program can feel dull and discouraging",
      "A story with a clear goal keeps players motivated",
      "Every answer matters: a mistake puts a Bug in her cell"]],
   ["How we tested it", ["Every sound played and checked in Unity with a sound checklist",
      "A rules test and the real compilers check all 495 questions",
      "Every screen and ending played through with test checklists",
      "Builds tested on other computers, on Android and with students"]]].forEach(([h, items], i) => {
    const x = X0 + i * (cw + GAP);
    card(s, x, Y0, cw, ch, ["card_game", "card_why", "card_tested"][i]);
    head(s, h, x + 0.3, Y0 + 0.3, cw - 0.6);
    bullets(s, items, x + 0.3, Y0 + 0.95, cw - 0.55, ch - 1.05, { fontSize: 14, paraSpaceAfter: 6 });
  });
  const stats = [["9", "programming languages"], ["4", "levels, Beginner to Legend"],
    ["495", "questions, 55 per language"], ["9", "final programs to fix"]];
  const sy = Y0 + ch + GAP, sh = Y1 - sy, sw = (XW - 3 * GAP) / 4;
  stats.forEach(([n, label], i) => {
    const x = X0 + i * (sw + GAP);
    card(s, x, sy, sw, sh, "stat" + i);
    text(s, n, x, sy + 0.1, sw, 0.7, { align: "center", valign: "middle", fontSize: 40, bold: true });
    s.addShape(pres.shapes.RECTANGLE, { x: x + sw / 2 - 0.25, y: sy + 0.86, w: 0.5, h: 0.04, fill: { color: GOLD },
      line: { color: GOLD, width: 0 }, objectName: "stat_rule" + i });
    text(s, label, x + 0.2, sy + 0.97, sw - 0.4, 0.45, { align: "center", valign: "middle", fontSize: 15, color: SLATE });
  });
  s.addNotes("The Last Cipher of Eden is a single-player, offline adventure quiz game for Windows. The player rescues " +
    "the Girl of Eden by answering programming questions in one of nine languages. Learning to program can feel dull, " +
    "so we placed every question inside a story with a clear goal. The game has 9 languages, 4 levels, 495 questions " +
    "and 9 final programs. Before publishing, we tested every part: every sound was played and checked in Unity, a " +
    "rules test and the real compilers checked all the questions, every screen and ending was played through with " +
    "test checklists, and the builds were tested on other computers, on Android and with students.");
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
  const w = (XW - 3 * GAP) / 4;
  beats.forEach(([pic, h, body], i) => {
    const x = X0 + i * (w + GAP);
    card(s, x, Y0, w, YH, "beat" + (i + 1));
    panel(s, x + 0.15, Y0 + 0.15, w - 0.3, 2.55, "beat_pic" + (i + 1));
    img(s, pic, x + 0.35, Y0 + 0.3, w - 0.7, 2.25, { alt: h });
    numberDot(s, i + 1, x + 0.3, Y0 + 2.95);
    text(s, h, x + 0.85, Y0 + 2.85, w - 1.1, 0.6, { fontSize: 17, bold: true, valign: "middle" });
    text(s, body, x + 0.3, Y0 + 3.65, w - 0.6, 1.35, { fontSize: 15, color: SLATE });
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
    const hw = (XW - GAP) / 2;
    pair.forEach((c, j) => {
      const x = X0 + j * (hw + GAP);
      card(s, x, Y0, hw, YH, "char_" + c.pic);
      head(s, c.name, x + 0.35, Y0 + 0.3, hw - 0.7);
      img(s, c.pic, x + 0.3, Y0 + 0.95, 1.9, 2.45, { alt: c.name });
      bullets(s, c.points, x + 2.45, Y0 + 1.05, hw - 2.8, 2.4);
      // the versions strip
      const vy = Y0 + 3.6, vh = YH - 3.6 - 0.2;
      panel(s, x + 0.2, vy, hw - 0.4, vh, "versions");
      const n = c.versions.length, vw = Math.min(1.15, (hw - 0.6) / n), vx0 = x + (hw - n * vw) / 2;
      c.versions.forEach(([pic, lab], i) => {
        const vx = vx0 + i * vw;
        // the web is drawn light for the game's dark screens, so it sits on a small navy tile
        if (pic === "web") dark(s, vx + 0.1, vy + 0.1, vw - 0.2, 0.85, "web_tile");
        img(s, pic, vx + 0.06, vy + 0.1, vw - 0.12, 0.85, { alt: c.name + ", " + lab });
        text(s, lab, vx, vy + 1.0, vw, 0.28, { align: "center", fontSize: 12, color: SLATE });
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
  const sg = 0.3, w = (XW - 5 * sg) / 6, h = 2.85;
  steps.forEach(([pic, hd, body], i) => {
    const x = X0 + i * (w + sg);
    card(s, x, Y0, w, h, "step" + (i + 1));
    img(s, pic, x + 0.25, Y0 + 0.2, w - 0.5, 1.1, { alt: hd });
    text(s, hd, x + 0.1, Y0 + 1.4, w - 0.2, 0.45, { align: "center", valign: "middle", fontSize: 15, bold: true });
    text(s, body, x + 0.15, Y0 + 1.9, w - 0.3, 0.85, { align: "center", fontSize: 12, color: SLATE });
    if (i < 5) chevron(s, x + w + sg / 2, Y0 + h / 2, "arrow" + i);
  });

  // inside one level
  const ly = Y0 + h + GAP, lh = Y1 - ly;
  panel(s, X0, ly, XW, lh, "level_loop");
  text(s, "Inside each level", X0 + 0.3, ly + 0.3, 2.5, 0.4, { fontSize: 17, bold: true, valign: "middle" });
  text(s, "Repeat for every question, then the Treasure Map shows the way to the next level",
    X0 + 0.3, ly + 0.8, 2.5, 1.0, { fontSize: 12, color: SLATE });
  const loop = [["Warning card", "Type, time limit and her cell"], ["Question", "Code, 4 answers, timer, hint"],
    ["Result", "Right or wrong, with an explanation"], ["Treasure Map", "The Coder walks to the next stop"]];
  const px0 = 3.55, pg = 0.45, pw = (X1 - 0.25 - px0 - 3 * pg) / 4, py = ly + 0.3, ph = 1.3;
  loop.forEach(([hd, body], i) => {
    const x = px0 + i * (pw + pg);
    card(s, x, py, pw, ph, "loop" + i);
    text(s, hd, x + 0.1, py + 0.15, pw - 0.2, 0.4, { align: "center", valign: "middle", fontSize: 15, bold: true });
    text(s, body, x + 0.15, py + 0.6, pw - 0.3, 0.6, { align: "center", fontSize: 12, color: SLATE });
    if (i < 3) {
      text(s, i === 2 ? "then" : "→", x + pw, py + ph / 2 - 0.2, pg, 0.4, { align: "center", valign: "middle",
        fontSize: i === 2 ? 11 : 18, bold: true, color: GOLDDK });
    }
  });
  text(s, "next question ↺", px0 + pw + pg, py + ph + 0.08, 2 * pw + pg, 0.25, { align: "center", fontSize: 11,
    color: GOLDDK });
  s.addNotes("The whole game in one line: main menu, briefing, language choice, four levels, the final challenge and " +
    "one of three endings. Inside each level the same loop repeats: a warning card, the question with its timer, the " +
    "result, and after the last question the Treasure Map.");
}

// =====================================================================
// 6. Levels and Rules
// =====================================================================
{
  const s = content("Game Design", "Four Levels: Fewer Questions, Harder Ones");
  const hdr = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "center" } });
  const stripe = (r) => (r % 2 === 0 ? LIGHT : WHITE);
  const cell = (t, r, o = {}) => ({ text: t, options: Object.assign({ align: "center", fill: { color: stripe(r) } }, o) });
  const rows = [
    [hdr("Level"), hdr("Questions per play"), hdr("Question pool"), hdr("Time per question"), hdr("Hint")],
    [cell("Beginner", 1, { align: "left", bold: true }), cell("12", 1), cell("17", 1), cell("40 seconds", 1), cell("No", 1)],
    [cell("Amateur", 2, { align: "left", bold: true }), cell("10", 2), cell("15", 2), cell("30 seconds", 2), cell("No", 2)],
    [cell("Professional", 3, { align: "left", bold: true }), cell("8", 3), cell("13", 3), cell("25 seconds", 3), cell("One per question", 3)],
    [cell("Legend", 4, { align: "left", bold: true }), cell("5", 4), cell("10", 4), cell("20 seconds", 4), cell("One per question", 4)],
  ];
  const lw = 7.65;
  card(s, X0, Y0, lw, YH, "levels_card");
  s.addTable(rows, { x: X0 + 0.3, y: Y0 + 0.3, w: lw - 0.6, colW: [1.65, 1.3, 1.15, 1.35, 1.6], rowH: [0.75, 0.62, 0.62, 0.62, 0.62],
    fontFace: FONT, fontSize: 15, color: NAVY, valign: "middle",
    border: { type: "solid", pt: 0.75, color: LINE }, margin: [0, 0.1, 0, 0.1] });
  s.addShape(pres.shapes.LINE, { x: X0 + 0.3, y: Y0 + 3.75, w: lw - 0.6, h: 0, line: { color: LINE, width: 1 },
    objectName: "levels_rule" });
  bullets(s, ["35 questions, then the final challenge", "Every play draws a new random mix"],
    X0 + 0.3, Y0 + 3.95, lw - 0.6, 1.0, { fontSize: 16 });

  // question types
  const tx = X0 + lw + GAP, tw = X1 - tx;
  card(s, tx, Y0, tw, YH, "types_card");
  head(s, "Six question types", tx + 0.35, Y0 + 0.3, tw - 0.7);
  const types = ["Multiple choice", "Find the error", "Correct module or import", "Correct loop",
    "Correct data structure", "Quick question"];
  types.forEach((t, i) => {
    const ty = Y0 + 1.0 + i * 0.66;
    panel(s, tx + 0.3, ty, tw - 0.6, 0.54, "type" + i);
    s.addShape(pres.shapes.RECTANGLE, { x: tx + 0.3, y: ty, w: 0.06, h: 0.54, fill: { color: GOLD },
      line: { color: GOLD, width: 0 }, objectName: "type_mark" + i });
    text(s, t, tx + 0.55, ty, tw - 1.0, 0.54, { fontSize: 15, valign: "middle" });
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
  const ch = 2.55;
  card(s, X0, Y0, XW, ch, "cells_card");
  const cw = (XW - 0.5) / 6;
  for (let n = 0; n <= 5; n++) {
    const x = X0 + 0.25 + n * cw;
    img(s, "cell_" + n, x + 0.15, Y0 + 0.2, cw - 0.3, 1.75, { alt: n + " Bugs in her cell" });
    text(s, n === 5 ? "5 Bugs: game over" : n === 1 ? "1 Bug" : n + " Bugs", x, Y0 + 2.05, cw, 0.32,
      { align: "center", valign: "middle", fontSize: 13, bold: n === 5, color: n === 5 ? RED : NAVY });
  }

  // three rules
  const rules = [
    ["bug_evil", "Wrong answer or time up", "+1 Bug", "The Byte Spider drops down: \"Boy... be careful.\"", RED],
    ["boy_happy", "Three correct in a row", "−1 Bug", "Only while a Bug is in the cell. The happy Coder praises the player.", GREEN],
    ["boy_cry", "Five Bugs in the cell", "Game over", "She can no longer be saved and all progress is lost.", RED],
  ];
  const ry = Y0 + ch + GAP, rh = Y1 - ry, rw = (XW - 2 * GAP) / 3;
  rules.forEach(([pic, hd, big, body, col], i) => {
    const x = X0 + i * (rw + GAP);
    card(s, x, ry, rw, rh, "rule" + i);
    panel(s, x + 0.15, ry + 0.15, 1.25, rh - 0.3, "rule_pic" + i);
    img(s, pic, x + 0.25, ry + 0.3, 1.05, rh - 0.6, { alt: hd });
    text(s, big, x + 1.6, ry + 0.25, rw - 1.8, 0.45, { fontSize: 24, bold: true, color: col, valign: "middle" });
    text(s, hd, x + 1.6, ry + 0.75, rw - 1.8, 0.55, { fontSize: 15, bold: true });
    text(s, body, x + 1.6, ry + 1.35, rw - 1.8, 0.85, { fontSize: 12, color: SLATE });
  });
  s.addNotes("The Bug cell replaces a plain score. Her cell is shown with the current number of Bugs, from zero to " +
    "five. A wrong answer adds a Bug; three correct answers in a row drive one out. Bugs stay from level to level, and " +
    "five Bugs mean game over. This makes the player think carefully instead of guessing.");
}

// ---------- diagram helpers ----------
// straight segment; arrow at (x2, y2) when arrow is true
function seg(slide, x1, y1, x2, y2, opt = {}) {
  const ln = { color: opt.color || NAVY, width: opt.width || 1.25 };
  if (opt.dash) ln.dashType = "dash";
  const x = Math.min(x1, x2), y = Math.min(y1, y2), w = Math.abs(x2 - x1), h = Math.abs(y2 - y1);
  const flipH = x2 < x1, flipV = y2 < y1;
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
function box(slide, cx, cy, w, h, t, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx - w / 2, y: cy - h / 2, w, h, rectRadius: 0.06,
    fill: { color: o.fill || WHITE }, line: { color: o.line || NAVY, width: 1 }, objectName: "box_" + t.slice(0, 12) });
  text(slide, t, cx - w / 2 + 0.05, cy - h / 2, w - 0.1, h, { align: "center", valign: "middle",
    fontSize: o.size || 11, bold: !!o.bold, color: o.color || NAVY });
}
function diamond(slide, cx, cy, t, w = 1.15, h = 0.8) {
  slide.addShape(pres.shapes.DIAMOND, { x: cx - w / 2, y: cy - h / 2, w, h, fill: { color: "FBF5E6" },
    line: { color: GOLDDK, width: 1 }, objectName: "dec_" + t.slice(0, 10) });
  text(slide, t, cx - w / 2 + 0.12, cy - h / 2, w - 0.24, h, { align: "center", valign: "middle",
    fontSize: 10, bold: true });
}
function label(slide, x, y, t, o = {}) {
  text(slide, t, x, y, o.w || 0.45, 0.22, { fontSize: 10, color: o.color || GOLDDK, bold: true, align: o.align || "left" });
}

// =====================================================================
// 8. Final Challenge and Endings
// =====================================================================
{
  const s = content("Game Design", "The Final Challenge and Three Endings");
  // the program
  const px = X0, py = Y0, pw = 6.55, ph = YH;
  dark(s, px, py, pw, ph, "program_card");
  text(s, "The Overlord's broken program (Python)", px + 0.3, py + 0.25, pw - 0.6, 0.4,
    { fontSize: 16, bold: true, color: GOLD, valign: "middle" });
  const lines = ["import math", "", "cipher = [72, 79, 80, 69]", "", "def decode(numbers):", "    letters = ()",
    "    for n in range(numbers):", "        letters.append(chr(n))", "    return \"\".join(letters)", "",
    "code = math.factorial(7)", "print(decode(cipher) + \"-\" + code)"];
  const ly0 = py + 0.85, lh = 0.3;
  lines.forEach((t, i) => {
    const y = ly0 + i * lh;
    const st = i === 0 ? "fixed" : i === 5 ? "hint" : null;
    if (st) s.addShape(pres.shapes.RECTANGLE, { x: px + 0.25, y, w: pw - 0.5, h: lh,
      fill: { color: st === "fixed" ? GREEN : GOLD, transparency: 65 }, line: { color: NAVY, width: 0 }, objectName: "hl" + i });
    text(s, String(i + 1), px + 0.3, y, 0.35, lh, { fontSize: 12, color: "8C93A8", align: "right", fontFace: MONO,
      valign: "middle" });
    if (t) text(s, t, px + 0.85, y, pw - 1.2, lh, { fontSize: 12, color: WHITE, fontFace: MONO, valign: "middle" });
  });
  // legend
  const gy = py + ph - 0.6;
  s.addShape(pres.shapes.LINE, { x: px + 0.3, y: gy - 0.12, w: pw - 0.6, h: 0, line: { color: "39405C", width: 0.75 },
    objectName: "legend_rule" });
  [[GREEN, "Fixed: the right fix turns the line green"], [GOLD, "Hint: the line turns gold with a clue"]].forEach(([c, t], i) => {
    const x = px + 0.3 + i * 3.1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: gy + 0.08, w: 0.26, h: 0.2, rectRadius: 0.03, fill: { color: c },
      line: { color: c, width: 0 }, objectName: "leg" + i });
    text(s, t, x + 0.36, gy, 2.7, 0.36, { fontSize: 11, color: WHITE, valign: "middle" });
  });

  // rules
  const rx = px + pw + GAP, rw = X1 - rx, rh = 2.95;
  card(s, rx, Y0, rw, rh, "rules_card");
  head(s, "How to fix it", rx + 0.35, Y0 + 0.3, rw - 0.7);
  bullets(s, ["Click a wrong line, then choose 1 of 4 fixes", "3 wrong fixes allowed; the 4th ends the game",
    "A line with no error adds a Bug", "Fix them all to get the passcode"], rx + 0.35, Y0 + 1.0, rw - 0.7, rh - 1.1,
    { fontSize: 15, paraSpaceAfter: 6 });

  // endings
  const ends = [["hug", "Victory", "Every error fixed", GREEN], ["bug_evil", "Bad ending", "The 4th wrong fix", RED],
    ["boy_cry", "Game over", "Five Bugs in her cell", RED]];
  const ey = Y0 + rh + GAP, eh = Y1 - ey, ew = (rw - 2 * 0.2) / 3;
  ends.forEach(([pic, name, when, col], i) => {
    const x = rx + i * (ew + 0.2);
    card(s, x, ey, ew, eh, "end" + i);
    if (pic === "bug_evil") {
      // the bad ending screen shows spider webs and a grinning Byte Spider (EdenSceneBuilder.DecorateDefeat);
      // the web is drawn light for the game's dark screens, so it sits on a small navy tile
      dark(s, x + 0.15, ey + 0.15, ew - 0.3, 1.0, "defeat_screen");
      s.addImage({ path: IMG("web"), x: x + 0.15, y: ey + 0.15, w: 0.7, h: 0.7, altText: "Spider web", objectName: "pic_web" });
      img(s, pic, x + 0.3, ey + 0.2, ew - 0.6, 0.9, { alt: "A grinning Byte Spider" });
    } else {
      panel(s, x + 0.15, ey + 0.15, ew - 0.3, 1.0, "end_pic" + i);
      img(s, pic, x + 0.2, ey + 0.2, ew - 0.4, 0.9, { alt: name });
    }
    text(s, name, x + 0.1, ey + 1.25, ew - 0.2, 0.32, { align: "center", valign: "middle", fontSize: 15, bold: true, color: col });
    text(s, when, x + 0.1, ey + 1.57, ew - 0.2, 0.3, { align: "center", fontSize: 11, color: SLATE });
  });
  s.addNotes("After the Legend level the Overlord gives a program in the chosen language with several errors: a wrong " +
    "module, a wrong data structure, a wrong loop and a type error. The player clicks a line and chooses a fix. One free " +
    "hint turns a broken line gold. Fixing everything reveals the passcode and leads to the victory; the fourth wrong " +
    "fix leads to the bad ending, and five Bugs still mean game over.");
}

section("Screens");
// =====================================================================
// Screens: 1 to 4 screenshots per slide, grouped by stage. Every screenshot has the same thin navy frame
// and a caption; the whole group is centred in the content area.
// =====================================================================
{
  const RATIO = 977 / 1737;
  function shot(s, file, cap, x, y, w, capBox) {
    const h = w * RATIO;
    s.addShape(pres.shapes.RECTANGLE, { x: x - 0.04, y: y - 0.04, w: w + 0.08, h: h + 0.08,
      fill: { color: NAVY }, line: { color: NAVY, width: 0 }, objectName: "frame_" + file });
    s.addImage({ path: path.join(SHOTS, file + ".png"), x, y, w, h, altText: "Screenshot: " + cap, objectName: "shot_" + file });
    text(s, cap, capBox.x, capBox.y, capBox.w, capBox.h, Object.assign({ fontSize: 15, color: NAVY }, capBox.o || {}));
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
  const CAPGAP = 0.18, CAPH = 0.4;
  groups.forEach(([title, shots, notes]) => {
    const s = content("", title);
    const n = shots.length;
    if (n <= 3) {
      // one row, captions under the pictures
      const g = n === 1 ? 0 : n === 2 ? 0.33 : 0.3;
      let w = n === 1 ? 8.0 : (XW - (n - 1) * g) / n;
      const block = w * RATIO + CAPGAP + CAPH;
      const y = Y0 + (YH - block) / 2, x0 = X0 + (XW - (n * w + (n - 1) * g)) / 2;
      shots.forEach(([f, c], i) => {
        const x = x0 + i * (w + g);
        shot(s, f, c, x, y, w, { x, y: y + w * RATIO + CAPGAP, w, h: CAPH, o: { align: "center", valign: "top" } });
      });
    } else {
      // two by two, captions to the right of each picture
      const w = 4.15, cw = 1.55, cg = 0.2, g = XW - 2 * (w + cg + cw), rg = 0.4;
      const h = w * RATIO, y0 = Y0 + (YH - (2 * h + rg)) / 2;
      shots.forEach(([f, c], i) => {
        const x = X0 + (i % 2) * (w + cg + cw + g), y = y0 + Math.floor(i / 2) * (h + rg);
        shot(s, f, c, x, y, w, { x: x + w + cg, y, w: cw, h, o: { valign: "middle" } });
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
  const cw = (XW - GAP) / 2, ch = 2.85;
  card(s, X0, Y0, cw, ch, "colours_card");
  head(s, "Colours from the logo", X0 + 0.35, Y0 + 0.3, cw - 0.7);
  const sw = [["14182B", "Night blue"], ["C9A24B", "Gold"], ["E8E2CF", "Paper"], ["D1495B", "Red"]];
  const swW = (cw - 0.7) / 4;
  sw.forEach(([hex, name], i) => {
    const x = X0 + 0.35 + i * swW;
    s.addShape(pres.shapes.OVAL, { x: x + (swW - 0.85) / 2, y: Y0 + 1.0, w: 0.85, h: 0.85, fill: { color: hex },
      line: { color: LINE, width: 0.75 }, objectName: "swatch" + i });
    text(s, name, x, Y0 + 2.0, swW, 0.35, { align: "center", valign: "middle", fontSize: 15, bold: true });
    text(s, "#" + hex, x, Y0 + 2.38, swW, 0.28, { align: "center", valign: "middle", fontSize: 12, color: SLATE });
  });
  const fx = X0 + cw + GAP;
  card(s, fx, Y0, cw, ch, "fonts_card");
  head(s, "Three fonts", fx + 0.35, Y0 + 0.3, cw - 0.7);
  [["Orbitron", "Titles"], ["Chakra Petch", "Text and buttons"], ["JetBrains Mono", "Code"]].forEach(([f, use], i) => {
    const y = Y0 + 1.0 + i * 0.62;
    panel(s, fx + 0.35, y, cw - 0.7, 0.5, "font" + i);
    // the name is written in the font itself (installed from TheLastCipherOfEden/Assets/Fonts)
    text(s, f, fx + 0.55, y, 3.0, 0.5, { fontSize: 17, bold: f === "Orbitron", fontFace: f, valign: "middle" });
    text(s, use, fx + 3.4, y, cw - 3.95, 0.5, { fontSize: 15, color: SLATE, align: "right", valign: "middle" });
  });
  const sy = Y0 + ch + GAP;
  card(s, X0, sy, XW, Y1 - sy, "style_card");
  head(s, "Style", X0 + 0.35, sy + 0.25, 3);
  bullets(s, ["Round corners, gold frames and soft fades between screens", "The logo in the top-left corner of every screen",
    "All art drawn as SVG code by our team"], X0 + 0.35, sy + 0.88, XW - 0.7, Y1 - sy - 0.95, { paraSpaceAfter: 4 });
  s.addNotes("Every screen uses the colours of our logo: night blue, gold, paper and red. Titles use Orbitron, text " +
    "and buttons use Chakra Petch, and code uses JetBrains Mono. All the art was drawn by our team as SVG code.");
}

// =====================================================================
// Sound effects (all 30, clickable) and music (4, clickable)
// =====================================================================
const cover = "data:image/png;base64," + fs.readFileSync(IMG("speaker")).toString("base64");
{
  const fx = [
    ["Buttons and answers", [["click", "Click", "every button"], ["correct", "Correct", "a right answer or fix"],
      ["wrong", "Wrong", "a wrong answer or fix"], ["bug_out", "Bug out", "three correct in a row"],
      ["level_complete", "Level done", "the map after a level"],
      ["spider_scurry", "Spider scurry", "a Byte Spider on the language screen is tapped"]]],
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
  const s = content("", "Sound Effects: 30 Sounds Made by Our Script");
  card(s, X0, Y0, XW, YH, "fx_card");
  const rowH = 0.88, y0 = Y0 + 0.2, tw = 1.3, ix = 3.35;
  fx.forEach(([group, items], r) => {
    const y = y0 + r * rowH;
    if (r % 2 === 0) panel(s, X0 + 0.2, y, XW - 0.4, rowH - 0.06, "fxrow" + r);
    s.addShape(pres.shapes.RECTANGLE, { x: X0 + 0.2, y, w: 0.06, h: rowH - 0.06, fill: { color: GOLD },
      line: { color: GOLD, width: 0 }, objectName: "fxmark" + r });
    text(s, group, X0 + 0.45, y, 2.3, rowH - 0.06, { fontSize: 15, bold: true, valign: "middle" });
    items.forEach(([file, name], i) => {
      const x = ix + i * tw;
      s.addMedia({ type: "audio", path: path.join(SOUNDS, file + ".wav"), x, y: y + (rowH - 0.06 - 0.44) / 2, w: 0.44, h: 0.44, cover });
      text(s, name, x + 0.5, y, tw - 0.55, rowH - 0.06, { fontSize: 12, bold: true, valign: "middle" });
    });
  });
  text(s, "Click a speaker icon during the slide show to hear the sound from the game.", X0 + 0.45, Y1 - 0.45, 11.0,
    0.28, { fontSize: 12, color: SLATE, valign: "middle" });
  s.addNotes("All 30 sound effects were made by our own Python script, even the voices. " +
    fx.map(([g, items]) => g + ": " + items.map((t) => t[1] + " (" + t[2] + ")").join(", ")).join(". ") + ".");
}
{
  const s = content("", "Music: It Grows with the Difficulty");
  card(s, X0, Y0, XW, YH, "music_card");
  const rows = [["music_main", "Calm", "Menus, Beginner and Amateur"], ["music_professional", "Steady", "The Professional level"],
    ["music_legend", "Dark", "The Legend level, faster"], ["music_boss", "Drums", "The final challenge, the most intense"]];
  const tx = X0 + 0.3, tw = XW - 0.6, hy = Y0 + 0.3, rh = 0.58, c1 = tx + 1.0, c2 = tx + 4.4;
  panel(s, tx, hy, tw, 0.5, "music_head", NAVY);
  text(s, "Music", c1, hy, 3.2, 0.5, { fontSize: 15, bold: true, color: WHITE, valign: "middle" });
  text(s, "When it plays", c2, hy, 7.0, 0.5, { fontSize: 15, bold: true, color: WHITE, valign: "middle" });
  rows.forEach(([file, name, when], i) => {
    const y = hy + 0.58 + i * rh;
    if (i % 2 === 1) panel(s, tx, y, tw, rh - 0.04, "mrow" + i);
    s.addMedia({ type: "audio", path: path.join(SOUNDS, file + ".wav"), x: tx + 0.3, y: y + (rh - 0.04 - 0.44) / 2, w: 0.44, h: 0.44, cover });
    text(s, name, c1, y, 3.3, rh - 0.04, { fontSize: 16, bold: true, valign: "middle" });
    text(s, when, c2, y, 7.2, rh - 0.04, { fontSize: 16, valign: "middle" });
  });
  s.addShape(pres.shapes.LINE, { x: tx, y: hy + 0.58 + 4 * rh + 0.15, w: tw, h: 0, line: { color: LINE, width: 1 },
    objectName: "music_rule" });
  bullets(s, ["The music fades to the next piece when a level begins", "It becomes quieter while the game is paused",
    "It stops on the ending screens"], tx + 0.15, hy + 0.58 + 4 * rh + 0.35, tw - 0.3, 1.3);
  text(s, "Click a speaker icon during the slide show to hear the music.", tx + 0.15, Y1 - 0.45, 11.0, 0.28,
    { fontSize: 12, color: SLATE, valign: "middle" });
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
  const bx = 2.55, by = Y0, bw = X1 - bx, bh = YH;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: bx, y: by, w: bw, h: bh, rectRadius: 0.06, fill: { color: WHITE },
    line: { color: NAVY, width: 1.25 }, objectName: "system_boundary" });
  text(s, "The Last Cipher of Eden", bx + 0.2, by + 0.12, 4, 0.3, { fontSize: 12, bold: true, valign: "middle" });
  // legend
  seg(s, 9.6, by + 0.27, 10.1, by + 0.27, { dash: true, color: NAVY, arrow: true, name: "legend_include" });
  label(s, 10.15, by + 0.16, "include", { color: NAVY, w: 0.7 });
  seg(s, 10.95, by + 0.27, 11.45, by + 0.27, { dash: true, color: GOLDDK, arrow: true, name: "legend_extend" });
  label(s, 11.5, by + 0.16, "extend", { w: 0.7 });

  // actor
  img(s, "boy", 0.75, 3.15, 1.2, 1.75, { alt: "Player" });
  text(s, "Player", 0.6, 4.95, 1.5, 0.35, { align: "center", valign: "middle", fontSize: 14, bold: true });
  const ax = 2.0, ay = 4.05; // where the lines leave the actor

  const A = ["Start Adventure", "Answer Question", "Fix Final Program", "Pause Game", "View How to Play",
    "Resume Game", "Turn Sound On or Off", "Try Again", "Return to Main Menu", "Exit Game"];
  const aX = 3.35, aW = 2.85, aH = 0.4, aY0 = 2.05, aStep = 0.46;
  const aY = (i) => aY0 + i * aStep;
  A.forEach((t, i) => {
    seg(s, ax, ay, aX, aY(i) + aH / 2, { color: "9AA0B0", width: 0.75, name: "assoc" + i });
  });
  const ucFill = "EEF1F7";
  A.forEach((t, i) => {
    s.addShape(pres.shapes.OVAL, { x: aX, y: aY(i), w: aW, h: aH, fill: { color: ucFill },
      line: { color: BLUE, width: 1 }, objectName: "uc_" + i });
    text(s, t, aX, aY(i), aW, aH, { align: "center", valign: "middle", fontSize: 11 });
  });

  const B = ["Read Story and Briefing", "Choose Programming Language", "View Question Warning", "Receive Map Reward",
    "Use Hint", "Watch Story Scene", "Leave Adventure"];
  const bX = 8.6, bW = 3.6, bY0 = 2.15, bStep = 0.68;
  const bY = (i) => bY0 + i * bStep;
  // relations: [A index, B index, kind]  include: A -> B ; extend: B -> A
  const rel = [[0, 0, "inc"], [0, 1, "inc"], [1, 2, "inc"], [1, 3, "ext"], [1, 4, "ext"], [2, 4, "ext"],
    [2, 5, "inc"], [3, 6, "ext"]];
  rel.forEach(([a, b, k], i) => {
    const x1 = aX + aW, y1 = aY(a) + aH / 2, x2 = bX, y2 = bY(b) + aH / 2;
    if (k === "inc") seg(s, x1, y1, x2, y2, { dash: true, color: NAVY, arrow: true, name: "include" + i });
    else seg(s, x2, y2, x1, y1, { dash: true, color: GOLDDK, arrow: true, name: "extend" + i });
  });
  B.forEach((t, i) => {
    s.addShape(pres.shapes.OVAL, { x: bX, y: bY(i), w: bW, h: aH, fill: { color: ucFill },
      line: { color: BLUE, width: 1 }, objectName: "uc_b" + i });
    text(s, t, bX, bY(i), bW, aH, { align: "center", valign: "middle", fontSize: 11 });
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
  card(s, X0, 1.5, XW, Y1 - 1.5, "activity_card");
  const D = 0.1; // the whole diagram sits this much lower than in the first design, under the new header
  // row 1: setup
  const r1 = 1.85 + D, bh = 0.5;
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
  const r2 = 3.55 + D;
  const X = { draw: 1.75, ask: 3.75, correct: 5.55, streak: 7.3, more: 9.05, map: 10.6, legend: 11.95 };
  box(s, X.draw, r2, 1.6, 0.62, "Draw this level's questions at random");
  box(s, X.ask, r2, 1.65, 0.62, "Warning card, question and timer");
  diamond(s, X.correct, r2, "Correct?");
  box(s, X.streak, r2, 1.6, 0.62, "Streak + 1 (3 in a row: −1 Bug)");
  diamond(s, X.more, r2, "More questions?", 1.25, 0.85);
  box(s, X.map, r2, 1.2, 0.62, "Treasure Map");
  diamond(s, X.legend, r2, "Legend done?", 1.15, 0.85);
  // row 1 -> draw
  poly(s, [[9.25, r1 + bh / 2], [9.25, 2.45 + D], [X.draw, 2.45 + D], [X.draw, r2 - 0.31]]);
  seg(s, X.draw + 0.8, r2, X.ask - 0.825, r2, { arrow: true });
  seg(s, X.ask + 0.825, r2, X.correct - 0.575, r2, { arrow: true });
  seg(s, X.correct + 0.575, r2, X.streak - 0.8, r2, { arrow: true });
  label(s, X.correct + 0.6, r2 - 0.25, "Yes");
  seg(s, X.streak + 0.8, r2, X.more - 0.625, r2, { arrow: true });
  seg(s, X.more + 0.625, r2, X.map - 0.6, r2, { arrow: true });
  label(s, X.more + 0.65, r2 - 0.25, "No");
  seg(s, X.map + 0.6, r2, X.legend - 0.575, r2, { arrow: true });
  // more questions? yes -> back to ask
  poly(s, [[X.more, r2 - 0.425], [X.more, 2.85 + D], [X.ask, 2.85 + D], [X.ask, r2 - 0.31]]);
  label(s, X.more + 0.08, 2.9 + D, "Yes");
  // legend? no -> next level -> draw
  poly(s, [[X.legend, r2 - 0.425], [X.legend, 2.65 + D], [X.draw + 0.3, 2.65 + D], [X.draw + 0.3, r2 - 0.31]]);
  label(s, X.legend + 0.08, 2.75 + D, "No");
  text(s, "next level", 10.4, 2.42 + D, 1.1, 0.22, { fontSize: 10, color: SLATE, align: "center" });

  // wrong branch
  const r2b = 4.65 + D;
  box(s, X.correct, r2b, 1.4, 0.5, "+1 Bug", { fill: REDBG, line: RED, color: RED, bold: true });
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
  const r3 = 5.95 + D;
  poly(s, [[X.legend + 0.575, r2], [12.55, r2], [12.55, r3], [11.55, r3]]);
  label(s, 12.1, r2 + 0.55, "Yes", { align: "right", w: 0.4 });
  box(s, 10.75, r3, 1.6, 0.55, "The Overlord in the dark");
  seg(s, 9.95, r3, 9.0, r3, { arrow: true });
  box(s, 8.0, r3, 2.0, 0.55, "Fix the program (3 mistakes allowed)");
  seg(s, 7.0, r3, 6.3, r3, { arrow: true });
  diamond(s, 5.7, r3, "Result?", 1.15, 0.75);
  box(s, 3.3, r3 - 0.42, 2.2, 0.36, "Victory: the cell opens", { fill: GREENBG, line: GREEN, color: GREEN, bold: true, size: 10 });
  box(s, 3.3, r3, 2.2, 0.36, "Bad ending: 4th wrong fix", { fill: REDBG, line: RED, color: RED, bold: true, size: 10 });
  box(s, 3.3, r3 + 0.42, 2.2, 0.36, "Game over: 5 Bugs", { fill: REDBG, line: RED, color: RED, bold: true, size: 10 });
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
  card(s, X0, 1.5, XW, Y1 - 1.5, "sequence_card");
  const names = ["Player", "QuestionUI", "GameManager", "GameSession", "BugCell"];
  const X = names.map((_, i) => 1.75 + i * 2.45);
  const hy = 1.7, hh = 0.46, top = hy + hh, bottom = 6.4;
  names.forEach((n, i) => {
    seg(s, X[i], top, X[i], bottom, { dash: true, color: "B5BAC6", width: 1, name: "lifeline" + i });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X[i] - 0.9, y: hy, w: 1.8, h: hh, rectRadius: 0.06,
      fill: { color: i === 0 ? GOLD : NAVY }, line: { color: i === 0 ? GOLD : NAVY, width: 0 }, objectName: "head_" + n });
    text(s, n, X[i] - 0.9, hy, 1.8, hh, { align: "center", valign: "middle", fontSize: 13, bold: true,
      color: i === 0 ? NAVY : WHITE });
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
  const y0 = 2.6, step = 0.36;
  msgs.forEach(([a, b, t, ret], i) => {
    const y = y0 + i * step;
    seg(s, X[a], y, X[b], y, { arrow: true, dash: !!ret, color: ret ? GOLDDK : NAVY, width: 1.25, name: "msg" + i });
    const lx = Math.min(X[a], X[b]), lw = Math.abs(X[b] - X[a]);
    text(s, t, lx + 0.05, y - 0.25, lw - 0.1, 0.22, { align: "center", fontSize: 11, color: ret ? GOLDDK : NAVY });
  });
  // legend
  seg(s, 7.0, 6.52, 7.4, 6.52, { arrow: true, color: NAVY, name: "leg_call" });
  label(s, 7.5, 6.41, "call", { color: NAVY, w: 0.4 });
  seg(s, 7.95, 6.52, 8.35, 6.52, { arrow: true, dash: true, color: GOLDDK, name: "leg_return" });
  label(s, 8.45, 6.41, "reply", { w: 0.5 });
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
  const y = Y0, h = 3.6, gap = 0.75, bandH = 0.9;
  const ws = [4.2, 2.8, X1 - X0 - 4.2 - 2.8 - 2 * gap];
  let x = X0;
  const xs = [];
  cols.forEach(([hd, folder, classes, job, nc], i) => {
    const w = ws[i];
    xs.push([x, w]);
    card(s, x, y, w, h, "layer" + i);
    // navy header band (square bottom edge drawn over the rounded card top)
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: bandH, rectRadius: 0.06, fill: { color: NAVY },
      line: { color: NAVY, width: 0 }, objectName: "layer_band" + i });
    s.addShape(pres.shapes.RECTANGLE, { x, y: y + bandH - 0.1, w, h: 0.1, fill: { color: NAVY },
      line: { color: NAVY, width: 0 }, objectName: "layer_band_edge" + i });
    text(s, hd, x + 0.25, y + 0.12, w - 0.5, 0.4, { fontSize: 18, bold: true, color: WHITE, valign: "middle" });
    text(s, folder, x + 0.25, y + 0.52, w - 0.5, 0.28, { fontSize: 11, color: "C9CCD8", fontFace: MONO, valign: "middle" });
    const cw = (w - 0.5 - (nc - 1) * 0.15) / nc;
    classes.forEach((c, k) => {
      const cx = x + 0.25 + (k % nc) * (cw + 0.15), cy = y + bandH + 0.2 + Math.floor(k / nc) * 0.42;
      panel(s, cx, cy, cw, 0.34, "cls_" + c);
      text(s, c, cx, cy, cw, 0.34, { align: "center", valign: "middle", fontSize: 11, fontFace: MONO });
    });
    text(s, job, x + 0.25, y + h - 0.85, w - 0.5, 0.7, { fontSize: 12, color: SLATE, valign: "bottom" });
    x += w + gap;
  });
  // arrows between the layers
  const [ux, uw] = xs[0], [gx, gw] = xs[1], [cx2] = xs[2];
  seg(s, ux + uw + 0.08, 2.75, gx - 0.08, 2.75, { arrow: true, color: NAVY, width: 1.5, name: "clicks" });
  label(s, ux + uw, 2.45, "clicks", { color: NAVY, w: gap, align: "center" });
  seg(s, gx - 0.08, 3.6, ux + uw + 0.08, 3.6, { arrow: true, color: GOLDDK, width: 1.5, name: "events" });
  label(s, ux + uw, 3.65, "events", { w: gap, align: "center" });
  seg(s, gx + gw + 0.08, 3.15, cx2 - 0.08, 3.15, { arrow: true, color: NAVY, width: 1.5, name: "runs" });
  label(s, gx + gw, 2.85, "runs", { color: NAVY, w: gap, align: "center" });

  // three design rules
  const rules = [["One place for the numbers", "GameRules.cs holds every rule value: 5 Bugs, 3 in a row, the time limits"],
    ["One place for the words", "GameText.cs holds every line the player reads, all in formal English"],
    ["The scene is built by code", "EdenSceneBuilder.cs creates every screen, so the layout stays consistent"]];
  const ry = y + h + GAP, rw = (XW - 2 * GAP) / 3, rh = Y1 - ry;
  rules.forEach(([hd, body], i) => {
    const rx = X0 + i * (rw + GAP);
    card(s, rx, ry, rw, rh, "design_rule" + i);
    numberDot(s, i + 1, rx + 0.25, ry + 0.25);
    text(s, hd, rx + 0.8, ry + 0.2, rw - 1.0, 0.5, { fontSize: 15, bold: true, valign: "middle" });
    text(s, body, rx + 0.25, ry + 0.8, rw - 0.5, 0.6, { fontSize: 12, color: SLATE });
  });
  s.addNotes("The code has 28 C# scripts in three layers. The game rules are plain C# with no Unity code, so a small " +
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
  const ph = 1.45;
  const steps = [["Write", "A Python script for each language"], ["Check", "Run every answer with the real compiler"],
    ["Save", "The JSON file, only if every check passes"], ["Play", "QuestionBank shuffles each level and draws 12, 10, 8 or 5"]];
  const sg = 0.45, sw = (XW - 3 * sg) / 4;
  steps.forEach(([hd, body], i) => {
    const x = X0 + i * (sw + sg);
    card(s, x, Y0, sw, ph, "pipe" + i);
    s.addShape(pres.shapes.RECTANGLE, { x, y: Y0, w: 0.07, h: ph, fill: { color: GOLD }, line: { color: GOLD, width: 0 },
      objectName: "pipe_mark" + i });
    text(s, hd, x + 0.3, Y0 + 0.2, sw - 0.5, 0.4, { fontSize: 17, bold: true, valign: "middle" });
    text(s, body, x + 0.3, Y0 + 0.65, sw - 0.5, 0.7, { fontSize: 12, color: SLATE });
    if (i < 3) text(s, "→", x + sw, Y0 + ph / 2 - 0.22, sg, 0.44, { align: "center", valign: "middle", fontSize: 20,
      bold: true, color: GOLDDK });
  });

  // languages grid
  const langs = [["Python", "Python"], ["Java", "javac (JDK 25)"], ["C#", ".NET 11 compiler"], ["JavaScript", "Node.js"],
    ["TypeScript", "tsc (strict) and Node.js"], ["C++", "g++ (C++20)"], ["Rust", "rustc (edition 2021)"],
    ["SQL", "SQLite"], ["PHP", "PHP 8.5"]];
  const gy = Y0 + ph + GAP, gg = 0.2, gw = 7.45, tw = (gw - 2 * gg) / 3, th = (Y1 - gy - 2 * gg) / 3;
  langs.forEach(([n, chk], i) => {
    const x = X0 + (i % 3) * (tw + gg), y = gy + Math.floor(i / 3) * (th + gg);
    card(s, x, y, tw, th, "lang_" + n);
    text(s, n, x + 0.2, y + 0.15, tw - 0.4, 0.38, { fontSize: 16, bold: true, valign: "middle" });
    text(s, "55 questions, checked with " + chk, x + 0.2, y + 0.55, tw - 0.4, th - 0.65, { fontSize: 11, color: SLATE });
  });

  // what the checker tests
  const cx = X0 + gw + GAP, cw = X1 - cx;
  card(s, cx, gy, cw, Y1 - gy, "checks_card");
  head(s, "What the checker tests", cx + 0.3, gy + 0.25, cw - 0.6, { fontSize: 16 });
  bullets(s, ["\"What does this print?\" code really prints the marked answer", "\"Does not compile\" code really fails",
    "The fixed final program prints the passcode; no single wrong fix does",
    "4 different answers, an explanation, and hints from Professional up", "Every snippet fits the code box on screen"],
    cx + 0.3, gy + 0.9, cw - 0.55, Y1 - gy - 1.0, { fontSize: 12, paraSpaceAfter: 5 });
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
  const lw = 7.35;
  card(s, X0, Y0, lw, YH, "summary_card");
  head(s, "What we built", X0 + 0.4, Y0 + 0.35, lw - 0.8);
  const built = ["A complete adventure quiz game in 9 languages", "495 questions, every answer checked",
    "4 characters, story scenes and 34 sounds", "Tested on other computers and with students"];
  bullets(s, built, X0 + 0.4, Y0 + 1.15, lw - 0.8, YH - 1.4, { fontSize: 18, paraSpaceAfter: 24 });
  const tx = X0 + lw + GAP, tw = X1 - tx;
  dark(s, tx, Y0, tw, YH, "thanks_card");
  img(s, "hug", tx + 0.4, Y0 + 0.3, tw - 0.8, 2.9, { alt: "The Coder and the Girl of Eden" });
  s.addShape(pres.shapes.RECTANGLE, { x: tx + tw / 2 - 0.4, y: Y0 + 3.45, w: 0.8, h: 0.045, fill: { color: GOLD },
    line: { color: GOLD, width: 0 }, objectName: "thanks_rule" });
  text(s, "Thank you", tx + 0.2, Y0 + 3.6, tw - 0.4, 0.8, { align: "center", valign: "middle", fontSize: 40, bold: true, color: GOLD });
  text(s, "Any questions?", tx + 0.2, Y0 + 4.4, tw - 0.4, 0.5, { align: "center", valign: "middle", fontSize: 18, color: WHITE });
  s.addNotes("To sum up: the game is complete in nine languages, with 495 checked questions, four characters, story " +
    "scenes and 34 sounds, and it has been tested on other computers and with students. Thank you for your attention; we are happy to answer your questions.");
}
(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
})();
