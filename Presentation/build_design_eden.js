// Builds Design_Eden.pptx, the short design presentation of The Last Cipher of Eden: 6 slides for 4 speakers.
//   Speaker 1  the title and the project in brief
//   Speaker 2  the use case diagram
//   Speaker 3  the sequence diagram (answering a question)
//   Speaker 4  the activity diagram (the whole game) and the summary at the end
//
// The look follows the game's own screens:
//   - night-blue slides inside a thin gold frame, the logo in the top-left corner
//   - gold titles in Orbitron, text in Chakra Petch (the game's two fonts)
//   - panels in a lighter night blue with a thin gold edge, like the game's buttons
//   - paper-coloured text, gold for headings and highlights, red for danger, green for victory
//   - content always inside the same area: x 0.6 to 12.733, y 1.55 to 6.7
//
// Usage (inside this Presentation folder):  node build_design_eden.js [output.pptx]
// Then embed the two game fonts, so the deck looks the same on any computer:
//   powershell -ExecutionPolicy Bypass -File embed_fonts.ps1 ..\Design_Eden.pptx
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("./apply_theme.js");

const OUT = process.argv[2] || path.join(__dirname, "..", "Design_Eden.pptx");
const IMG = (n) => path.join(__dirname, "img", n + ".png");
const sizeOf = require("./img/sizes.json");

// the four speakers, in the order they speak
const TEAM = [
  ["Paing Htoo Kyaw", "24-07024-04711", "Introduction"],
  ["Kaung Htoo Tint", "24-07024-04707", "Use case diagram"],
  ["Htin Lin Aung", "24-07024-04612", "Sequence diagram"],
  ["Linn Thant", "24-07024-03222", "Activity diagram and summary"],
];

// ---------- colours (from the game) ----------
const BG = "14182B";      // night blue: every slide
const PANEL = "1E2440";   // panels and cards
const BOX = "2A3157";     // diagram boxes and ovals, like the game's buttons
const EDGE = "4B5384";    // quiet borders and lifelines
const GOLD = "C9A24B";    // titles, headings, frames
const PAPER = "E8E2CF";   // main text
const MUTED = "A3A8BF";   // secondary text
const WHITE = "FFFFFF";
const RED = "D1495B";
const REDBG = "3A2030";
const REDTX = "F2A0AB";
const GREEN = "5DB27E";
const GREENBG = "1C3A2C";
const GREENTX = "9EDDB4";
const DECBG = "2D2A2A";   // decision diamonds: a warm dark tone under the gold edge
const HEAD = "Orbitron";
const BODY = "Chakra Petch";
const BODYB = "Chakra Petch SemiBold"; // the real bold weight (PowerPoint would only fake a bold)

const THEME = {
  name: "Eden Night",
  headFontFace: HEAD,
  bodyFontFace: BODY,
  colors: {
    dk1: BG, lt1: WHITE, dk2: BOX, lt2: PAPER,
    accent1: GOLD, accent2: RED, accent3: GREEN, accent4: MUTED, accent5: EDGE, accent6: "3A2D52",
    hlink: GOLD, folHlink: MUTED,
  },
};

// ---------- the grid ----------
const X0 = 0.6, XW = 12.133, X1 = X0 + XW;   // content left, width, right
const Y0 = 1.55, Y1 = 6.7, YH = Y1 - Y0;      // content top, bottom, height
const GAP = 0.25;
const SW = 13.333, SH = 7.5;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.title = "The Last Cipher of Eden - System Design";
pres.author = TEAM.map((t) => t[0]).join(", ");
pres.subject = "DTI413 Innovation Project";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

// the thin gold frame around every slide, as on every screen of the game
const FRAME = { rect: { x: 0.18, y: 0.18, w: SW - 0.36, h: SH - 0.36, fill: { type: "none" },
  line: { color: GOLD, width: 1.25 } } };
