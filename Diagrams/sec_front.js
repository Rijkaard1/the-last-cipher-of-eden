// Cover, contents, "About these diagrams" and "Rules the diagrams refer to".
const fs = require("fs");
const path = require("path");

module.exports = function (L) {
  const { D, p, bullets, h1, h2, h3, note, table, figures, NAVY, GOLD, GOLDLINE, SLATE, FONT } = L;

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
    center([new D.TextRun({ text: "Use case, sequence, activity and class diagrams, each with a full explanation", size: 24, color: SLATE })], 900),
    center([new D.TextRun({ text: "DTI413 Innovation Project", size: 24, color: NAVY })], 40),
    center([new D.TextRun({ text: "Digital Technology Innovation, Faculty of Science and Technology", size: 22, color: SLATE })], 40),
    center([new D.TextRun({ text: "Kasem Bundit University", size: 22, color: SLATE })], 360),
    center([new D.TextRun({ text: "Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant", size: 22, color: NAVY })], 360),
    center([new D.TextRun({ text: "17 December 2026", size: 22, color: SLATE })], 0),
  ];

  // built last, when every figure of the document is known
  const contents = () => [
    new D.Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, keepNext: true,
      border: { bottom: { style: D.BorderStyle.SINGLE, size: 12, color: GOLDLINE, space: 6 } },
      children: [new D.TextRun({ text: "Contents", bold: true, size: 38, color: NAVY })] }),
    new D.TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-2" }),
    new D.Paragraph({ spacing: { before: 300, after: 100 }, keepNext: true, children: [new D.TextRun({ text: "List of diagrams", bold: true, size: 26, color: NAVY })] }),
    ...table(["Figure", "Diagram"], figures.map((f) => [String(f.no), f.caption]), [1, 9], { center: [0] }),
  ];

  // ---------- 1 About these diagrams ----------
  const about = [
    h1("1  About These Diagrams"),
    h2("1.1  Purpose of this document"),
    p("This document contains only the design diagrams of **The Last Cipher of Eden**, a single-player, offline 2D adventure quiz game for " +
      "Windows and Android, made with Unity 6 and C#. Every diagram is shown as a picture and is followed by a full explanation: what it " +
      "shows, how to read it, a table of every element in it, and the part of the code that it describes."),
    p("The diagrams answer four different questions about the game:"),
    ...bullets([
      "**Use case diagram:** what can the player do?",
      "**Sequence diagrams:** which parts of the game talk to each other, and in which order, when the player does something?",
      "**Activity diagram:** what is the whole flow of the game, from the main menu to every ending?",
      "**Class diagrams:** which classes make up the code, what does each class hold and do, and how are the classes connected?",
    ]),
    h2("1.2  The diagrams in this document"),
    ...table(["No.", "Diagram", "Type", "What it shows", "Section"], [
      ["1", "Use Case Diagram", "Use case", "The 17 use cases of the player, and how they include or extend each other", "3"],
      ["2", "Start Adventure and Choose Language", "Sequence", "From the main menu, through the briefing and the language choice, to the first level", "4.2"],
      ["3", "Answer a Question", "Sequence", "One question: warning card, timer, hint, answer, Bug cell, result and reactions", "4.3"],
      ["4", "Final Challenge and the Endings", "Sequence", "The Overlord's program, fixing it line by line, and the victory, bad ending and game over", "4.4"],
      ["5", "Pause, Resume and Leave the Adventure", "Sequence", "How the game stops, continues, or is left", "4.5"],
      ["6", "Whole Game Flow", "Activity", "Every step and decision of the game, shown in five stages", "5"],
      ["7", "Game Rules (Eden.Core)", "Class", "The rules of the game: session, Bug cell, timer, questions and the final challenge", "6.1"],
      ["8", "Screens and Unity (Eden.Game and Eden.UI)", "Class", "The manager, the screens, the story scenes, the sound and the helpers", "6.2"],
    ], [0.6, 3.2, 1.2, 6, 1], { caption: "The eight diagrams", center: [0, 4] }),
    p("The activity diagram and the two class diagrams are large. To keep every word readable on a printed page, each of them is drawn here " +
      "as several focused views (five stages of the activity diagram, five views of the class diagrams). The complete diagrams are in " +
      "Appendix A; they are sharp pictures that can be enlarged on a screen."),
    h2("1.3  How the diagrams were made and checked"),
    ...bullets([
      "The diagrams are written as Mermaid code in the file `Eden_Design_Diagrams.md`. The pictures in this document are drawn from that code, " +
        "so the document and the file always agree.",
      "On 17 December 2026, every class, enumeration and member in the class diagrams was checked against the C# code in " +
        "`TheLastCipherOfEden/Assets/Scripts`. All of them exist in the code. Two items that were added to the game after the diagrams were first made (the `ShooSpider` class and the " +
        "`SpiderScurry` sound), and four fields of `Beat` that were missing, have now been added to the class diagram.",
      "The views of the activity diagram and the class diagrams use the same wording and the same members as the complete diagrams.",
    ]),
    h2("1.4  How to read the diagrams"),
    h3("Use case diagram"),
    ...table(["Symbol", "Meaning"], [
      ["Rounded box with a thick border (Player)", "The **actor**: the person who uses the game."],
      ["Rounded box (for example Answer Question)", "A **use case**: something the player can do, or a step that belongs to it."],
      ["Large frame with the name of the game", "The **system boundary**: everything inside it is part of the game."],
      ["Solid line from the actor", "**Association**: the player starts this use case directly."],
      ["Dotted arrow labelled `include`", "The use case at the start of the arrow **always** uses the use case at the end. Example: Start Adventure always includes Choose Programming Language."],
      ["Dotted arrow labelled `extend`", "The use case at the start of the arrow is an **optional extra** of the use case at the end. It happens only in some cases. Example: Use Hint extends Answer Question."],
    ], [4, 6]),
    h3("Sequence diagram"),
    ...table(["Symbol", "Meaning"], [
      ["Box at the top with a vertical line below it", "A **participant** (a person or a part of the game) and its **lifeline**. Time runs from top to bottom."],
      ["Solid arrow", "A **message** or call: one participant asks another to do something."],
      ["Dashed arrow", "A **reply** or result sent back, or something shown to the player."],
      ["Arrow that returns to the same lifeline", "A participant does something by itself (for example, the Bug cell removes a Bug)."],
      ["Frame labelled `loop`", "The messages inside are **repeated** while the condition in brackets is true."],
      ["Frame labelled `opt`", "The messages inside happen **only if** the condition in brackets is true."],
      ["Frame labelled `alt`", "**One of several alternatives**. The dashed line splits the alternatives; each has its own condition in brackets."],
    ], [4, 6]),
    h3("Activity diagram"),
    ...table(["Symbol", "Meaning"], [
      ["Small circle labelled Start or End", "Where the flow begins or ends."],
      ["Rectangle", "A step: something the game or the player does."],
      ["Diamond with a question", "A **decision**. Each arrow leaving it is labelled with one possible answer."],
      ["Arrow", "The order of the steps."],
      ["Small circle with a letter or code (A1, A2, B, C, E, F, G, M, Q)", "An **on-page connector**: where one stage continues in another stage. The same letter appears at the end of one stage and at the start of the next."],
    ], [4, 6]),
    h3("Class diagram"),
    ...table(["Symbol", "Meaning"], [
      ["Box with three parts", "A **class**: its name, its attributes (data it holds) and its methods (what it can do)."],
      ["`+` and `-` in front of a member", "`+` is public (other classes may use it); `-` is private (only the class itself uses it)."],
      ["Underlined member, or `$`", "A **static** member: it belongs to the class itself, not to one object."],
      ["`<<enumeration>>`, `<<static>>`", "An **enumeration** (a fixed list of values) and a **static class** (only static members)."],
      ["Solid arrow with an open head", "**Association**: one class knows and uses the other."],
      ["Line with a filled diamond", "**Composition**: the class at the diamond owns the other class as a part. The part cannot exist without it."],
      ["Line with an empty diamond", "**Aggregation**: the class at the diamond holds the other class, but the other class can also exist alone."],
      ["Dotted arrow", "**Dependency**: one class uses another for a moment, for example to listen to its events or to return it."],
      ["Numbers such as `1`, `0..1`, `many`", "**Multiplicity**: how many objects take part in the relation."],
    ], [4, 6]),
  ];

  // ---------- 2 Rules ----------
  const rules = [
    h1("2  Rules the Diagrams Refer To"),
    p("Several diagrams show the same few rules. They are collected here once, so that the explanations in the next sections can stay short. " +
      "Every number is stored in one place in the code, `GameRules.cs`."),
    h2("2.1  The numbers of the game"),
    ...table(["Rule", "Value", "Where it applies"], [
      ["Bugs that end the game", "**5**", "In every level and in the final challenge, five Bugs in her cell mean game over and all progress is lost (`GameRules.MaxBugs`)."],
      ["Correct answers in a row that remove a Bug", "**3**", "Only while there is a Bug in the cell; then the streak starts again at 0 (`StreakToRemoveBug`)."],
      ["Wrong fixes allowed in the final challenge", "**3**", "The fourth wrong fix ends the challenge with the bad ending (`MaxFinalMistakes`)."],
      ["Hints in the final challenge", "**1**", "One free hint; it turns a line that still has an error gold and shows a clue (`FinalHints`)."],
      ["Levels", "**4**", "Beginner, Amateur, Professional and Legend, played in this order (`LevelCount`)."],
      ["Programming languages", "**9**", "Python, Java, C#, JavaScript, TypeScript, C++, Rust, SQL and PHP. One language is chosen for the whole adventure."],
      ["Questions per language", "**55**", "17 + 15 + 13 + 10 questions in the four pools; 495 questions in all."],
      ["Question types", "**6**", "Multiple choice, find the error, correct module or import, correct loop, correct data structure, and quick question."],
    ], [3.3, 1, 6.7], { caption: "The rules of the game" }),
    h2("2.2  The four levels"),
    ...table(["Level", "Questions in one play", "Questions in the pool", "Time for each question", "Hint"], [
      ["Beginner", "12", "17", "40 seconds", "No"],
      ["Amateur", "10", "15", "30 seconds", "No"],
      ["Professional", "8", "13", "25 seconds", "One for each question"],
      ["Legend", "5", "10", "20 seconds", "One for each question"],
    ], [2, 2, 2, 2, 2.4], { caption: "Questions, time and hints of each level", center: [1, 2, 3] }),
    p("At the start of each level the game shuffles the pool of that level and draws the number of questions for one play (12, 10, 8 or 5), " +
      "so every play gets a different mix. One play therefore has 35 questions before the final challenge."),
    h2("2.3  The Bug cell"),
    p("The Bug cell replaces a score. Her cell shows how many Bugs (Byte Spiders) are in it, from 0 to 5."),
    ...bullets([
      "A **wrong answer**, or **running out of time**, adds 1 Bug and sets the streak of correct answers to 0.",
      "A **correct answer** adds 1 to the streak. When the streak reaches 3 and there is at least 1 Bug in the cell, 1 Bug is removed and the streak starts again at 0.",
      "Bugs **stay in the cell from level to level**. At **5 Bugs** the game is over.",
      "In the final challenge, clicking a line that has no error also adds 1 Bug.",
    ]),
    h2("2.4  The final challenge"),
    ...bullets([
      "After the Legend level, the Overlord gives a program with four errors, in the language that the player chose.",
      "The player clicks a line. If the line has an error, four possible fixes are shown; if it has no error, 1 Bug is added to the cell.",
      "A right fix turns the line green. A wrong fix is a **mistake**. Three mistakes are allowed; the **fourth** wrong fix leads to the bad ending.",
      "When every error is fixed, the program prints the **passcode** (for example HOPE-5040 for Python) and the player reaches the victory.",
    ]),
    h2("2.5  The three endings"),
    ...table(["Ending", "When it happens"], [
      ["**Victory**", "Every error of the final program is fixed. The Coder throws the power ball, the Overlord gives the passcode, the cell opens and the two hug."],
      ["**Bad ending**", "The fourth wrong fix in the final challenge. The Coder cries and the cipher is sealed."],
      ["**Game over**", "Five Bugs in her cell, in any level or in the final challenge. All progress is lost."],
    ], [2, 8]),
    p("Every ending screen offers **Main Menu** and **Try Again**. Try Again starts a new adventure in the same language."),
    h2("2.6  Pause"),
    p("The Pause button or the Esc key works on every screen of an adventure that is still going. The timer stops and the screen behind is covered. " +
      "Resume goes on from the same place, and it starts the timer again only if the timer was running before the pause."),
  ];

  return { cover, contents, body: [...about, ...rules] };
};
