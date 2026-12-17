// Section 3 (use case diagram) and section 4 (sequence diagrams), short version. Returns [{ orient, children }, ...].
module.exports = function (L) {
  const { p, bullets, h1, h1nb, h2, h2pb, h3, h3pb, note, table, figure } = L;
  const sections = [];
  const add = (orient, children) => sections.push({ orient, children: children.flat() });

  // =====================================================================
  // 3  Use case diagram
  // =====================================================================
  add("portrait", [
    h1("3  Use Case Diagram"),
    p("The use case diagram describes **what the player can do** with the game. There is one actor, the **Player**, and 17 use cases. The player starts " +
      "ten of them directly; the other seven are steps that belong to another use case, either always (`include`) or only sometimes (`extend`).", { keepNext: true }),
    figure("01_use_case", "portrait", "Use case diagram of The Last Cipher of Eden", { maxHmm: 160 }),
    ...table(["ID", "Use case", "Kind", "Description"], [
      ["UC1", "Start Adventure", "Direct", "Begins a new adventure from the main menu: the briefing, the language choice, then the first level."],
      ["UC2", "View How to Play", "Direct", "Shows the instructions from the main menu."],
      ["UC3", "Read Story and Briefing", "Included in UC1", "Three briefing pages told by the characters: the story, how it works, the warning."],
      ["UC4", "Choose Programming Language", "Included in UC1", "One of nine languages, kept for the whole adventure."],
      ["UC5", "Answer Question", "Direct", "Chooses one of four answers before the time runs out. A wrong answer adds a Bug; three correct in a row remove one."],
      ["UC6", "View Question Warning", "Included in UC5", "The warning card: type of question, time limit and her cell."],
      ["UC7", "Use Hint", "Extension of UC5, UC9", "One hint for each question in Professional and Legend; one free hint in the final challenge."],
      ["UC8", "Receive Map Reward", "Extension of UC5", "After the last question of a level, the Treasure Map shows the way to the next level."],
      ["UC9", "Fix Final Program", "Direct", "Click a wrong line and choose one of four fixes. Fixing every error reveals the passcode."],
      ["UC10", "Watch Story Scene", "Included in UC9", "The Overlord's scene and the endings (also a short scene before the Professional level)."],
      ["UC11", "Pause Game", "Direct", "The Pause button or Esc stops the game; the timer stops."],
      ["UC12", "Resume Game", "Direct", "Continues from the same screen."],
      ["UC13", "Leave Adventure", "Extension of UC11", "After a confirmation, the adventure is dropped and the main menu appears."],
      ["UC14", "Turn Sound On or Off", "Direct", "Main menu, pause screen or the M key. The choice is saved."],
      ["UC15", "Try Again", "Direct", "A new adventure in the same language after an ending."],
      ["UC16", "Return to Main Menu", "Direct", "Back to the main menu after an ending."],
      ["UC17", "Exit Game", "Direct", "Closes the game from the main menu."],
    ], [0.7, 2.4, 1.9, 6.4], { caption: "The 17 use cases", size: 16, center: [0] }),
    note("`include` arrows point to the use case that is included (Start Adventure includes UC3 and UC4; Answer Question includes UC6; Fix Final Program includes UC10). " +
      "`extend` arrows point to the use case that is extended (Use Hint extends UC5 and UC9; Receive Map Reward extends UC5; Leave Adventure extends UC11)."),
  ]);

  // =====================================================================
  // 4  Sequence diagrams
  // =====================================================================
  add("portrait", [
    h1nb("4  Sequence Diagrams"),
    h2("4.1  About the sequence diagrams"),
    p("A sequence diagram shows **who talks to whom, and in which order**. The four diagrams cover starting an adventure, answering a question, the final " +
      "challenge with its endings, and pausing. They all show one rule of the code: the **screens never change the rules directly**. A screen passes what the player did to the " +
      "`GameManager`; the `GameManager` asks the `GameSession` (the rules) to decide; and the `GameManager` tells the screens what happened by raising an event. " +
      "For this reason the rules can be tested without Unity."),
    p("The participants come from three layers: the **screens** (`UIManager`, `BriefingScene`, `QuestionUI`, `ReactionUI`, `FinalUI`, `StoryUI`, `BossWatcher`, `PauseUI`), " +
      "the **manager** (`GameManager`, `QuestionLoader`, `AudioManager`) and the **rules** (`GameSession`, `QuestionBank`, `BugCell`, `CountdownTimer`, `FinalChallenge`)."),
  ]);
  add("landscape", [
    h2("4.2  Start Adventure and Choose Language"),
    p("From **Start Adventure** on the main menu to the introduction of the first level."),
    figure("02_sequence_start_adventure", "landscape", "Sequence diagram: Start Adventure and Choose Language", { maxHmm: 88 }),
    ...bullets([
      "**Briefing (steps 1 to 6):** three pages told by the characters; the Byte Spider gives the warning on the last page.",
      "**Language (steps 7 and 8):** the player chooses one of nine languages, which is kept for the whole adventure.",
      "**Creation (steps 9 to 17):** the manager loads the question file, creates the `GameSession`, the `BugCell` is reset, and `DrawLevel(Beginner)` shuffles the 17 questions and returns 12.",
    ], { size: 19 }),
  ]);
  add("portrait", [
    h2pb("4.3  Answer a Question"),
    p("The **core loop** of the game: it repeats for every question. It is the most detailed diagram and shows the rules of the Bug cell in action.", { keepNext: true }),
    figure("03_sequence_answer_question", "portrait", "Sequence diagram: Answer a Question", { maxHmm: 195 }),
    h2pb("4.4  Final Challenge and the Endings"),
    p("The last part of the game: the Overlord's introduction, fixing the broken program line by line, and the three endings. The player stays in the loop until " +
      "every error is fixed, the fourth wrong fix is made, or the cell holds five Bugs.", { keepNext: true }),
    figure("04_sequence_final_challenge", "portrait", "Sequence diagram: Final Challenge and the Endings", { maxHmm: 190 }),
    h3pb("Explanation of the diagram 4.3, Answer a Question"),
    ...table(["Steps", "What happens"], [
      ["1 to 7", "The manager announces the question. The warning card shows the type, the time limit and her cell; the player closes it with Ready. The manager and the session start the countdown, and the question appears with four answers."],
      ["Loop", "Every frame, the manager gives the passed time to the timer and tells the screen the seconds left."],
      ["Option", "In the Professional and Legend levels, the player can open the hint of the question."],
      ["Alternatives", "The player answers (the choice goes from the screen to the manager and the session), or the time runs out (`TimeUp()`, which counts as wrong). The session stops the timer."],
      ["Bug cell", "A correct answer calls `AddCorrect()`: with three in a row and a Bug in the cell, the cell removes 1 Bug and the streak starts again. A wrong answer calls `AddBug()` and sets the streak to 0."],
      ["Result", "The session returns an `AnswerResult`. `QuestionUI` shows right or wrong, the explanation and the bug counter; `ReactionUI` shows the Byte Spider (wrong) or the praising Coder (three in a row)."],
      ["Continue", "Five Bugs: the defeat scene, then game over. More questions: the next question, from step 1. Level complete: the Treasure Map."],
    ], [1.4, 9.6], { caption: "The phases of Answer a Question", size: 17 }),
    note("Time running out is treated exactly like a wrong answer. `QuestionUI` and `ReactionUI` listen to the same event, so neither needs to know about the other."),
    h3("Explanation of the diagram 4.4, Final Challenge and the Endings"),
    ...table(["Steps", "What happens"], [
      ["1 to 6", "After the Legend level the session creates the final challenge. The Overlord's scene plays in the dark; the player presses READY TO GO; the broken program is shown with Wrong fixes 0 / 3, and the Overlord says that he is watching."],
      ["Hint (once)", "The first line that still has an error turns gold and its clue is shown. The hint costs nothing."],
      ["Click a line", "A line without an error adds 1 Bug. A line with an error shows four fixes; the player chooses one, and `CheckFix()` decides: a right fix turns the line green; a wrong fix adds 1 mistake and the Overlord warns the player."],
      ["Victory", "Every error is fixed and the passcode is revealed. The power ball hits the Overlord, the Coder walks to her cell, the cell opens and the two hug; the victory screen offers Main Menu and Try Again."],
      ["Bad ending", "The fourth wrong fix: the Coder cries and the Overlord laughs; the bad ending screen shows the girl crying."],
      ["Game over", "Five Bugs in the cell: the defeat scene, then the game over screen."],
    ], [1.4, 9.6], { caption: "The phases of the Final Challenge", size: 17 }),
    note("A wrong fix is a mistake, and mistakes are limited to three. A line without an error is not a mistake, but it adds a Bug, and the Bugs are shared with the whole adventure."),
  ]);
  add("landscape", [
    h2("4.5  Pause, Resume and Leave the Adventure"),
    p("Pausing is possible at any moment of an adventure."),
    figure("05_sequence_pause", "landscape", "Sequence diagram: Pause, Resume and Leave the Adventure", { maxHmm: 92 }),
    ...bullets([
      "**Pause (steps 1 to 5):** the button or Esc tells the manager; the timer is held; the music becomes quieter; the pop-up covers the screen, so a question cannot be read.",
      "**Resume:** the timer goes on only if it was running before the pause. A timer that was already stopped, for example on a result screen, stays stopped.",
      "**Leave:** the game asks \"Leave the Adventure? All progress will be lost.\" Confirm drops the adventure and shows the main menu; Cancel goes back to the pause screen.",
    ], { size: 19 }),
  ]);

  return sections;
};
