// Section 5: the activity diagram, in five stages. Returns [{ orient, children }, ...].
module.exports = function (L) {
  const { p, bullets, h1, h2, h2pb, h3, note, table, figure, figureBeside } = L;
  const steps = (rows, cap, pageBreak) => table(["Step", "What happens"], rows, [3, 8], { caption: cap, size: 17, pageBreak });

  return [{ orient: "portrait", children: [
    h1("5  Activity Diagram"),
    h2("5.1  Purpose"),
    p("The activity diagram shows the **whole flow of the game** as a chain of steps and decisions: from the main menu, through the briefing, the four " +
      "levels, the final challenge, to every ending, and back to the start. It is the best diagram for seeing the rules of the game working " +
      "together: the Bug cell, the streak, the timer, the hints and the three endings."),
    h2("5.2  How the complete diagram is cut into five stages"),
    p("The complete diagram has more than forty steps and decisions. On one page, its words would be too small to read. For this reason it is shown " +
      "here as **five stages**. Where one stage continues in another, both stages show a small circle with the same letter (an on-page " +
      "connector). The complete diagram, in one picture, is in Appendix A."),
    ...table(["Stage", "Name", "Starts at", "Continues at", "What it covers"], [
      ["1", "Setup", "Start, A1, A2", "B", "Main menu, briefing and language choice; the starting state of a new adventure"],
      ["2", "Levels", "B, M", "Q, C", "Drawing the questions of a level; the Treasure Map; moving on to the next level or to the final challenge"],
      ["3", "Questions", "Q", "M, E", "Answering the questions of one level, with the Bug cell and the streak"],
      ["4", "Final program", "C", "E, F, G", "Fixing the Overlord's program line by line"],
      ["5", "Endings", "E, F, G", "A1, A2", "Game over, bad ending and victory; Main Menu or Try Again"],
    ], [0.8, 2, 2, 2, 6], { caption: "The five stages and their connectors", center: [0] }),
    table(["Connector", "Meaning"], [
      ["A1", "Back to the main menu (at the end of an adventure: Main Menu)."],
      ["A2", "A new adventure in the same language (at the end of an adventure: Try Again). The briefing and the language choice are skipped."],
      ["B", "The adventure is ready: start the first level."],
      ["Q", "The level has been introduced: start its questions."],
      ["M", "The last question of the level has been answered: show the Treasure Map."],
      ["C", "The Legend level is complete: start the final challenge."],
      ["E", "Five Bugs are in the cell: game over."],
      ["F", "The fourth wrong fix: the bad ending."],
      ["G", "Every error is fixed: the victory."],
    ], [1.2, 9], { caption: "The on-page connectors", size: 17, center: [0] }).slice(0),
  ].flat() }, { orient: "portrait", children: [
    // ----- stage 1
    h2pb("5.3  Stage 1: Setup"),
    p("The game starts at the main menu. The player can read the instructions, turn the sound on or off, leave the game, or begin an adventure. " +
      "An adventure begins with the briefing and the choice of one of the nine languages. Then the game sets the starting state: no Bugs in the cell, " +
      "a streak of 0, and the Beginner level."),
    figure("09_activity_1_setup", "portrait", "Activity diagram, stage 1: Setup", { maxHmm: 125 }),
    ...steps([
      ["**Start** and **Show main menu**", "The game opens at the main menu. After every adventure, the player returns here (connector A1)."],
      ["**Player selects** (decision)", "Four choices: How to Play, Sound On/Off, Exit and Start Adventure."],
      ["How to Play → **Show instructions**", "The instructions are shown, then the main menu again."],
      ["Sound On/Off → **Turn sound on or off (saved)**", "All sound is switched; the choice is saved for the next time. Then the main menu again."],
      ["Exit → **End**", "The game closes."],
      ["Start Adventure → **Briefing**", "Three pages told by the characters: the story, how the adventure works, and the warning about Bugs."],
      ["**Player chooses 1 of 9 languages**", "The language is used for the whole adventure."],
      ["**Bugs = 0, streak = 0, level = Beginner**", "The starting state of a new adventure. **Try Again** (connector A2) comes straight to this step, with the same language."],
      ["Connector **B**", "Stage 2 begins."],
    ], "Steps of stage 1"),
  ].flat() }, { orient: "portrait", children: [
    // ----- stage 2
    h2pb("5.4  Stage 2: Levels"),
    p("This stage links the levels together. At the start of each level the game draws the questions of that level at random and introduces the level. " +
      "After the last question of a level, the Treasure Map is shown, and the game moves on to the next level, or to the final challenge after the Legend level."),
    ...figureBeside("10_activity_2_levels", "Activity diagram, stage 2: Levels", [
      h3("Steps"),
      ...bullets([
        "**Draw this level's questions at random:** the pool of the level is shuffled and 12, 10, 8 or 5 questions are drawn from 17, 15, 13 or 10.",
        "**Level introduction with her cell:** the level, its rules and her cell with the Bugs that are in it.",
        "Connector **Q:** Stage 3, the questions of the level.",
        "Connector **M:** the questions are finished. **Treasure Map:** the Coder walks to the next stop.",
        "**Legend level completed?** Yes: connector **C**, the final challenge. No: go to the next level.",
        "**Next level is Professional?** Yes: a story scene first, in which the serious Coder explains that the last two levels are harder and that hints are now available. No: draw the questions of the next level.",
      ], { size: 19 }),
      note("Bugs are not touched in this stage: they stay in the cell from level to level."),
    ], { leftShare: 0.34, maxHmm: 175 }),
  ].flat() }, { orient: "portrait", children: [
    // ----- stage 3
    h2pb("5.5  Stage 3: Questions"),
    p("This is the loop that repeats for every question of a level. It holds the main rules of the game: the hint, the timer, the Bug cell and the streak."),
    figure("11_activity_3_questions", "portrait", "Activity diagram, stage 3: Questions", { maxHmm: 205 }),
    ...steps([
      ["**Warning card**", "Shows the type of the question, the time limit and her cell."],
      ["**Show question and start the timer**", "The question and its four answers appear, and the countdown starts."],
      ["**Professional or Legend?** (decision)", "Yes: **one hint is available** for this question. No: there is no hint."],
      ["**Player answers or time runs out**", "Running out of time counts as a wrong answer."],
      ["**Answer correct?** (decision), Yes", "**streak = streak + 1.** Then the decision **streak = 3 and bugs > 0?** If yes: **remove 1 bug, streak = 0**, and the Coder praises the player. If no: nothing more happens."],
      ["**Answer correct?**, No or time up", "**Add 1 bug, streak = 0**, and a Byte Spider drops down. Then the decision **bugs = 5?** If yes: the **defeat scene**, game over, all progress lost (connector E). If no: the level goes on."],
      ["**More questions in this level?** (decision)", "Yes: the next warning card. No: connector M, the Treasure Map."],
    ], "Steps of stage 3", true),
    note("A streak only counts while there is a Bug in the cell to remove. With an empty cell, three correct answers in a row remove nothing."),
  ].flat() }, { orient: "portrait", children: [
    // ----- stage 4
    h2pb("5.6  Stage 4: Final program"),
    p("After the Legend level, the Overlord gives the player a program with four errors. The player clicks lines and chooses fixes until the program is repaired, " +
      "or until the player fails. Three mistakes are allowed."),
    figure("12_activity_4_final", "portrait", "Activity diagram, stage 4: Final program", { maxHmm: 185 }),
    ...steps([
      ["**Story scene: the Overlord in the dark**", "The screen goes dark; the Overlord speaks, and the Coder asks the player for help."],
      ["**Show the program with errors, mistakes = 0, one free hint**", "The broken program appears. The number of mistakes starts at 0, and one free hint is available."],
      ["**Player clicks a line (or uses the hint)**", "The hint turns a line that still has an error gold and shows a clue."],
      ["**Does the line have an error?** No", "**Add 1 bug to the cell.** If this makes **5 bugs**, the game is over (connector E); if not, the player picks another line."],
      ["**Does the line have an error?** Yes", "**Player chooses one of 4 fixes.**"],
      ["**Fix correct?** No", "**mistakes = mistakes + 1.** If **mistakes > 3**, the challenge fails (connector F, the bad ending); if not, the player picks again."],
      ["**Fix correct?** Yes", "The line is repaired. If **all errors are fixed**, the player wins (connector G); if not, the player picks the next line."],
    ], "Steps of stage 4", true),
  ].flat() }, { orient: "portrait", children: [
    // ----- stage 5
    h2pb("5.7  Stage 5: Endings"),
    p("Every adventure ends in one of three ways. All three lead to the same last question: Main Menu or Try Again."),
    figure("13_activity_5_endings", "portrait", "Activity diagram, stage 5: Endings", { maxHmm: 110 }),
    ...steps([
      ["Connector **E:** **Defeat scene, game over: all progress lost**", "Five Bugs are in her cell, in a level or in the final challenge."],
      ["Connector **F:** **Defeat scene, bad ending: the cipher is sealed**", "The fourth wrong fix of the final challenge. The Coder cries and the Overlord laughs."],
      ["Connector **G:** **The power ball hits the Overlord; he gives the passcode**", "The Coder throws a white power ball, and the injured Overlord gives up the passcode."],
      ["**The map to her cell; in the Firewall Dungeon the passcode opens the cell; the hug**", "The Coder walks to her cell, types the passcode, the cell opens, and the two hug under a red heart."],
      ["**Victory screen**", "Shows the passcode, the results of the adventure, and the two buttons."],
      ["**Main Menu or Try Again?** (decision)", "Main Menu: connector A1. Try Again: connector A2."],
    ], "Steps of stage 5"),
    h2("5.8  All decisions"),
    p("The diagram has 14 decisions. The table lists each of them with its two (or four) outcomes."),
    ...table(["No.", "Decision", "Stage", "Outcomes"], [
      ["1", "Player selects", "1", "How to Play → instructions; Sound On/Off → sound is switched; Exit → the game ends; Start Adventure → briefing."],
      ["2", "Professional or Legend?", "3", "**Yes:** one hint is available. **No:** no hint."],
      ["3", "Answer correct?", "3", "**Yes:** the streak grows. **No or time up:** add 1 bug, streak = 0."],
      ["4", "streak = 3 and bugs > 0?", "3", "**Yes:** remove 1 bug, streak = 0, the Coder praises. **No:** go on."],
      ["5", "bugs = 5? (after a wrong answer)", "3", "**Yes:** game over. **No:** go on."],
      ["6", "More questions in this level?", "3", "**Yes:** the next question. **No:** the Treasure Map."],
      ["7", "Legend level completed?", "2", "**Yes:** the final challenge. **No:** the next level."],
      ["8", "Next level is Professional?", "2", "**Yes:** a story scene first. **No:** draw the questions."],
      ["9", "Does the line have an error?", "4", "**Yes:** choose one of 4 fixes. **No:** add 1 bug."],
      ["10", "bugs = 5? (after a line with no error)", "4", "**Yes:** game over. **No:** pick a line."],
      ["11", "Fix correct?", "4", "**Yes:** the line is repaired. **No:** mistakes + 1."],
      ["12", "mistakes > 3?", "4", "**Yes:** bad ending. **No:** pick a line."],
      ["13", "All errors fixed?", "4", "**Yes:** victory. **No:** pick the next line."],
      ["14", "Main Menu or Try Again?", "5", "**Main Menu:** back to the main menu. **Try Again:** a new adventure in the same language."],
    ], [0.6, 3.8, 0.9, 7], { caption: "The decisions of the activity diagram", size: 17, center: [0, 2] }),
  ].flat() }];
};
