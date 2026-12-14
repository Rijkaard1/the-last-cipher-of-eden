// Builds The_Last_Cipher_of_Eden_Presentation_Script.docx: the spoken script for the 4-person,
// 10-minute presentation of The_Last_Cipher_of_Eden_Design.pptx (26 slides).
// Usage (inside this Presentation folder):  node build_script_doc.js [output.docx]
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, BorderStyle, Footer, PageNumber, HeadingLevel,
} = require("docx");

const OUT = process.argv[2] || path.join(__dirname, "..", "The_Last_Cipher_of_Eden_Presentation_Script.docx");
const NAVY = "14182B", GOLD = "8A6A22", MUTED = "6B6F80", CREAM = "F7F3E8", LINE = "D9D2BE";
const WPM = 130; // a calm speaking pace

// ---------------------------------------------------------------------------
// The script. Each speaker: name, slides, a list of [slide label, paragraphs], and the handover.
// ---------------------------------------------------------------------------
const SPEAKERS = [
  {
    name: "Paing Htoo Kyaw", slides: "Slides 1 to 5", topic: "Introduction, story and characters",
    parts: [
      ["Slide 1. Title", [
        "Good afternoon, Ajarn. Today we will present our project, a game called The Last Cipher of Eden. The game " +
        "is played offline, and it runs on Windows and Android, but not yet on macOS or iOS.",
        "We made this game because learning programming languages in the usual, formal way can be boring. Our game " +
        "makes learning fun and fresh, so learners do not get bored easily and stay interested. So, let us get started.",
      ]],
      ["Slide 2. About the Game", [
        "The Last Cipher of Eden is a 2D adventure game in which the player helps the Coder, the main character, by " +
        "solving programming questions at every level. There are four levels of difficulty: Beginner, Amateur, " +
        "Professional and Legend. As the difficulty increases, the number of questions and the time allowed for each " +
        "question decrease.",
        "There are nine languages: Python, C++, Java, JavaScript, PHP, TypeScript, C#, SQL and Rust. Each language has " +
        "fifty-five questions, which are shuffled in every play, so there are four hundred and ninety-five questions " +
        "in total. After the Legend level, the player must fix the final program.",
        "Before publishing, we tested every part of the game. We played and checked every sound in Unity with a " +
        "sound checklist. A rules test and the real compilers checked all the questions. We played every screen and " +
        "ending with test checklists, and we tested the builds on other computers, on an Android phone and with students.",
      ]],
      ["Slide 3. The Story", [
        "Let me now present the story. It is about a boy called the Coder, who wants to save the girl he loves, the " +
        "Girl of Eden. She is locked in a cell by the Byte Spiders, the Bugs led by the Overlord.",
        "First, the Coder must pass every level. Then he moves on to the final program, and fixing it wins the game. " +
        "If he cannot fix the final program, or if he loses during one of the levels, the game is over.",
      ]],
      ["Slide 4. The Coder and the Girl of Eden", [
        "Now let me introduce our two heroes. On the left is the Coder, the main character and the player's guide. " +
        "He wears a gold hoodie with the cipher-wheel emblem of our logo, and he carries a laptop under his arm.",
        "The Coder has eight faces on one body: normal, sad, worried, happy, serious, panicking, confident and " +
        "crying. This lets him react to everything the player does. He tells the story in the briefing, praises the " +
        "player after three correct answers in a row, walks along the Treasure Map after each level, and throws the " +
        "white power ball at the Overlord at the end.",
        "On the right is the Girl of Eden. She wears a gold headband and a cream dress, and she holds a red apple. " +
        "She is held prisoner by the Bugs, and the player sees her in her cell before every level, so the player " +
        "always knows what is at stake. When the game is won, her cell opens and the two of them hug under a red heart.",
      ]],
      ["Slide 5. The Byte Spider and the Overlord", [
        "These are the enemies. On the left is the Byte Spider, one of the Bugs that fill her cell. It has one red " +
        "eye and gold circuit lines on its body. After every wrong answer, it drops down on its web and warns the " +
        "player, and the small Byte Spiders in the bug counter show how many Bugs are in her cell. On the language " +
        "screen, a Byte Spider even runs away when the player taps it.",
        "On the right is the Overlord, the Boss Bug and the master of every Bug. He wears a crown of circuit spikes " +
        "and has three red eyes. After the Legend level, he appears in the dark, gives the Coder the broken final " +
        "program, and warns the player after each mistake. When the Coder wins, the power ball hits him, and the " +
        "injured Overlord gives up the passcode.",
        "We drew every character ourselves as SVG code, in the colours of our logo, so that they all look as if they " +
        "belong to the same world.",
      ]],
    ],
    handover: "Now Kaung Htoo Tint will explain how the game is played.",
  },
  {
    name: "Kaung Htoo Tint", slides: "Slides 6 to 9", topic: "How the game is played",
    parts: [
      ["Slide 6. How an Adventure Works", [
        "Thank you. An adventure starts at the main menu. The Coder gives a short briefing, and the player chooses " +
        "one of nine languages for the whole adventure. Then come four levels, the final challenge and one of three " +
        "endings.",
        "Inside each level, the same loop repeats: a warning card, the question with its timer, and the result. After " +
        "each level, the Treasure Map leads to the next one.",
      ]],
      ["Slide 7. Four Levels", [
        "The levels become harder as the player goes on: from twelve questions with forty seconds each in Beginner, " +
        "down to five questions with twenty seconds in Legend. From the Professional level, the player can open one " +
        "hint for each question. Each level draws a new random mix from a larger pool, and there are six question types.",
      ]],
      ["Slide 8. The Bug Cell", [
        "Instead of a score, we use the Bug cell. A wrong answer, or running out of time, adds a Bug to her cell. " +
        "Three correct answers in a row drive one Bug out. Five Bugs mean game over, so the player must think " +
        "carefully instead of guessing.",
      ]],
      ["Slide 9. The Final Challenge and Three Endings", [
        "After the Legend level, the Overlord gives a broken program in the chosen language, with four errors. The " +
        "player clicks a wrong line and chooses one of four fixes. Three wrong fixes are allowed; the fourth leads to " +
        "the bad ending. When every error is fixed, the passcode appears and the player reaches the victory.",
      ]],
    ],
    handover: "Htin Lin Aung will now show the game screens, the look and the sound.",
  },
  {
    name: "Htin Lin Aung", slides: "Slides 10 to 20", topic: "Game screens, look and sound",
    parts: [
      ["Slide 10. The Briefing", [
        "Thank you. Here are the real screens of the game. The adventure begins with a briefing told by the " +
        "characters: the story, how it works, and a warning from the Byte Spider.",
      ]],
      ["Slide 11. Starting the Adventure", [
        "Next, the player chooses a language, and each level begins with its rules and her cell.",
      ]],
      ["Slide 12. Answering Questions", [
        "Before each question, a warning card shows the type and the time. A wrong answer brings the Byte Spider down, " +
        "and three correct answers make the Coder praise the player.",
      ]],
      ["Slide 13. Between Levels", [
        "After each level, the Coder walks along the Treasure Map. After the Legend level, he believes that Eden is " +
        "saved, until the screen goes dark.",
      ]],
      ["Slide 14. The Final Challenge", [
        "The Overlord appears and gives the broken program, which the player fixes line by line.",
      ]],
      ["Slide 15. Defeating the Overlord", [
        "When the program is repaired, the Coder throws a white power ball, and the Overlord is defeated.",
      ]],
      ["Slide 16. The Rescue", [
        "In the Firewall Dungeon, the Coder types the passcode, the cell opens, and they hug under a red heart.",
      ]],
      ["Slide 17. Victory: She Is Free", [
        "Finally, the victory screen shows the passcode, the results, and the choice of Main Menu or Try Again.",
      ]],
      ["Slide 18. The Look", [
        "Every screen uses the colours of our logo and three fonts: Orbitron for titles, Chakra Petch for text, and " +
        "JetBrains Mono for code.",
      ]],
      ["Slide 19. Sound Effects", [
        "The game has twenty-nine sound effects, for the buttons, the answers, the timer, the story and the battle. " +
        "Our own Python script made every one of them, even the voices, so nothing was downloaded. Let us listen to " +
        "a few of them.",
      ]],
      ["Slide 20. Music", [
        "The four music pieces grow with the difficulty: calm for the first levels, darker for Legend, and drums for " +
        "the final challenge.",
      ]],
    ],
    handover: "Linn Thant will now present the system design and close our presentation.",
  },
  {
    name: "Linn Thant", slides: "Slides 21 to 26", topic: "System design and summary",
    parts: [
      ["Slide 21. Use Case Diagram", [
        "Thank you. In the use case diagram, the player is the only actor, with seventeen use cases, such as starting " +
        "an adventure, answering a question, fixing the final program and pausing the game.",
      ]],
      ["Slide 22. Activity Diagram", [
        "The activity diagram shows the whole game from start to end: the levels, the Bug cell, the final challenge, " +
        "and the three endings, each of which offers Main Menu or Try Again.",
      ]],
      ["Slide 23. Sequence Diagram", [
        "This sequence diagram shows how a question is answered. The screen sends the player's choice to the " +
        "GameManager, the GameSession checks it and updates the BugCell, and the result returns to the screen.",
      ]],
      ["Slide 24. Class Design", [
        "Our code has twenty-six C# scripts in three layers: the screens, the game manager and the game rules. The " +
        "rules are plain C# without Unity, so we can test them on their own. Every number is in GameRules.cs, and " +
        "every word is in GameText.cs.",
      ]],
      ["Slide 25. The Question Bank", [
        "For each language, a Python script runs every code answer with the real compiler or runtime, such as javac " +
        "for Java and g++ for C++. A question file is saved only when every check passes, so all four hundred and " +
        "ninety-five questions have been checked.",
      ]],
      ["Slide 26. Summary", [
        "To sum up, we built a complete adventure quiz game in nine languages, with four hundred and ninety-five " +
        "checked questions, four characters, story scenes and thirty-three sounds, and we have tested it on other " +
        "computers and with students.",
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
    new TableRow({ children: [cell("Total", cols[0], { bold: true }), cell("26 slides", cols[1]), cell("", cols[2]),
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
  new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: "Presentation Script: Game and System Design", size: 30, color: GOLD })] }),
  new Paragraph({ spacing: { after: 320 }, children: [new TextRun({ text:
    `DTI413 Innovation Project, Kasem Bundit University. Four speakers, about ${Math.round((totalSecs + 60) / 60)} minutes ` +
    "with the slide changes, " +
    "for the slides in The_Last_Cipher_of_Eden_Design.pptx.", size: 22, color: MUTED })] }),
  new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("Running order")] }),
  order,
  new Paragraph({ spacing: { before: 200, after: 120 }, children: [new TextRun({ text:
    `Times are the speaking time at a calm pace of ${WPM} words per minute (${totalWords} words in total); pauses and ` +
    "slide changes add about a minute. Each speaker's part " +
    "starts on a new page, so it can be printed on its own (Speakers 1 and 3 have two pages each). Each speaker moves to the next slide when starting a new " +
    "slide section.", size: 22, color: MUTED })] }),
];

SPEAKERS.forEach((sp, i) => {
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true,
    children: [new TextRun(`Speaker ${i + 1}: ${sp.name}`)] }));
  children.push(new Paragraph({ spacing: { after: 240 }, children: [new TextRun({
    text: `${sp.slides}  |  ${sp.topic}  |  about ${mmss(sp.secs)}`, size: 22, color: MUTED })] }));
  sp.parts.forEach(([label, ps]) => { children.push(slideLabel(label)); ps.forEach((p) => children.push(body(p))); });
  if (sp.handover) children.push(handover(sp.handover));
});

const doc = new Document({
  creator: "Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant",
  title: "The Last Cipher of Eden - Presentation Script",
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
