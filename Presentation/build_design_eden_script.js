// Builds Design_Eden_Script.docx: the spoken script for the 4-person presentation of Design_Eden.pptx (6 slides).
//   Paing Htoo Kyaw  the introduction (slides 1 and 2) and the summary (slide 6)
//   Kaung Htoo Tint  the use case diagram (slide 3)
//   Htin Lin Aung    the sequence diagram (slide 4)
//   Linn Thant       the activity diagram (slide 5)
// Usage (inside this Presentation folder):  node build_design_eden_script.js [output.docx]
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, BorderStyle, Footer, PageNumber, HeadingLevel,
} = require("docx");

const OUT = process.argv[2] || path.join(__dirname, "..", "Design_Eden_Script.docx");
const NAVY = "14182B", GOLD = "8A6A22", MUTED = "6B6F80", CREAM = "F7F3E8", LINE = "D9D2BE";
const WPM = 130; // a calm speaking pace
const SLIDES = 6;

// ---------------------------------------------------------------------------
// The script, in speaking order. Each part: speaker, slides, topic, a list of [slide label, paragraphs],
// and the handover to the next speaker. Paing Htoo Kyaw speaks first and last.
// ---------------------------------------------------------------------------
const SPEAKERS = [
  {
    name: "Paing Htoo Kyaw", slides: "Slides 1 and 2", topic: "Introduction",
    parts: [
      ["Slide 1. Title", [
        "Good afternoon, Ajarn. We are Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung and Linn Thant, and today we " +
        "will present the system design of our project, a game called The Last Cipher of Eden.",
        "I will begin with a short overview of the project. Then each of my teammates will present one design " +
        "diagram: Kaung Htoo Tint will present the use case diagram, Htin Lin Aung the sequence diagram, and Linn " +
        "Thant the activity diagram. At the end, I will summarise what we have shown.",
      ]],
      ["Slide 2. The Project in Brief", [
        "The Last Cipher of Eden is a single-player 2D adventure quiz game. It is played offline, and it runs on " +
        "Windows and Android. The player helps the Coder rescue the Girl of Eden by answering programming questions.",
        "We made this game because learning a programming language in the usual, formal way can feel dull. A story " +
        "with a clear goal keeps the player motivated, and every answer matters: each wrong answer lets one more Bug " +
        "into her cell, and five Bugs end the game.",
        "The game has nine programming languages and four levels, from Beginner to Legend. Each language has " +
        "fifty-five questions, so there are four hundred and ninety-five questions in total, and after the Legend " +
        "level the player must fix a broken final program.",
        "Before publishing, we tested every part of the game. The real compilers checked every question, we played " +
        "every screen and ending with test checklists, and we tested the builds on other computers, on an Android " +
        "phone and with students.",
      ]],
    ],
    handover: "Now Kaung Htoo Tint will present the use case diagram.",
  },
  {
    name: "Kaung Htoo Tint", slides: "Slide 3", topic: "Use case diagram",
    parts: [
      ["Slide 3. Use Case Diagram", [
        "Thank you. The use case diagram shows what the player can do in the game. The player, on the left, is the " +
        "only actor, and the large frame is the boundary of our system. Each oval inside the frame is one use case, " +
        "and there are seventeen in total.",
        "The ten use cases in the left column are connected directly to the player. The player can start an " +
        "adventure, answer a question, fix the final program, pause and resume the game, view How to Play, turn the " +
        "sound on or off, try again, return to the main menu and exit the game.",
        "The use cases on the right are linked by two kinds of dotted arrows. A black include arrow means that the " +
        "step always happens. Start Adventure always includes reading the story and briefing and choosing a " +
        "programming language. Answer Question always includes the warning card that shows the question type and " +
        "the time limit, and Fix Final Program always includes a story scene.",
        "A gold extend arrow means that the step happens only in some cases. Use Hint extends Answer Question only in " +
        "the Professional and Legend levels, and it also extends Fix Final Program once. Receive Map Reward extends " +
        "Answer Question only after the last question of a level. Finally, Leave Adventure extends Pause Game, " +
        "because the player can leave only from the pause screen.",
      ]],
    ],
    handover: "Next, Htin Lin Aung will show how one answer travels through our code, in the sequence diagram.",
  },
  {
    name: "Htin Lin Aung", slides: "Slide 4", topic: "Sequence diagram",
    parts: [
      ["Slide 4. Sequence Diagram: Answering a Question", [
        "Thank you. This sequence diagram shows what happens when the player answers one question, which is the core " +
        "loop of the game. Across the top are the player and four parts of our code: QuestionUI, the screen; the " +
        "GameManager; the GameSession, which holds the rules; and the BugCell, which counts the Bugs in her cell. " +
        "Time runs from top to bottom. A solid black arrow is a call, and a dashed gold arrow is a reply.",
        "After the warning card, the player presses Ready. QuestionUI calls BeginQuestion on the GameManager, which " +
        "passes it to the GameSession, and the timer starts. QuestionUI then shows the question, the code and the " +
        "four answers.",
        "When the player chooses an answer, QuestionUI sends SubmitAnswer to the GameManager, and the GameManager " +
        "passes it to the GameSession. The GameSession checks the answer. If it is wrong, it calls AddBug on the " +
        "BugCell; if it is right, it calls AddCorrect, and three correct answers in a row drive one Bug out. If the " +
        "time runs out, the GameManager reports it to the GameSession, and it counts as a wrong answer.",
        "The GameSession replies with an AnswerResult. The GameManager announces it with the AnswerResolved event, " +
        "and QuestionUI shows the result, the explanation and the reaction of the Byte Spider or the Coder.",
        "The important point is that the screen never changes the rules itself. It only passes the player's choice " +
        "on. The rules are plain C# with no Unity code, so we can test them on their own.",
      ]],
    ],
    handover: "Now Linn Thant will present the activity diagram, which shows the whole game.",
  },
  {
    name: "Linn Thant", slides: "Slide 5", topic: "Activity diagram",
    parts: [
      ["Slide 5. Activity Diagram: The Whole Game", [
        "Thank you. The activity diagram shows the whole game from start to end. Each rounded box is an action, and " +
        "each gold diamond is a decision.",
        "The game starts at the black circle. The player goes from the main menu to the briefing and chooses one of " +
        "the nine languages. The Bugs are set to zero, and the first level, Beginner, begins.",
        "Each level draws its questions at random. For every question, the player sees the warning card, the " +
        "question and the timer. At the first decision, the game asks whether the answer is correct. If it is, the " +
        "streak grows, and three correct answers in a row remove one Bug. If it is wrong, one Bug is added, and if " +
        "there are now five Bugs, the game is over.",
        "While the level still has questions, the loop goes back to the next warning card. When the level is " +
        "finished, the Treasure Map appears. If the Legend level is not yet done, the game moves to the next level.",
        "After the Legend level, the Overlord appears in the dark and gives the player the broken program. The player " +
        "may make three wrong fixes. There are three possible results: victory, when every error is fixed and the " +
        "cell opens; the bad ending, after the fourth wrong fix; and game over, when five Bugs are in her cell. Every " +
        "ending offers Main Menu or Try Again.",
      ]],
    ],
    handover: "Paing Htoo Kyaw will now close our presentation with a summary.",
  },
  {
    name: "Paing Htoo Kyaw", slides: "Slide 6", topic: "Summary",
    parts: [
      ["Slide 6. Summary", [
        "Thank you. To sum up, we built a complete adventure quiz game in nine languages, with four hundred and " +
        "ninety-five checked questions, and we have tested it on other computers, on Android and with students.",
        "Our three diagrams describe its design. The use case diagram showed what the player can do, the sequence " +
        "diagram showed how one answer travels through our code, and the activity diagram showed the whole game, " +
        "from the main menu to the endings.",
        "Thank you for your attention. We are happy to answer your questions.",
      ]],
    ],
    handover: null,
  },
];