pres.defineSlideMaster({ title: "EDEN_TITLE", background: { color: BG }, objects: [FRAME] });
pres.defineSlideMaster({
  title: "EDEN_CONTENT",
  background: { color: BG },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    FRAME,
    { image: { x: 0.42, y: 0.36, w: 0.66, h: 0.66, path: IMG("eden_logo") } },
    { placeholder: { options: { name: "title", type: "title", x: 1.4, y: 0.62, w: SW - 2.8, h: 0.6,
        fontFace: HEAD, fontSize: 24, bold: true, color: GOLD, valign: "middle", align: "center", margin: 0 },
      text: "Slide title" } },
    { text: { text: "The Last Cipher of Eden  |  System Design",
      options: { x: X0, y: 6.93, w: 8, h: 0.26, fontFace: BODY, fontSize: 10, color: MUTED, margin: 0, valign: "top" } } },
  ],
  slideNumber: { x: X1 - 0.6, y: 6.93, w: 0.6, h: 0.26, fontFace: BODY, fontSize: 10, color: MUTED, align: "right", margin: 0 },
});

// ---------- helpers ----------
let SECTION = "Introduction";
function section(name) { SECTION = name; pres.addSection({ title: name }); }
function content(title, label) {
  const s = pres.addSlide({ masterName: "EDEN_CONTENT", sectionTitle: SECTION });
  s.addText(label.toUpperCase(), { x: 1.4, y: 0.34, w: SW - 2.8, h: 0.26, fontFace: BODYB, fontSize: 11,
    color: MUTED, charSpacing: 4, margin: 0, align: "center", valign: "middle", isTextBox: true });
  s.addText(title, { placeholder: "title" });
  return s;
}
function text(slide, t, x, y, w, h, o = {}) {
  const opts = Object.assign({ x, y, w, h, fontFace: BODY, fontSize: 15, color: PAPER, margin: 0,
    valign: "top", isTextBox: true }, o);
  if (opts.bold && opts.fontFace === BODY) { opts.fontFace = BODYB; opts.bold = false; }
  slide.addText(t, opts);
}
function img(slide, name, x, y, w, h, opts = {}) {
  // fit inside the box, keep the aspect ratio, centre
  const [pw, ph] = sizeOf[name];
  const r = Math.min(w / pw, h / ph);
  const iw = pw * r, ih = ph * r;
  slide.addImage({ path: IMG(name), x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih,
    altText: opts.alt || name, objectName: "pic_" + name });
}
// the one panel style: lighter night blue with a thin gold edge
function card(slide, x, y, w, h, name, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08,
    fill: { color: o.fill || PANEL }, line: { color: o.line || GOLD, width: o.width || 0.75 }, objectName: name });
}
// a quiet inner panel (no gold edge)
function panel(slide, x, y, w, h, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06,
    fill: { color: BOX }, line: { color: BOX, width: 0 }, objectName: name });
}
function head(slide, t, x, y, w, o = {}) {
  text(slide, t, x, y, w, 0.42, Object.assign({ fontSize: 18, bold: true, color: GOLD, valign: "middle" }, o));
}
function bullets(slide, items, x, y, w, h, o = {}) {
  slide.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: i < items.length - 1 } })),
    Object.assign({ x, y, w, h, fontFace: BODY, fontSize: 15, color: PAPER, valign: "top", margin: 0,
      paraSpaceAfter: 8, isTextBox: true }, o));
}

// ---------- diagram helpers ----------
// straight segment; arrow at (x2, y2) when arrow is true
function seg(slide, x1, y1, x2, y2, opt = {}) {
  const ln = { color: opt.color || PAPER, width: opt.width || 1.25 };
  if (opt.dash) ln.dashType = "dash";
  const x = Math.min(x1, x2), y = Math.min(y1, y2), w = Math.abs(x2 - x1), h = Math.abs(y2 - y1);
  if (opt.arrow) ln.endArrowType = "triangle";
  slide.addShape(pres.shapes.LINE, { x, y, w, h, flipH: x2 < x1, flipV: y2 < y1, line: ln, objectName: opt.name || "line" });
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
    fill: { color: o.fill || BOX }, line: { color: o.line || EDGE, width: 1 }, objectName: "box_" + t.replace(/\s+/g, " ").slice(0, 12) });
  text(slide, t, cx - w / 2 + 0.05, cy - h / 2, w - 0.1, h, { align: "center", valign: "middle",
    fontSize: o.size || 11, bold: !!o.bold, color: o.color || PAPER });
}
function diamond(slide, cx, cy, t, w = 1.15, h = 0.8) {
  slide.addShape(pres.shapes.DIAMOND, { x: cx - w / 2, y: cy - h / 2, w, h, fill: { color: DECBG },
    line: { color: GOLD, width: 1 }, objectName: "dec_" + t.slice(0, 10) });
  text(slide, t, cx - w / 2 + 0.08, cy - h / 2, w - 0.16, h, { align: "center", valign: "middle",
    fontSize: 9.5, bold: true, color: GOLD });
}
function label(slide, x, y, t, o = {}) {
  text(slide, t, x, y, o.w || 0.45, 0.22, { fontSize: 10, color: o.color || GOLD, bold: true, align: o.align || "left" });
}

