// Section 5: the activity diagram, in five stages (short version). Returns [{ orient, children }, ...].
module.exports = function (L) {
  const { p, bullets, h1, h2, h2pb, note, table, figure, figureBeside } = L;

  return [{ orient: "portrait", children: [
    h1("5  Activity Diagram"),
    p("The activity diagram shows the **whole flow of the game** as steps and decisions: from the main menu, through the briefing, the four levels and the final " +
      "challenge, to every ending, and back to the start. It shows the rules working together: the Bug cell, the streak, the timer, the hints and the three endings."),
    p("The complete diagram has more than forty steps, so it is shown here as **five stages**. Where one stage continues in another, both show a small circle with " +
      "the same letter (an on-page connector). The complete diagram, in one picture, is in `Eden_Design_Diagrams.html`."),
    ...table(["Stage", "Name", "What it covers", "Starts at", "Continues at"], [
      ["1", "Setup", "Main menu, briefing, language choice, the starting state", "Start, A1, A2", "B"],
      ["2", "Levels", "Drawing the questions; the Treasure Map; the next level or the final challenge", "B, M", "Q, C"],
      ["3", "Questions", "Answering the questions of one level, with the Bug cell and the streak", "Q", "M, E"],
      ["4", "Final program", "Fixing the Overlord's program line by line", "C", "E, F, G"],
      ["5", "Endings", "Game over, bad ending and victory; Main Menu or Try Again", "E, F, G", "A1, A2"],
    ], [0.8, 1.8, 6, 1.6, 1.6], { size: 17, center: [0, 3, 4] }),
    p("Connectors: **A1** back to the main menu; **A2** a new adventure in the same language; **B** start the first level; **Q** start the questions of a level; " +
      "**M** show the Treasure Map; **C** the final challenge; **E** game over (five Bugs); **F** the bad ending; **G** the victory.", { size: 19 }),
    h2("5.1  Stage 1: Setup"),
    p("The game starts at the main menu: the player can read the instructions, turn the sound on or off, leave, or begin an adventure. An adventure begins " +
      "with the briefing and the choice of one of nine languages. Then the game sets the starting state: no Bugs, a streak of 0, and the Beginner level. " +
      "**Try Again** (connector A2) comes straight to this state, with the same language.", { keepNext: true }),
    figure("09_activity_1_setup", "portrait", "Activity diagram, stage 1: Setup", { maxHmm: 105 }),
  ].flat() }, { orient: "portrait", children: [
    h2pb("5.2  Stage 2: Levels"),
    p("This stage links the levels together. At the start of each level the game draws its questions at random and introduces the level. After the last " +
      "question, the Treasure Map is shown, and the game moves on to the next level, or to the final challenge after the Legend level.", { keepNext: true }),
    ...figureBeside("10_activity_2_levels", "Activity diagram, stage 2: Levels", [
      ...bullets([
        "**Draw the questions:** the pool of the level is shuffled and 12, 10, 8 or 5 questions are drawn from 17, 15, 13 or 10.",
        "**Level introduction** with her cell and the Bugs that are in it; then connector **Q**.",
        "Connector **M:** **Treasure Map**, the Coder walks to the next stop.",
        "**Legend level completed?** Yes: connector **C**, the final challenge. No: the next level.",
        "**Next level is Professional?** Yes: a story scene first, in which the serious Coder explains that the last two levels are harder and that hints are now available.",
      ], { size: 19 }),
      note("Bugs are not touched here: they stay in the cell from level to level."),
    ], { leftShare: 0.34, maxHmm: 170 }),
    h2pb("5.3  Stage 3: Questions"),
    p("The loop that repeats for every question. It holds the main rules: the hint, the timer, the Bug cell and the streak.", { keepNext: true }),
    figure("11_activity_3_questions", "portrait", "Activity diagram, stage 3: Questions", { maxHmm: 195 }),
    note("A streak only counts while there is a Bug in the cell to remove. With an empty cell, three correct answers in a row remove nothing."),
  ].flat() }, { orient: "portrait", children: [
    h2pb("5.4  Stage 4: Final program"),
    p("After the Legend level, the Overlord gives a program with four errors. The player clicks lines and chooses fixes until the program is repaired or the player fails. " +
      "A line without an error adds a Bug; a wrong fix is a mistake, and three mistakes are allowed.", { keepNext: true }),
    figure("12_activity_4_final", "portrait", "Activity diagram, stage 4: Final program", { maxHmm: 185 }),
    h2pb("5.5  Stage 5: Endings and all decisions"),
    p("Every adventure ends in one of three ways: **E** game over, **F** the bad ending, or **G** the victory. All three lead to the same question: Main Menu or Try Again.", { keepNext: true }),
    figure("13_activity_5_endings", "portrait", "Activity diagram, stage 5: Endings", { maxHmm: 85 }),
    ...table(["No.", "Decision", "Stage", "Outcomes"], [
      ["1", "Player selects", "1", "How to Play, Sound On/Off, Exit, or Start Adventure."],
      ["2", "Professional or Legend?", "3", "**Yes:** one hint is available. **No:** no hint."],
      ["3", "Answer correct?", "3", "**Yes:** the streak grows. **No or time up:** add 1 bug, streak = 0."],
      ["4", "streak = 3 and bugs > 0?", "3", "**Yes:** remove 1 bug, streak = 0. **No:** go on."],
      ["5", "bugs = 5? (after a wrong answer)", "3", "**Yes:** game over. **No:** go on."],
      ["6", "More questions in this level?", "3", "**Yes:** the next question. **No:** the Treasure Map."],
      ["7", "Legend level completed?", "2", "**Yes:** the final challenge. **No:** the next level."],
      ["8", "Next level is Professional?", "2", "**Yes:** a story scene first. **No:** draw the questions."],
      ["9", "Does the line have an error?", "4", "**Yes:** choose one of 4 fixes. **No:** add 1 bug."],
      ["10", "bugs = 5? (after a line without an error)", "4", "**Yes:** game over. **No:** pick a line."],
      ["11", "Fix correct?", "4", "**Yes:** the line is repaired. **No:** mistakes + 1."],
      ["12", "mistakes > 3?", "4", "**Yes:** bad ending. **No:** pick a line."],
      ["13", "All errors fixed?", "4", "**Yes:** victory. **No:** pick the next line."],
      ["14", "Main Menu or Try Again?", "5", "Main Menu: connector A1. Try Again: connector A2."],
    ], [0.6, 3.8, 0.9, 6.7], { caption: "The 14 decisions of the activity diagram", size: 16, center: [0, 2] }),
  ].flat() }];
};
