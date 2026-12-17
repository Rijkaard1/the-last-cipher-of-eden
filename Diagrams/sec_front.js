// Cover, contents, "About these diagrams" and "Rules the diagrams refer to" (short version).
const fs = require("fs");
const path = require("path");

module.exports = function (L) {
  const { D, p, bullets, h1, h2, note, table, NAVY, GOLD, GOLDLINE, SLATE } = L;

  // ---------- cover and contents ----------
  const logo = new D.ImageRun({ type: "png", data: fs.readFileSync(path.join(__dirname, "..", "Logo", "eden_logo_512.png")),
    transformation: { width: 150, height: 150 }, altText: { title: "Logo", description: "The Cipher Wheel logo of The Last Cipher of Eden", name: "logo" } });
  const center = (children, after = 120) => new D.Paragraph({ alignment: D.AlignmentType.CENTER, spacing: { after }, children });
  const cover = [
    center([], 1500),
    center([logo], 360),
    center([new D.TextRun({ text: "The Last Cipher of Eden", bold: true, size: 64, color: NAVY })], 80),
    center([new D.TextRun({ text: "Design Diagrams", size: 44, color: GOLD })], 240),
    new D.Paragraph({ alignment: D.AlignmentType.CENTER, spacing: { after: 360 },
      border: { bottom: { style: D.BorderStyle.SINGLE, size: 18, color: GOLDLINE, space: 14 } }, children: [] }),
    center([new D.TextRun({ text: "Use case, sequence, activity and class diagrams, each with an explanation", size: 24, color: SLATE })], 900),
    center([new D.TextRun({ text: "DTI413 Innovation Project", size: 24, color: NAVY })], 40),
    center([new D.TextRun({ text: "Digital Technology Innovation, Faculty of Science and Technology", size: 22, color: SLATE })], 40),
    center([new D.TextRun({ text: "Kasem Bundit University", size: 22, color: SLATE })], 360),
    center([new D.TextRun({ text: "Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant", size: 22, color: NAVY })], 360),
    center([new D.TextRun({ text: "17 December 2026", size: 22, color: SLATE })], 0),
  ];

  const contents = () => [
    new D.Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, keepNext: true,
      border: { bottom: { style: D.BorderStyle.SINGLE, size: 12, color: GOLDLINE, space: 6 } },
      children: [new D.TextRun({ text: "Contents", bold: true, size: 38, color: NAVY })] }),
    new D.TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-2" }),
  ];

  // ---------- 1 About these diagrams ----------
  const about = [
    h1("1  About These Diagrams"),
    p("This document contains only the design diagrams of **The Last Cipher of Eden**, a single-player, offline 2D adventure quiz game for Windows and Android, " +
      "made with Unity 6 and C#. Each diagram is shown as a picture, followed by an explanation of what it shows and how the code follows it. " +
      "The pictures are drawn from the Mermaid code in `Eden_Design_Diagrams.md`, and the class diagrams were checked against the C# code on 17 December 2026."),
    h2("1.1  The diagrams"),
    ...table(["No.", "Diagram", "Type", "What it shows", "Section"], [
      ["1", "Use Case Diagram", "Use case", "The 17 use cases of the player, and how they include or extend each other", "3"],
      ["2", "Start Adventure and Choose Language", "Sequence", "From the main menu, through the briefing and the language choice, to the first level", "4.2"],
      ["3", "Answer a Question", "Sequence", "One question: warning card, timer, hint, answer, Bug cell, result and reactions", "4.3"],
      ["4", "Final Challenge and the Endings", "Sequence", "Fixing the Overlord's program line by line, and the three endings", "4.4"],
      ["5", "Pause, Resume and Leave the Adventure", "Sequence", "How the game stops, continues, or is left", "4.5"],
      ["6", "Whole Game Flow", "Activity", "Every step and decision of the game, shown in five stages", "5"],
      ["7", "Game Rules (Eden.Core)", "Class", "Session, Bug cell, timer, questions and the final challenge", "6.1"],
      ["8", "Screens and Unity (Eden.Game and Eden.UI)", "Class", "The manager, the screens, the story scenes, the sound and the helpers", "6.2"],
    ], [0.6, 3.2, 1.2, 6, 1], { caption: "The eight diagrams", center: [0, 4], size: 17 }),
    p("The activity diagram and the class diagrams are large, so each is drawn here as several focused views. The complete diagrams are in " +
      "`Eden_Design_Diagrams.html`, which draws them in one piece."),
    h2("1.2  How to read the diagrams"),
    ...table(["Diagram", "Symbol", "Meaning"], [
      ["Use case", "Rounded boxes; solid lines; dotted arrows `include` and `extend`", "The **actor** (`Player`) and the **use cases**; a solid line means the player starts it directly. `include`: the use case at the start **always** uses the one at the end. `extend`: it is an **optional extra** of the one at the end."],
      ["Sequence", "Box with a vertical line; solid and dashed arrows", "A **participant** and its lifeline (time runs downward); a **message** (solid) and a **reply** or something shown to the player (dashed)."],
      ["Sequence", "Frames `loop`, `opt`, `alt`", "Repeated while the condition is true; only if the condition is true; one of several alternatives, split by a dashed line."],
      ["Activity", "Circle, rectangle, diamond, arrow", "Start or end; a step; a **decision** with one labelled arrow for each answer; the order of the steps."],
      ["Activity", "Small circle with a letter (A1, A2, B, C, E, F, G, M, Q)", "An **on-page connector**: where one stage continues in another. The same letter ends one stage and starts the next."],
      ["Class", "Box with three parts; arrows and diamonds", "Class name, attributes and methods (`+` public, `-` private, `<<enumeration>>` a fixed list of values). Association: open arrow; composition: filled diamond (owns a part); aggregation: empty diamond (holds); dependency: dotted arrow (uses for a moment)."],
    ], [1.3, 3.5, 6.2], { caption: "Symbols of the diagrams", size: 17 }),
  ];

  // ---------- 2 Rules ----------
  const rules = [
    h1("2  Rules the Diagrams Refer To"),
    p("Several diagrams show the same rules. They are collected here once. Every number is stored in one place in the code, `GameRules.cs`."),
    ...table(["Rule", "Value", "Where it applies"], [
      ["Bugs that end the game", "**5**", "In every level and in the final challenge, five Bugs in her cell mean game over and all progress is lost."],
      ["Correct answers in a row that remove a Bug", "**3**", "Only while there is a Bug in the cell; then the streak starts again at 0."],
      ["Wrong fixes allowed in the final challenge", "**3**", "The fourth wrong fix ends the challenge with the bad ending."],
      ["Hints in the final challenge", "**1**", "One free hint: a line that still has an error turns gold and shows a clue."],
      ["Languages and questions", "**9**, **55**", "Python, Java, C#, JavaScript, TypeScript, C++, Rust, SQL and PHP; 55 questions for each (495 in all), in six question types."],
      ["Errors in each final program", "**4**", "The Overlord's program has four errors; fixing all of them reveals the passcode."],
    ], [3.3, 1.2, 6.5], { caption: "The numbers of the game", size: 17, center: [1] }),
    ...table(["Level", "Questions in one play", "Questions in the pool", "Time for each question", "Hint"], [
      ["Beginner", "12", "17", "40 seconds", "No"],
      ["Amateur", "10", "15", "30 seconds", "No"],
      ["Professional", "8", "13", "25 seconds", "One for each question"],
      ["Legend", "5", "10", "20 seconds", "One for each question"],
    ], [2, 2, 2, 2, 2.4], { caption: "The four levels", size: 17, center: [1, 2, 3] }),
    ...bullets([
      "**The Bug cell** replaces a score. A wrong answer, or running out of time, adds 1 Bug and sets the streak to 0. Three correct answers in a row remove 1 Bug (if there is one). " +
        "Bugs stay in the cell from level to level, and clicking a line without an error in the final challenge also adds 1 Bug.",
      "**Every play is different.** At the start of each level, the game shuffles the pool of that level and draws 12, 10, 8 or 5 questions.",
      "**Three endings:** victory (every error fixed), the bad ending (the fourth wrong fix) and game over (five Bugs). Each ending offers Main Menu and Try Again.",
      "**Pause** works on every screen of an adventure. The timer stops, and Resume starts it again only if it was running before the pause.",
    ], { size: 20 }),
  ];

  return { cover, contents, body: [...about, ...rules] };
};