section("Introduction");
// =====================================================================
// 1. Title
// =====================================================================
{
  const s = pres.addSlide({ masterName: "EDEN_TITLE", sectionTitle: SECTION });
  s.addImage({ path: IMG("eden_logo"), x: 0.8, y: 0.75, w: 1.15, h: 1.15, altText: "The Cipher Wheel logo",
    objectName: "pic_eden_logo" });
  text(s, "DTI413 INNOVATION PROJECT", 0.8, 2.15, 6.4, 0.32, { fontSize: 13, bold: true, color: MUTED, charSpacing: 4,
    valign: "middle" });
  s.addText([{ text: "The Last Cipher", options: { breakLine: true } }, { text: "of Eden" }],
    { x: 0.8, y: 2.55, w: 6.6, h: 1.45, fontFace: HEAD, fontSize: 38, bold: true, color: GOLD, valign: "top", margin: 0,
      lineSpacingMultiple: 0.95, isTextBox: true });
  text(s, "System Design", 0.8, 4.05, 6.4, 0.5, { fontSize: 24, bold: true, valign: "middle" });
  text(s, "A programming-language adventure quiz game for Windows and Android, made with Unity 6 and C#",
    0.8, 4.55, 6.3, 0.6, { fontSize: 14, color: MUTED });

  // the team, with student IDs and the part each person presents
  const ty = 5.35;
  text(s, "PROJECT TEAM", 0.8, ty, 2.5, 0.26, { fontSize: 11, bold: true, color: GOLD, charSpacing: 3, valign: "middle" });
  text(s, "PRESENTS", 4.75, ty, 2.5, 0.26, { fontSize: 11, bold: true, color: GOLD, charSpacing: 3, valign: "middle" });
  TEAM.forEach(([name, id, part], i) => {
    const y = ty + 0.32 + i * 0.3;
    text(s, name, 0.8, y, 2.2, 0.28, { fontSize: 14, bold: true, valign: "middle" });
    text(s, id, 3.0, y, 1.7, 0.28, { fontSize: 12, color: MUTED, valign: "middle" });
    text(s, part, 4.75, y, 2.6, 0.28, { fontSize: 13, valign: "middle" });
  });

  // right: the project at a glance
  const gx = 7.55, gy = 0.75, gw = SW - 0.75 - gx, gh = SH - 0.75 - gy;
  card(s, gx, gy, gw, gh, "glance_card");
  head(s, "Project at a glance", gx + 0.35, gy + 0.3, gw - 0.7);
  const facts = [
    ["Advisor", "Ajarn Somchai Thangsathityangkul"],
    ["Program", "Digital Technology Innovation"],
    ["Faculty", "Faculty of Science and Technology"],
    ["University", "Kasem Bundit University"],
    ["Academic year", "2026"],
    ["Built with", "Unity 6 and C#; all art and sound made by our team"],
    ["Platforms", "Windows (offline) and Android"],
    ["Content", "9 languages, 4 levels,\n495 questions"],
  ];
  const fy0 = gy + 0.95, fh = 0.6, lx = gx + 0.35, lw = 1.45, vx = lx + lw + 0.15, vw = gx + gw - 0.35 - vx;
  facts.forEach(([k, v], i) => {
    const y = fy0 + i * fh;
    if (i > 0) s.addShape(pres.shapes.LINE, { x: lx, y, w: gw - 0.7, h: 0, line: { color: EDGE, width: 0.75 },
      objectName: "glance_rule" + i });
    text(s, k, lx, y, lw, fh, { fontSize: 12, bold: true, color: MUTED, valign: "middle" });
    text(s, v, vx, y, vw, fh, { fontSize: 13, valign: "middle" });
  });
  s.addNotes("Paing Htoo Kyaw: introduce the team and the project, The Last Cipher of Eden, an adventure quiz game " +
    "that teaches programming languages. After a short look at the project, each of the other three members presents " +
    "one design diagram: the use case diagram, the sequence diagram and the activity diagram. Linn Thant also " +
    "gives the summary at the end.");
}

