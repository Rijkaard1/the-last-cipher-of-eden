// Section 3 (use case diagram) and section 4 (sequence diagrams). Returns [{ orient, children }, ...].
module.exports = function (L) {
  const { p, bullets, h1, h2, h2pb, h3, note, table, figure, PAGE } = L;
  const LAND = PAGE.landscape.contentW;
  const sections = [];
  // one row of a sequence table: [no, from, to, message, what happens]; when "to" is empty, "from" lists the participants
  const seqTable = (rows, cap, pageBreak) => table(["No.", "Between", "Message", "What happens"],
    rows.map(([n, from, to, msg, what]) => [n, to ? `${from} \u2192 ${to}` : from, msg, what]), [0.5, 2.7, 3.2, 5],
    { caption: cap, size: 17, center: [0], pageBreak });
  const add = (orient, children) => sections.push({ orient, children: children.flat() });

  // =====================================================================
  // 3  Use case diagram
  // =====================================================================
  add("portrait", [
    h1("3  Use Case Diagram"),
    h2("3.1  Purpose"),
    p("The use case diagram describes **what the player can do** with the game. It does not show how the game works inside; it only lists the " +
      "things that the player can start, and which of them belong together. It is the shortest summary of the functions of the game."),
    p("There is only one actor, the **Player**. The game has **17 use cases**. The player starts ten of them directly; the other seven are " +
      "steps that belong to another use case, either always (`include`) or only sometimes (`extend`)."),
    h2("3.2  The diagram"),
    figure("01_use_case", "portrait", "Use case diagram of The Last Cipher of Eden", { maxHmm: 175 }),
    h2("3.3  The actor"),
    ...table(["Actor", "Description"], [
      ["**Player**", "The person who plays the game. The game is single-player and offline, so there is no other actor: no teacher, administrator or online server."],
    ], [2, 8]),
    h2("3.4  The use cases"),
    p("The table lists all 17 use cases. **Direct** use cases are started by the player. **Included** use cases always happen as part of another " +
      "use case. **Extension** use cases happen only in some cases."),
    ...table(["ID", "Use case", "Kind", "Description"], [
      ["UC1", "Start Adventure", "Direct", "The player begins a new adventure from the main menu. The game shows the briefing and the language choice, and then the first level."],
      ["UC2", "View How to Play", "Direct", "The player reads the instructions from the main menu and goes back to the menu."],
      ["UC3", "Read Story and Briefing", "Included in UC1", "Three briefing pages told by the characters: the story, how the adventure works, and the warning about Bugs."],
      ["UC4", "Choose Programming Language", "Included in UC1", "The player chooses one of the nine languages. The whole adventure is played in that language, and it cannot be changed during the adventure."],
      ["UC5", "Answer Question", "Direct", "The player answers a question by choosing one of four answers before the time runs out. A wrong answer, or running out of time, adds a Bug; three correct answers in a row remove a Bug."],
      ["UC6", "View Question Warning", "Included in UC5", "A warning card before each question shows the type of the question, the time limit and her cell. The timer starts when the player closes the card."],
      ["UC7", "Use Hint", "Extension of UC5 and UC9", "In the Professional and Legend levels the player can open one hint for each question. In the final challenge there is one free hint, which turns a line that still has an error gold and shows a clue."],
      ["UC8", "Receive Map Reward", "Extension of UC5", "After the last question of a level, the Treasure Map shows the way to the next level and the Coder walks to the next stop."],
      ["UC9", "Fix Final Program", "Direct", "After the Legend level, the player repairs the Overlord's program: click a wrong line, then choose one of four fixes. Fixing every error reveals the passcode."],
      ["UC10", "Watch Story Scene", "Included in UC9", "The story scenes: the Overlord in the dark before the final program, and the endings (the power ball, the rescue in the Firewall Dungeon, or the defeat). A shorter scene also comes before the Professional level."],
      ["UC11", "Pause Game", "Direct", "The Pause button or the Esc key stops the game on any screen of an adventure; the timer stops."],
      ["UC12", "Resume Game", "Direct", "The player goes back to the same screen. The timer starts again only if it was running before the pause."],
      ["UC13", "Leave Adventure", "Extension of UC11", "From the pause screen (and from the level introduction) the player can leave. The game first asks \"Leave the Adventure?\" and warns that all progress will be lost; then it returns to the main menu."],
      ["UC14", "Turn Sound On or Off", "Direct", "A button on the main menu and on the pause screen, or the M key. The choice is saved."],
      ["UC15", "Try Again", "Direct", "On an ending screen (victory, bad ending or game over) the player starts a new adventure in the same language."],
      ["UC16", "Return to Main Menu", "Direct", "On an ending screen the player goes back to the main menu."],
      ["UC17", "Exit Game", "Direct", "The player closes the game from the main menu."],
    ], [0.7, 2.4, 1.7, 7], { caption: "The 17 use cases", size: 17, center: [0] }),
    h2("3.5  Relations between the use cases"),
    ...table(["From", "To", "Relation", "Meaning"], [
      ["UC1 Start Adventure", "UC3 Read Story and Briefing", "include", "Every new adventure starts with the briefing."],
      ["UC1 Start Adventure", "UC4 Choose Programming Language", "include", "Every new adventure needs one language."],
      ["UC5 Answer Question", "UC6 View Question Warning", "include", "Every question is preceded by its warning card."],
      ["UC9 Fix Final Program", "UC10 Watch Story Scene", "include", "The final program is introduced and ended by story scenes."],
      ["UC7 Use Hint", "UC5 Answer Question", "extend", "Only in the Professional and Legend levels, and only once for each question."],
      ["UC8 Receive Map Reward", "UC5 Answer Question", "extend", "Only when the last question of a level has been answered."],
      ["UC7 Use Hint", "UC9 Fix Final Program", "extend", "Only once in the final challenge."],
      ["UC13 Leave Adventure", "UC11 Pause Game", "extend", "Only if the player chooses to leave from the pause screen."],
    ], [2.6, 3, 1.2, 4.4], { caption: "The include and extend relations" }),
    h2("3.6  Notes"),
    ...bullets([
      "The direction of the arrows is different for the two relations: an `include` arrow points to the use case that is included; an `extend` arrow points to the use case that is extended.",
      "UC2, UC5, UC9, UC11, UC12, UC14, UC15, UC16 and UC17 are, together with UC1, the ten use cases that the player can start directly.",
      "Hints do not exist in the Beginner and Amateur levels. Receive Map Reward happens after every level, including the Legend level, whose map leads to the Overlord.",
    ]),
  ]);

  // =====================================================================
  // 4  Sequence diagrams
  // =====================================================================
  add("portrait", [
    h1("4  Sequence Diagrams"),
    h2("4.1  About the sequence diagrams"),
    p("A sequence diagram shows **who talks to whom, and in which order**, for one situation of the game. The four diagrams cover the " +
      "most important situations: starting an adventure, answering a question, the final challenge with its endings, and pausing."),
    p("The code follows one rule that all four diagrams show: the **screens never change the rules directly**. A screen passes what the player " +
      "did to the `GameManager`; the `GameManager` asks the `GameSession` (the rules) to decide; and the `GameManager` then tells the screens " +
      "what happened by raising an event. Because of this, the rules can be tested on their own, without Unity."),
    h3("The participants"),
    ...table(["Participant", "Code file (in Assets/Scripts)", "Role"], [
      ["**Player**", "(a person)", "The person who plays the game."],
      ["UIManager", "UI/UIManager.cs", "Controls the first screens: main menu, how to play, briefing, language choice and level introduction."],
      ["BriefingScene", "UI/BriefingScene.cs", "The characters on the three briefing pages (the Coder and the Byte Spider)."],
      ["QuestionUI", "UI/QuestionUI.cs", "The play screens: warning card, question, timer, bug counter, result, map and game over."],
      ["ReactionUI", "UI/ReactionUI.cs", "The reactions: the Byte Spider drops down after a wrong answer; the Coder praises three correct answers in a row."],
      ["FinalUI", "UI/FinalUI.cs", "The Overlord's introduction, the final program, and the victory and bad ending screens."],
      ["StoryUI", "UI/StoryUI.cs", "Plays the story scenes one moment (beat) at a time."],
      ["BossWatcher", "UI/BossWatcher.cs", "The Overlord on the final program screen; he warns the player after each mistake."],
      ["PauseUI", "UI/PauseUI.cs", "The Pause button, the pause pop-up and the question \"Leave the Adventure?\"."],
      ["GameManager", "Game/GameManager.cs", "Connects the rules to Unity: runs the timer every frame and raises the events that the screens listen to."],
      ["QuestionLoader", "Game/QuestionLoader.cs", "Reads the question file of a language."],
      ["AudioManager", "Game/AudioManager.cs", "Plays the sound effects and the music."],
      ["GameSession", "Core/GameSession.cs", "The rules of one adventure, from the language choice to the ending."],
      ["QuestionBank", "Core/QuestionBank.cs", "Holds the questions of the chosen language and draws a random set for each level."],
      ["BugCell", "Core/BugCell.cs", "Counts the Bugs in her cell and the streak of correct answers."],
      ["CountdownTimer", "Core/CountdownTimer.cs", "The countdown of one question."],
      ["FinalChallenge", "Core/FinalChallenge.cs", "The rules of the final program: errors, fixes, mistakes and the hint."],
    ], [2, 3, 6], { caption: "All participants of the sequence diagrams", size: 17 }),
  ]);
  add("landscape", [
    h2("4.2  Start Adventure and Choose Language"),
    p("This diagram shows what happens from the moment the player chooses **Start Adventure** until the introduction of the first level " +
      "appears. It has three parts: the briefing, the language choice, and the creation of the adventure."),
    figure("02_sequence_start_adventure", "landscape", "Sequence diagram: Start Adventure and Choose Language", { maxHmm: 110 }),
  ]);
  add("portrait", [
    ...seqTable([
      ["1", "Player", "UIManager", "Select Start Adventure", "The player chooses Start Adventure on the main menu."],
      ["2", "UIManager", "BriefingScene", "ShowPage(story)", "The first page of the briefing opens."],
      ["3", "BriefingScene", "Player", "The sad Coder tells the story", "The Coder, with a sad face, tells the story of Eden in a speech bubble."],
      ["4", "Player", "BriefingScene", "Next", "The player goes to the next page."],
      ["5", "BriefingScene", "Player", "How it works, then the warning with the Byte Spider", "Page 2 explains how the adventure works. Page 3 is the warning: the Byte Spider drops down on its thread and explains how mistakes bring Bugs into her cell."],
      ["6", "Player", "UIManager", "Confirm the briefing", "The player confirms on the last page."],
      ["7", "UIManager", "Player", "Show the 9 programming languages", "The language screen shows the nine languages. A language can be chosen only if its question file exists."],
      ["8", "Player", "UIManager", "Choose one language", "The player chooses one language and begins the adventure. The language is kept for the whole adventure."],
      ["9", "UIManager", "GameManager", "StartAdventure(language)", "The screen asks the game manager to start the adventure."],
      ["10", "GameManager", "QuestionLoader", "Load(language)", "The loader reads the question file named after the language (for example python.json)."],
      ["11", "QuestionLoader", "GameManager", "QuestionBank (55 questions and the final program)", "The loader returns a question bank with the 55 questions and the final program of that language."],
      ["12", "GameManager", "GameSession", "new GameSession(bank), Start()", "A new session is created with the bank and started at the Beginner level."],
      ["13", "GameSession", "BugCell", "Reset(): bugs = 0, streak = 0", "The cell is empty and the streak is 0."],
      ["14", "GameSession", "QuestionBank", "DrawLevel(Beginner)", "The session asks for the questions of the first level."],
      ["15", "QuestionBank", "GameSession", "12 of the 17 Beginner questions, in a random order", "The bank shuffles the 17 questions of the level and returns 12 of them."],
      ["16", "GameManager", "UIManager", "LevelStarted(Beginner)", "The manager raises the event that a level has started."],
      ["17", "UIManager", "Player", "Level introduction with her cell (no Byte Spiders yet)", "The introduction shows the level, its rules and her cell, which has no Bugs yet."],
    ], "Steps of Start Adventure and Choose Language"),
    note("Steps 13 to 15 show why every play is different: the question bank shuffles the pool of the level before it hands out the questions."),

    h2pb("4.3  Answer a Question"),
    p("This is the **core loop** of the game, and it repeats for every question. The diagram follows one question from the warning card to the " +
      "next screen. It is the most detailed diagram, and it shows all the rules of the Bug cell in action."),
    figure("03_sequence_answer_question", "portrait", "Sequence diagram: Answer a Question", { maxHmm: 195 }),
    ...seqTable([
      ["1", "GameManager", "QuestionUI", "QuestionReady(question)", "The manager raises the event that the next question is ready."],
      ["2", "QuestionUI", "Player", "Warning card: type, time limit, her cell", "The warning card shows the type of the question, the time limit and her cell."],
      ["3", "Player", "QuestionUI", "Ready", "The player closes the warning card."],
      ["4", "QuestionUI", "GameManager", "BeginQuestion()", "The screen tells the manager that the question starts."],
      ["5", "GameManager", "GameSession", "BeginQuestion()", "The manager tells the session that the question begins; the session starts the countdown (step 6)."],
      ["6", "GameSession", "CountdownTimer", "Start(timeLimit)", "The countdown starts: 40, 30, 25 or 20 seconds, depending on the level."],
      ["7", "QuestionUI", "Player", "Question, code and 4 answers", "The question appears with its code (if it has any) and four answers."],
      ["8", "GameManager, CountdownTimer, QuestionUI", "", "Tick(deltaTime), TimerChanged(secondsLeft)", "**Loop, every frame while the timer runs:** the manager gives the passed time to the timer and tells the screen the seconds left."],
      ["9", "Player, QuestionUI, GameManager", "", "Show Hint, UseHint(), hint text", "**Optional, only in the Professional and Legend levels:** the player opens the hint of the question; the manager returns its text."],
      ["10", "Player, QuestionUI, GameManager, GameSession", "", "Select an answer, SubmitAnswer(choice)", "**Alternative 1, the player answers in time:** the choice goes from the screen to the manager and to the session."],
      ["11", "GameManager", "GameSession", "TimeUp() counts as wrong", "**Alternative 2, the time runs out:** the manager tells the session, which counts the question as wrong."],
      ["12", "GameSession", "CountdownTimer", "Stop()", "The countdown stops."],
      ["13", "GameSession", "BugCell", "AddCorrect()", "**If the answer is correct:** the streak grows by 1. **Optional:** when the streak is 3 and there are Bugs in the cell, the cell removes 1 Bug and sets the streak to 0."],
      ["14", "GameSession", "BugCell", "AddBug(), streak = 0", "**If the answer is wrong or the time ran out:** 1 Bug is added and the streak starts again."],
      ["15", "GameSession", "GameManager", "AnswerResult", "The session returns the result: correct or wrong, the right answer, the explanation, the number of Bugs, and whether the level is complete or the game is over."],
      ["16", "GameManager", "QuestionUI", "AnswerResolved(result)", "The manager raises the event that the answer has been checked."],
      ["17", "QuestionUI", "Player", "Correct or Wrong, the explanation, the bug counter", "The screen shows the result and the explanation, and updates the bug counter."],
      ["18", "GameManager", "ReactionUI", "AnswerResolved(result)", "The same event reaches the reaction screen."],
      ["19", "ReactionUI", "Player", "Wrong: a Byte Spider drops. 3 in a row: the happy Coder praises the player", "After a wrong answer the Byte Spider drops down and warns the player; after three correct answers in a row the happy Coder praises the player."],
      ["20", "Player, QuestionUI, GameManager", "", "Continue, Continue()", "The player has read the result and continues."],
      ["21", "GameManager", "QuestionUI", "GameEnded(GameOver)", "**Alternative 1, five Bugs in the cell:** the defeat scene is shown, then the game over screen."],
      ["22", "GameManager", "QuestionUI", "QuestionReady(next question)", "**Alternative 2, the level has more questions:** the next question is ready and the loop starts again at step 1."],
      ["23", "GameManager", "QuestionUI", "LevelCompleted(level)", "**Alternative 3, the level is complete:** the Treasure Map is shown and the Coder walks to the next stop."],
    ], "Steps of Answer a Question", true),
    note("Time running out is treated exactly like a wrong answer (steps 11 and 14). The two reactions in step 19 are separate: the screen " +
      "that shows the result (`QuestionUI`) and the screen that shows the characters (`ReactionUI`) both listen to the same event, so neither needs to know about the other."),

    h2pb("4.4  Final Challenge and the Endings"),
    p("This diagram covers the last part of the game: the Overlord's introduction, fixing the broken program line by line, and the three possible " +
      "endings. The player stays in the loop until every error is fixed, the fourth wrong fix is made, or the cell holds five Bugs."),
    figure("04_sequence_final_challenge", "portrait", "Sequence diagram: Final Challenge and the Endings", { maxHmm: 195 }),
    ...seqTable([
      ["1", "GameSession", "FinalChallenge", "StartFinalChallenge() after the Legend map", "After the Legend level, the session creates the final challenge from the program of the chosen language."],
      ["2", "FinalUI", "StoryUI", "Play(BossScene)", "The final screen asks the story player to play the Overlord's scene."],
      ["3", "StoryUI", "Player", "The darkness, the Overlord laughs, the shivering Coder asks for help", "The screen goes dark, the Overlord speaks and talks with the Coder, and the Coder asks the player for help."],
      ["4", "Player", "StoryUI", "READY TO GO", "The player starts the final program."],
      ["5", "FinalUI", "Player", "The broken program, Wrong fixes 0 / 3", "The program is shown with its errors, and the counter of wrong fixes starts at 0 of 3."],
      ["6", "BossWatcher", "Player", "I am watching you, little coder.", "The Overlord peeks in from the corner and says that he is watching."],
      ["7", "Player, FinalUI, GameSession, FinalChallenge", "", "Show Hint, UseFinalHint(), UseHint()", "**Optional, once:** the first line that still has an error turns gold and its clue is shown. The hint costs nothing."],
      ["8", "Player, FinalUI, GameSession", "", "Click a line, SelectLine(line)", "**Loop:** the player clicks a line that the player thinks is wrong."],
      ["9", "GameSession", "BugCell", "AddBug()", "**Alternative 1, the line has no error:** 1 Bug is added to her cell. The Overlord says that another Byte Spider enters her cell."],
      ["10", "FinalUI, Player, GameSession, FinalChallenge", "", "Show 4 possible fixes, Choose a fix, SubmitFix(line, fix), CheckFix(line, fix)", "**Alternative 2, the line has an error:** four fixes are shown, the player chooses one, and the challenge checks it."],
      ["11", "FinalChallenge", "FinalUI", "Fixed: the line turns green", "**Right fix:** the line turns green."],
      ["12", "FinalChallenge, BossWatcher", "Player", "mistakes = mistakes + 1, the Overlord warns how many mistakes are left", "**Wrong fix:** the number of mistakes grows by 1 and the Overlord warns the player."],
      ["13", "FinalChallenge", "FinalUI", "RevealPasscode()", "**Ending 1, all errors fixed (Victory):** the program prints the passcode."],
      ["14", "FinalUI, StoryUI", "Player", "Play(VictoryBattle), Play(VictoryRescue)", "The power ball hits the Overlord, he growls and gives the passcode. The Coder walks to her cell on the map. In the Firewall Dungeon the passcode is typed, the cell opens and the two hug. Then the victory screen offers Main Menu or Try Again."],
      ["15", "FinalUI, StoryUI", "Player", "Play(DefeatScene)", "**Ending 2, the fourth wrong fix (Bad ending):** the Coder cries and the Overlord laughs. The bad ending screen shows the girl crying, with Main Menu and Try Again."],
      ["16", "FinalUI", "Player", "Defeat scene, then the game over screen", "**Ending 3, five Bugs in the cell (Game over):** the defeat scene is shown, then the game over screen."],
    ], "Steps of the Final Challenge and the Endings", true),
    note("The two ways to lose are different on purpose. A wrong fix is a mistake, and mistakes are limited to three. Clicking a line that has no " +
      "error is not a mistake, but it adds a Bug, and the Bugs are shared with the whole adventure: five Bugs end the game here as well."),
  ]);

  add("landscape", [
    h2("4.5  Pause, Resume and Leave the Adventure"),
    p("This diagram shows what happens when the player pauses the game, and the two things that the player can do next: **resume**, " +
      "or **leave the adventure**. Pausing is possible at any moment of an adventure."),
    figure("05_sequence_pause", "landscape", "Sequence diagram: Pause, Resume and Leave the Adventure", { maxHmm: 110 }),
  ]);
  add("portrait", [
    ...seqTable([
      ["1", "Player", "PauseUI", "Pause button or Esc", "The player pauses the game."],
      ["2", "PauseUI", "GameManager", "PauseGame()", "The pause screen tells the manager."],
      ["3", "GameManager", "CountdownTimer", "Pause()", "The countdown is held. If no countdown is running, nothing happens."],
      ["4", "AudioManager", "Player", "The music becomes quieter", "The music is quieter while the game is paused."],
      ["5", "PauseUI", "Player", "Pause screen: Resume, Sound, Leave the Adventure", "The pop-up covers the screen behind it, so that a question cannot be read while paused."],
      ["6", "Player, PauseUI, GameManager", "", "Resume (or Esc), ResumeGame()", "**Alternative 1, Resume:** the player goes on."],
      ["7", "GameManager", "CountdownTimer", "Resume() only if it was running before", "The countdown goes on only if the pause had held it. A timer that was already stopped (for example on a result screen) stays stopped."],
      ["8", "PauseUI", "Player", "Back to the same screen", "The game continues exactly where it stopped."],
      ["9", "Player, PauseUI", "", "Leave the Adventure, \"Leave the Adventure? All progress will be lost.\"", "**Alternative 2, Leave:** the game asks the player to confirm."],
      ["10", "PauseUI, UIManager, GameManager", "Player", "Confirm, LeaveAdventure(), AbandonAdventure()", "**If the player confirms:** the adventure is dropped and the main menu appears."],
      ["11", "Player, PauseUI", "", "Cancel, back to the pause screen", "**If the player cancels:** the game returns to the pause screen."],
    ], "Steps of Pause, Resume and Leave the Adventure"),
    note("The rule in step 7 matters: if the player pauses on a result screen, the timer is not running, and resuming must not start a timer for " +
      "a question that has already been answered. The rules test checks this."),
  ]);

  return sections;
};