// ---------------------------------------------------------------------------
const words = (t) => t.split(/\s+/).filter(Boolean).length;
SPEAKERS.forEach((sp) => {
  sp.words = sp.parts.reduce((n, [, ps]) => n + ps.reduce((m, p) => m + words(p), 0), 0) + (sp.handover ? words(sp.handover) : 0);
  sp.secs = Math.round((sp.words / WPM) * 60 / 15) * 15; // to the nearest 15 seconds
});
const totalWords = SPEAKERS.reduce((n, s) => n + s.words, 0);
const totalSecs = SPEAKERS.reduce((n, s) => n + s.secs, 0);
const mmss = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;

const border = { style: BorderStyle.SINGLE, size: 4, color: LINE };
const borders = { top: border, bottom: border, left: border, right: border };
function cell(text, w, opts = {}) {
  return new TableCell({
    borders, width: { size: w, type: WidthType.DXA },
    shading: opts.head ? { fill: NAVY, type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    children: [new Paragraph({ alignment: opts.align, children: [new TextRun({ text, bold: !!opts.bold || !!opts.head,
      color: opts.head ? "FFFFFF" : NAVY, size: 22 })] })],
  });
}

const cols = [2600, 1700, 3826, 900]; // sums to 9026 (A4 width minus 1" margins)
const order = new Table({
  width: { size: 9026, type: WidthType.DXA }, columnWidths: cols,
  rows: [
    new TableRow({ tableHeader: true, children: [cell("Speaker", cols[0], { head: true }), cell("Slides", cols[1], { head: true }),
      cell("Topic", cols[2], { head: true }), cell("Time", cols[3], { head: true, align: AlignmentType.CENTER })] }),
    ...SPEAKERS.map((s, i) => new TableRow({ children: [cell(`${i + 1}. ${s.name}`, cols[0], { bold: true }),
      cell(s.slides, cols[1]), cell(s.topic, cols[2]), cell(mmss(s.secs), cols[3], { align: AlignmentType.CENTER })] })),
    new TableRow({ children: [cell("Total", cols[0], { bold: true }), cell(SLIDES + " slides", cols[1]), cell("", cols[2]),
      cell(mmss(totalSecs), cols[3], { bold: true, align: AlignmentType.CENTER })] }),
  ],
});

const body = (text) => new Paragraph({ spacing: { after: 160, line: 312 }, children: [new TextRun({ text, size: 24, color: NAVY })] });
const slideLabel = (text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)] });
const handover = (text) => new Paragraph({
  spacing: { before: 120, after: 160, line: 312 },
  shading: { fill: CREAM, type: ShadingType.CLEAR, color: "auto" },
  border: { left: { style: BorderStyle.SINGLE, size: 18, color: "C9A24B", space: 8 } },
  indent: { left: 160 },
  children: [new TextRun({ text: "Handover: ", bold: true, size: 24, color: GOLD }), new TextRun({ text, size: 24, color: NAVY })],
});