// =====================================================================
// 2. The project in brief
// =====================================================================
{
  const s = content("The Project in Brief", "Introduction");
  const cw = (XW - 2 * GAP) / 3, ch = 2.85;
  [["The game", ["A single-player 2D adventure quiz, played offline",
      "Rescue the Girl of Eden by answering programming questions",
      "Built with Unity 6 and C#; all art and sound made by our team"]],
   ["Why we made it", ["Learning to program can feel dull and discouraging",
      "A story with a clear goal keeps players motivated",
      "Every answer matters: a mistake puts a Bug in her cell"]],
   ["How we tested it", ["The real compilers check all 495 questions",
      "Every screen and ending played with test checklists",
      "Builds tested on other computers, on Android and with students"]]].forEach(([h, items], i) => {
    const x = X0 + i * (cw + GAP);
    card(s, x, Y0, cw, ch, ["card_game", "card_why", "card_tested"][i]);
    head(s, h, x + 0.3, Y0 + 0.25, cw - 0.6);
    bullets(s, items, x + 0.3, Y0 + 0.85, cw - 0.55, ch - 1.0, { fontSize: 14, paraSpaceAfter: 8 });
  });
  const stats = [["9", "programming languages"], ["4", "levels, Beginner to Legend"],
    ["495", "questions, 55 per language"], ["9", "final programs to fix"]];
  const sy = Y0 + ch + GAP, sh = Y1 - sy, sw = (XW - 3 * GAP) / 4;
  stats.forEach(([n, lab], i) => {
    const x = X0 + i * (sw + GAP);
    card(s, x, sy, sw, sh, "stat" + i, { line: EDGE });
    const top = sy + (sh - 1.3) / 2;
    text(s, n, x, top, sw, 0.8, { fontFace: HEAD, align: "center", valign: "middle", fontSize: 38, bold: true, color: GOLD });
    text(s, lab, x + 0.2, top + 0.88, sw - 0.4, 0.4, { align: "center", valign: "middle", fontSize: 14, color: MUTED });
  });
  s.addNotes("The Last Cipher of Eden is a single-player, offline adventure quiz game for Windows and Android. The " +
    "player rescues the Girl of Eden by answering programming questions in one of nine languages. Learning to program " +
    "can feel dull, so we placed every question inside a story with a clear goal. The game has 9 languages, 4 levels, " +
    "495 questions and 9 final programs. Before publishing, the real compilers checked all the questions, every screen " +
    "and ending was played with test checklists, and the builds were tested on other computers, on Android and with students.");
}