const children = [
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun("The Last Cipher of Eden")] }),
  new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: "Presentation Script: System Design", size: 30, color: GOLD })] }),
  new Paragraph({ spacing: { after: 320 }, children: [new TextRun({ text:
    `DTI413 Innovation Project, Kasem Bundit University. Four speakers, about ${Math.round((totalSecs + 60) / 60)} minutes ` +
    "with the slide changes, " +
    "for the slides in Design_Eden.pptx.", size: 22, color: MUTED })] }),
  new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("Running order")] }),
  order,
  new Paragraph({ spacing: { before: 200, after: 120 }, children: [new TextRun({ text:
    `Times are the speaking time at a calm pace of ${WPM} words per minute (${totalWords} words in total); pauses and ` +
    "slide changes add about a minute. Each speaker's part " +
    "starts on a new page, so it can be printed on its own. Paing Htoo Kyaw speaks first and last. Each speaker " +
    "moves to the next slide when starting a new slide section.", size: 22, color: MUTED })] }),
];

SPEAKERS.forEach((sp, i) => {
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true,
    children: [new TextRun(`Part ${i + 1}: ${sp.name}`)] }));
  children.push(new Paragraph({ spacing: { after: 240 }, children: [new TextRun({
    text: `${sp.slides}  |  ${sp.topic}  |  about ${mmss(sp.secs)}`, size: 22, color: MUTED })] }));
  sp.parts.forEach(([label, ps]) => { children.push(slideLabel(label)); ps.forEach((p) => children.push(body(p))); });
  if (sp.handover) children.push(handover(sp.handover));
});

const doc = new Document({
  creator: "Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant",
  title: "The Last Cipher of Eden - Design Presentation Script",
  styles: {
    default: { document: { run: { font: "Calibri", size: 24, color: NAVY } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: "Cambria", size: 48, bold: true, color: NAVY },
        paragraph: { spacing: { before: 0, after: 80 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Cambria", size: 34, bold: true, color: NAVY }, paragraph: { spacing: { before: 240, after: 80 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Cambria", size: 26, bold: true, color: GOLD }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [
      new TextRun({ text: "The Last Cipher of Eden  |  Presentation Script  |  ", size: 18, color: MUTED }),
      new TextRun({ children: [PageNumber.CURRENT], size: 18, color: MUTED })] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(OUT, buf);
  console.log("written", OUT);
  SPEAKERS.forEach((s) => console.log(`${s.name}: ${s.words} words, ${mmss(s.secs)}`));
  console.log(`Total: ${totalWords} words, ${mmss(totalSecs)}`);
});