section("System Design");
// =====================================================================
// 3. Use Case Diagram
// =====================================================================
{
  const s = content("Use Case Diagram", "Kaung Htoo Tint  |  System Design");
  // the system boundary
  const bx = 2.55, by = Y0, bw = X1 - bx, bh = YH;
  card(s, bx, by, bw, bh, "system_boundary", { width: 1.25 });
  text(s, "The Last Cipher of Eden", bx + 0.25, by + 0.14, 4, 0.3, { fontSize: 13, bold: true, color: GOLD, valign: "middle" });
  // legend
  seg(s, 9.6, by + 0.29, 10.1, by + 0.29, { dash: true, color: PAPER, arrow: true, name: "legend_include" });
  label(s, 10.15, by + 0.18, "include", { color: PAPER, w: 0.7 });
  seg(s, 10.95, by + 0.29, 11.45, by + 0.29, { dash: true, color: GOLD, arrow: true, name: "legend_extend" });
  label(s, 11.5, by + 0.18, "extend", { w: 0.7 });

  // the actor
  img(s, "boy", 0.75, 3.15, 1.2, 1.75, { alt: "Player" });
  text(s, "Player", 0.6, 4.95, 1.5, 0.35, { align: "center", valign: "middle", fontSize: 15, bold: true, color: GOLD });
  const ax = 2.0, ay = 4.05; // where the lines leave the actor

  const A = ["Start Adventure", "Answer Question", "Fix Final Program", "Pause Game", "View How to Play",
    "Resume Game", "Turn Sound On or Off", "Try Again", "Return to Main Menu", "Exit Game"];
  const aX = 3.35, aW = 2.85, aH = 0.4, aY0 = 2.05, aStep = 0.46;
  const aY = (i) => aY0 + i * aStep;
  A.forEach((t, i) => seg(s, ax, ay, aX, aY(i) + aH / 2, { color: "6E7699", width: 0.75, name: "assoc" + i }));
  const oval = (x, y, w, t, name) => {
    s.addShape(pres.shapes.OVAL, { x, y, w, h: aH, fill: { color: BOX }, line: { color: "8C93BC", width: 0.75 }, objectName: name });
    text(s, t, x, y, w, aH, { align: "center", valign: "middle", fontSize: 11 });
  };
  A.forEach((t, i) => oval(aX, aY(i), aW, t, "uc_" + i));

  const B = ["Read Story and Briefing", "Choose Programming Language", "View Question Warning", "Receive Map Reward",
    "Use Hint", "Watch Story Scene", "Leave Adventure"];
  const bX = 8.6, bW = 3.6, bY0 = 2.15, bStep = 0.68;
  const bY = (i) => bY0 + i * bStep;
  // relations: [A index, B index, kind]  include: A -> B ; extend: B -> A
  const rel = [[0, 0, "inc"], [0, 1, "inc"], [1, 2, "inc"], [1, 3, "ext"], [1, 4, "ext"], [2, 4, "ext"],
    [2, 5, "inc"], [3, 6, "ext"]];
  rel.forEach(([a, b, k], i) => {
    const x1 = aX + aW, y1 = aY(a) + aH / 2, x2 = bX, y2 = bY(b) + aH / 2;
    if (k === "inc") seg(s, x1, y1, x2, y2, { dash: true, color: PAPER, arrow: true, name: "include" + i });
    else seg(s, x2, y2, x1, y1, { dash: true, color: GOLD, arrow: true, name: "extend" + i });
  });
  B.forEach((t, i) => oval(bX, bY(i), bW, t, "uc_b" + i));
  s.addNotes("Kaung Htoo Tint: the player is the only actor and uses ten use cases directly. Start Adventure always " +
    "includes the briefing and the language choice; Answer Question always includes the warning card; Fix Final " +
    "Program always includes a story scene. Use Hint and Receive Map Reward extend Answer Question only in some " +
    "cases, Use Hint also extends Fix Final Program, and Leave Adventure extends Pause Game. 17 use cases in total.");
}

// =====================================================================
// 4. Sequence Diagram: Answer a Question
// =====================================================================
{
  const s = content("Sequence Diagram: Answering a Question", "Htin Lin Aung  |  System Design");
  card(s, X0, Y0 - 0.05, XW, YH + 0.05, "sequence_card", { line: EDGE });
  const names = ["Player", "QuestionUI", "GameManager", "GameSession", "BugCell"];
  const X = names.map((_, i) => 1.75 + i * 2.45);
  const hy = 1.72, hh = 0.46, top = hy + hh, bottom = 6.3;
  names.forEach((n, i) => {
    seg(s, X[i], top, X[i], bottom, { dash: true, color: EDGE, width: 1, name: "lifeline" + i });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X[i] - 0.9, y: hy, w: 1.8, h: hh, rectRadius: 0.06,
      fill: { color: i === 0 ? GOLD : BOX }, line: { color: GOLD, width: 1 }, objectName: "head_" + n });
    text(s, n, X[i] - 0.9, hy, 1.8, hh, { align: "center", valign: "middle", fontSize: 13, bold: true,
      color: i === 0 ? BG : PAPER });
  });
  // [from, to, text, reply?]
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
  const y0 = 2.6, step = 0.34;
  msgs.forEach(([a, b, t, ret], i) => {
    const y = y0 + i * step;
    seg(s, X[a], y, X[b], y, { arrow: true, dash: !!ret, color: ret ? GOLD : PAPER, width: 1.25, name: "msg" + i });
    const lx = Math.min(X[a], X[b]), lw = Math.abs(X[b] - X[a]);
    text(s, t, lx + 0.05, y - 0.25, lw - 0.1, 0.22, { align: "center", fontSize: 11, color: ret ? GOLD : PAPER });
  });
  // legend
  seg(s, 7.0, 6.48, 7.4, 6.48, { arrow: true, color: PAPER, name: "leg_call" });
  label(s, 7.5, 6.37, "call", { color: PAPER, w: 0.4 });
  seg(s, 7.95, 6.48, 8.35, 6.48, { arrow: true, dash: true, color: GOLD, name: "leg_return" });
  label(s, 8.45, 6.37, "reply", { w: 0.5 });
  s.addNotes("Htin Lin Aung: this is the core loop of the game. The screen never changes the rules itself: QuestionUI " +
    "passes the player's choice to the GameManager, which asks the GameSession to check it. The GameSession updates " +
    "the BugCell and sends back an AnswerResult, and the GameManager tells the screens with the AnswerResolved event. " +
    "If the time runs out, the GameManager reports it and it counts as a wrong answer.");
}

// =====================================================================
// 5. Activity Diagram: the whole game
// =====================================================================
{
  const s = content("Activity Diagram: The Whole Game", "Linn Thant  |  System Design");
  card(s, X0, 1.5, XW, Y1 - 1.5, "activity_card", { line: EDGE });
  const D = 0.1;
  // row 1: setup
  const r1 = 1.85 + D, bh = 0.5;
  s.addShape(pres.shapes.OVAL, { x: 0.95, y: r1 - 0.15, w: 0.3, h: 0.3, fill: { color: GOLD }, line: { color: GOLD, width: 0 },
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
  poly(s, [[9.25, r1 + bh / 2], [9.25, 2.45 + D], [X.draw, 2.45 + D], [X.draw, r2 - 0.31]]);
  seg(s, X.draw + 0.8, r2, X.ask - 0.825, r2, { arrow: true });
  seg(s, X.ask + 0.825, r2, X.correct - 0.575, r2, { arrow: true });
  seg(s, X.correct + 0.575, r2, X.streak - 0.8, r2, { arrow: true });
  label(s, X.correct + 0.6, r2 - 0.25, "Yes");
  seg(s, X.streak + 0.8, r2, X.more - 0.625, r2, { arrow: true });
  seg(s, X.more + 0.625, r2, X.map - 0.6, r2, { arrow: true });
  label(s, X.more + 0.65, r2 - 0.25, "No");
  seg(s, X.map + 0.6, r2, X.legend - 0.575, r2, { arrow: true });
  // more questions? yes -> back to the next question
  poly(s, [[X.more, r2 - 0.425], [X.more, 2.85 + D], [X.ask, 2.85 + D], [X.ask, r2 - 0.31]]);
  label(s, X.more + 0.08, 2.9 + D, "Yes");
  // legend done? no -> the next level
  poly(s, [[X.legend, r2 - 0.425], [X.legend, 2.65 + D], [X.draw + 0.3, 2.65 + D], [X.draw + 0.3, r2 - 0.31]]);
  label(s, X.legend + 0.08, 2.75 + D, "No");
  text(s, "next level", 10.4, 2.42 + D, 1.1, 0.22, { fontSize: 10, color: MUTED, align: "center" });

  // a wrong answer
  const r2b = 4.65 + D;
  box(s, X.correct, r2b, 1.4, 0.5, "+1 Bug", { fill: REDBG, line: RED, color: REDTX, bold: true });
  seg(s, X.correct, r2 + 0.4, X.correct, r2b - 0.25, { arrow: true });
  label(s, X.correct + 0.08, r2 + 0.42, "No");
  diamond(s, X.more, r2b, "5 Bugs?", 1.15, 0.75);
  seg(s, X.correct + 0.7, r2b, X.more - 0.575, r2b, { arrow: true });
  seg(s, X.more, r2b - 0.375, X.more, r2 + 0.425, { arrow: true });
  label(s, X.more + 0.08, r2b - 0.6, "No");
  box(s, X.legend - 0.15, r2b, 1.3, 0.5, "Game over", { fill: RED, line: RED, color: WHITE, bold: true });
  seg(s, X.more + 0.575, r2b, X.legend - 0.8, r2b, { arrow: true });
  label(s, X.more + 0.62, r2b - 0.25, "Yes");

  // row 3: the final challenge (right to left)
  const r3 = 5.95 + D;
  poly(s, [[X.legend + 0.575, r2], [12.55, r2], [12.55, r3], [11.55, r3]]);
  label(s, 12.1, r2 + 0.55, "Yes", { align: "right", w: 0.4 });
  box(s, 10.75, r3, 1.6, 0.55, "The Overlord\nin the dark");
  seg(s, 9.95, r3, 9.0, r3, { arrow: true });
  box(s, 8.0, r3, 2.0, 0.55, "Fix the program\n3 mistakes allowed");
  seg(s, 7.0, r3, 6.3, r3, { arrow: true });
  diamond(s, 5.7, r3, "Result?", 1.15, 0.75);
  box(s, 3.3, r3 - 0.42, 2.2, 0.36, "Victory: the cell opens", { fill: GREENBG, line: GREEN, color: GREENTX, bold: true, size: 10 });
  box(s, 3.3, r3, 2.2, 0.36, "Bad ending: 4th wrong fix", { fill: REDBG, line: RED, color: REDTX, bold: true, size: 10 });
  box(s, 3.3, r3 + 0.42, 2.2, 0.36, "Game over: 5 Bugs", { fill: REDBG, line: RED, color: REDTX, bold: true, size: 10 });
  poly(s, [[5.125, r3], [4.75, r3], [4.75, r3 - 0.42], [4.4, r3 - 0.42]]);
  seg(s, 4.75, r3, 4.4, r3, { arrow: true });
  poly(s, [[4.75, r3], [4.75, r3 + 0.42], [4.4, r3 + 0.42]]);
  box(s, 1.25, r3, 1.1, 0.5, "Main Menu or Try Again", { size: 10 });
  seg(s, 2.2, r3, 1.8, r3, { arrow: true });
  s.addNotes("Linn Thant: the activity diagram shows the whole game. Setup: menu, briefing, language. Then each level " +
    "draws its questions; a wrong answer adds a Bug and five Bugs mean game over; three right answers in a row remove " +
    "a Bug. After each level the Treasure Map appears. After the Legend level the Overlord gives the final program, " +
    "which ends in victory, the bad ending or game over. Every ending offers Main Menu or Try Again.");
}

section("Summary");
// =====================================================================
// 6. Summary and thank you
// =====================================================================
{
  const s = content("Summary", "Linn Thant  |  Summary");
  const lw = 7.35;
  card(s, X0, Y0, lw, YH, "summary_card");
  head(s, "What we built", X0 + 0.4, Y0 + 0.25, lw - 0.8);
  bullets(s, ["A complete adventure quiz game in 9 languages", "495 questions, every answer checked",
    "Tested on other computers, on Android and with students"], X0 + 0.4, Y0 + 0.8, lw - 0.8, 1.4,
    { fontSize: 16, paraSpaceAfter: 8 });
  const dy = Y0 + 2.3;
  head(s, "What the three diagrams show", X0 + 0.4, dy, lw - 0.8);
  [["Use case", "What the player can do in the game"],
   ["Sequence", "How one answer travels through the code"],
   ["Activity", "The whole game, from start to end"]].forEach(([d, what], i) => {
    const y = dy + 0.6 + i * 0.66;
    panel(s, X0 + 0.4, y, lw - 0.8, 0.54, "diagram_row" + i);
    text(s, d, X0 + 0.6, y, 1.3, 0.54, { fontSize: 15, bold: true, color: GOLD, valign: "middle" });
    text(s, what, X0 + 1.95, y, lw - 2.55, 0.54, { fontSize: 15, valign: "middle" });
  });
  const tx = X0 + lw + GAP, tw = X1 - tx;
  card(s, tx, Y0, tw, YH, "thanks_card");
  img(s, "hug", tx + 0.4, Y0 + 0.3, tw - 0.8, 2.9, { alt: "The Coder and the Girl of Eden" });
  text(s, "Thank you", tx + 0.2, Y0 + 3.45, tw - 0.4, 0.8, { fontFace: HEAD, align: "center", valign: "middle", fontSize: 32,
    bold: true, color: GOLD });
  text(s, "Any questions?", tx + 0.2, Y0 + 4.3, tw - 0.4, 0.5, { align: "center", valign: "middle", fontSize: 18 });
  s.addNotes("Linn Thant: to sum up, the game is complete in nine languages, with 495 checked questions, and " +
    "it has been tested on other computers, on Android and with students. The use case diagram showed what the " +
    "player can do, the sequence diagram showed how one answer travels through the code, and the activity diagram " +
    "showed the whole game from start to end. Thank you for your attention; we are happy to answer your questions.");
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
})();
