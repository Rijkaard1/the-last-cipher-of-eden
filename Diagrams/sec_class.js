// Section 6 (class diagrams), section 7 (how the diagrams fit together) and Appendix A (the complete diagrams).
// The tables of relations are read from ../Eden_Design_Diagrams.md, so they always match the diagrams.
const fs = require("fs");
const path = require("path");

module.exports = function (L) {
  const { p, bullets, h1, h2, h2pb, h3, h3pb, note, table, figure, PAGE } = L;

  // ---------- relations, read from the .md file ----------
  const md = fs.readFileSync(path.join(__dirname, "..", "Eden_Design_Diagrams.md"), "utf8").replace(/\r\n/g, "\n");
  const classMasters = [...md.matchAll(/```mermaid\n([\s\S]*?)```/g)].map((m) => m[1]).filter((c) => c.startsWith("classDiagram"));
  const KIND = { "*--": "Composition", "o--": "Aggregation", "-->": "Association", "..>": "Dependency" };
  function relationRows(index) {
    const rows = [];
    const body = classMasters[index].replace(/\n {4}class (\w+) \{\n[\s\S]*?\n {4}\}/g, "");
    body.split("\n").forEach((line) => {
      const m = line.trim().match(/^(\w+)\s+(?:"([^"]*)"\s+)?(\*--|o--|-->|\.\.>)\s+(?:"([^"]*)"\s+)?(\w+)(?:\s*:\s*(.*))?$/);
      if (!m) return;
      const [, a, ma, arrow, mb, b, label] = m;
      const mult = ma || mb ? `${ma || "-"} to ${mb || "-"}` : "";
      rows.push([`\`${a}\``, KIND[arrow], `\`${b}\``, mult, label || ""]);
    });
    return rows;
  }
  const relTable = (index, cap) => table(["From", "Relation", "To", "Multiplicity", "Meaning"], relationRows(index),
    [2.2, 1.7, 2.2, 1.5, 4.4], { caption: cap, size: 16 });

  const members = (rows, cap) => table(["Member", "Meaning"], rows.map(([m, t]) => [m.split("; ").map((x) => "`" + x + "`").join("\n"), t]),
    [4.2, 6.8], { caption: cap, size: 17 });
  const classHead = (name, file, kind, role) => [
    h3(name),
    p(`**${kind}** in \`${file}\`. ${role}`, { keepNext: true, after: 80 }),
  ];

  const sections = [];
  const add = (orient, children) => sections.push({ orient, children: children.flat() });

  // =====================================================================
  // 6  Class diagrams
  // =====================================================================
  add("portrait", [
    h1("6  Class Diagrams"),
    h2("6.1  About the class diagrams"),
    p("A class diagram shows **the building blocks of the code**: the classes, the data that each class holds, what each class can do, and how the classes " +
      "are connected. The code of the game has two parts, and each part has its own class diagram."),
    ...table(["Part", "Namespace", "Folder (in Assets/Scripts)", "What it is"], [
      ["**Game rules**", "`Eden.Core`", "`Core`", "Plain C# classes. They know nothing about Unity, screens or sounds, so the rules test (`Tools/RulesTest`) can check them on their own."],
      ["**Screens and Unity**", "`Eden.Game`, `Eden.UI`", "`Game`, `UI`", "Unity components that connect the rules to the player: the game manager, the screens, the story scenes, the sound and the small helpers."],
    ], [2, 2.2, 2.2, 6], { caption: "The two parts of the code" }),
    p("Both diagrams are large, so each one is shown here as several focused views. In every view, the classes that are explained in that view are drawn with all " +
      "their members; classes that are only needed to show a connection are drawn as plain boxes. The complete diagrams are in Appendix A."),
    h2("6.2  Game rules (Eden.Core)"),
    p("The rules of the game are in seven small classes. **GameSession** is the centre: it follows one adventure from the language choice to the ending, " +
      "and it uses the other classes for the details. The first view shows the session and its parts; the second view shows the questions and the final challenge."),
    ...table(["Class", "Kind", "Code file (in Assets/Scripts/Core)", "Role"], [
      ["`GameRules`", "Static class", "GameRules.cs", "Every number of the rules: Bugs, streak, mistakes, hints, questions and time for each level."],
      ["`GameSession`", "Class", "GameSession.cs", "One adventure, from the language choice to the ending."],
      ["`AnswerResult`", "Class", "GameSession.cs", "What happened after one answer."],
      ["`BugCell`", "Class", "BugCell.cs", "The Bugs in her cell and the streak of correct answers."],
      ["`CountdownTimer`", "Class", "CountdownTimer.cs", "The countdown of one question, with pause and resume."],
      ["`QuestionBank`", "Class", "QuestionBank.cs", "The questions of the chosen language; draws a random set for each level."],
      ["`QuestionSet`", "Class", "Question.cs", "The whole content of one language file."],
      ["`Question`", "Class", "Question.cs", "One question with its answers, hint and explanation."],
      ["`FinalChallenge`", "Class", "FinalChallenge.cs", "The rules of the final program: fixes, mistakes, hint and passcode."],
      ["`FinalChallengeData`", "Class", "FinalChallenge.cs", "The final program of one language, as written in the file."],
      ["`ProgramError`", "Class", "FinalChallenge.cs", "One wrong line of the final program, with its fixes."],
      ["`Language`, `Difficulty`, `QuestionType`, `GameState`, `FixResult`", "Enumerations", "Enums.cs, FinalChallenge.cs", "The fixed lists of values used by the classes above."],
    ], [3.2, 1.6, 2.8, 5.4], { caption: "The classes of the game rules", size: 17 }),
  ]);
  add("landscape", [
    h3("View 1: the session and its parts"),
    figure("14_class_a_session", "landscape", "Class diagram, game rules, view 1: the session and its parts", { maxHmm: 128 }),
  ]);
  add("portrait", [
    p("`GameSession` owns a `BugCell` and a `CountdownTimer` (composition: they exist only as part of a session) and, after the Legend level, a " +
      "`FinalChallenge`. It draws its questions from a `QuestionBank`, follows the numbers in `GameRules`, and returns an `AnswerResult` after every answer.", { after: 160 }),
    ...classHead("GameRules", "Core/GameRules.cs", "Static class", "Every number of the rules in one place. Changing a value here changes the whole game."),
    ...members([
      ["MaxBugs = 5; StreakToRemoveBug = 3; MaxFinalMistakes = 3; FinalHints = 1", "The four constants: the Bugs that end the game; the correct answers in a row that remove a Bug; the wrong fixes allowed in the final challenge; the hints of the final challenge."],
      ["QuestionCount(level)", "The questions asked in one play of a level: 12, 10, 8 or 5."],
      ["TimeLimit(level)", "The seconds for each question: 40, 30, 25 or 20."],
      ["HintAllowed(level)", "True only for the Professional and Legend levels."],
      ["IsLastLevel(level)", "True only for the Legend level."],
    ], "Members of GameRules"),
    ...classHead("GameSession", "Core/GameSession.cs", "Class", "One adventure from the language choice to the ending. It holds the rules only, so it can be tested on its own."),
    ...members([
      ["bank; levelQuestions; questionIndex; hintUsed", "(private) The question bank of the language; the questions drawn for the current level; the position of the current question; whether its hint has been used."],
      ["State", "Where the player is in the adventure (a `GameState`)."],
      ["Level", "The current level (a `Difficulty`)."],
      ["Cell; Timer; Final", "The Bug cell, the countdown timer and the final challenge. `Final` exists only after the Legend level."],
      ["CorrectAnswers; WrongAnswers", "The totals shown on the results screens."],
      ["Start()", "Begins the adventure at the Beginner level with an empty cell."],
      ["NextLevel()", "After the map: goes on to the next level. The Bugs stay in the cell."],
      ["BeginQuestion()", "The warning card is closed: the timer starts."],
      ["UseHint()", "Returns the hint of the current question, or nothing when no hint is allowed."],
      ["SubmitAnswer(choiceIndex)", "Checks the answer, updates the Bug cell and returns an `AnswerResult`."],
      ["TimeUp()", "The time ran out: counts as a wrong answer."],
      ["StartFinalChallenge()", "After the Legend level: the Overlord hands over the broken program."],
      ["SelectLine(lineNumber)", "The player says that a line is wrong. A line without an error adds a Bug to the cell."],
      ["SubmitFix(lineNumber, fixIndex)", "The player picks a fix for a wrong line."],
      ["UseFinalHint()", "The free hint of the final challenge: a line that still has an error, with its clue."],
    ], "Members of GameSession"),
    ...classHead("AnswerResult", "Core/GameSession.cs", "Class", "What happened after one answer. The screens read it to decide what to show."),
    ...members([
      ["IsCorrect; TimedOut", "Whether the answer was right; whether the time ran out."],
      ["CorrectIndex; Explanation", "The position of the right answer; the explanation shown after the answer."],
      ["BugAdded; BugRemoved; BugCount", "Whether this answer added or removed a Bug; the Bugs in the cell now."],
      ["LevelCompleted; GameOver", "Whether this was the last question of the level; whether the cell is full."],
    ], "Members of AnswerResult"),
    ...classHead("BugCell", "Core/BugCell.cs", "Class", "Her cell. The Bugs are the lives of the game."),
    ...members([
      ["BugCount; CorrectStreak", "The Bugs in the cell (0 to 5); the correct answers in a row."],
      ["IsFull", "True at 5 Bugs."],
      ["AddBug()", "Called for a wrong answer or when the time runs out: adds a Bug and sets the streak to 0."],
      ["AddCorrect()", "Called for a correct answer. Returns true when this answer removed a Bug. The streak only counts while there is a Bug to remove."],
      ["Reset()", "Empties the cell and sets the streak to 0, for a new adventure."],
    ], "Members of BugCell"),
    ...classHead("CountdownTimer", "Core/CountdownTimer.cs", "Class", "The countdown of one question. It does not read the clock itself: the game calls `Tick()` every frame with the time that has passed."),
    ...members([
      ["TimeLimit; TimeLeft", "The seconds allowed; the seconds left."],
      ["IsRunning; IsPaused", "Whether the countdown is counting; whether a running countdown is held by `Pause()`."],
      ["Start(timeLimit)", "Starts a new countdown."],
      ["Stop()", "Stops the countdown (when the question is answered)."],
      ["Pause()", "Holds the countdown. Does nothing when no countdown is running."],
      ["Resume()", "Goes on only with a countdown that `Pause()` held. A timer that was already stopped stays stopped."],
      ["Tick(deltaSeconds)", "Called every frame. Returns true on the tick where the time runs out."],
    ], "Members of CountdownTimer"),
  ]);

  add("portrait", [
    h3pb("View 2: the questions and the final challenge"),
    p("The second view shows how the content of the game is held. The questions of one language come from a JSON file, which becomes a `QuestionSet`. " +
      "The `QuestionBank` holds it and draws the questions for each level. The final program is held in `FinalChallengeData`, and `FinalChallenge` applies the rules to it."),
    figure("15_class_b_questions", "portrait", "Class diagram, game rules, view 2: the questions and the final challenge", { maxHmm: 185 }),
    ...classHead("QuestionBank", "Core/QuestionBank.cs", "Class", "Holds all the questions of the chosen language and hands them out level by level."),
    ...members([
      ["set; random", "(private) The loaded `QuestionSet`; the random generator used for shuffling."],
      ["Language", "The language of this bank."],
      ["GetAll(level)", "All the questions written for a level, in file order."],
      ["DrawLevel(level)", "The questions for one play of a level: shuffled and cut to the number that the rules ask (12, 10, 8 or 5). Because each level has five extra questions, every play gets a different mix."],
    ], "Members of QuestionBank"),
    ...classHead("QuestionSet", "Core/Question.cs", "Class", "The whole content of one language file."),
    ...members([
      ["language", "The name of the language."],
      ["questions", "The 55 questions of the language."],
      ["finalChallenge", "The final program of the language."],
    ], "Members of QuestionSet"),
    ...classHead("Question", "Core/Question.cs", "Class", "One question. The public fields have the same names as in the JSON question files."),
    ...members([
      ["id", "The number of the question in its file."],
      ["Difficulty; Type", "The level of the question and its kind (see the enumerations below)."],
      ["text", "The question itself."],
      ["code", "An optional code snippet that is shown under the question."],
      ["choices; correctIndex", "The four answers; the position of the right answer (0 is the first)."],
      ["hint", "The hint. Used only in the Professional and Legend levels."],
      ["explanation", "The text shown after the player has answered."],
      ["CheckAnswer(choiceIndex)", "True when the chosen answer is the right one."],
    ], "Members of Question"),
    ...classHead("FinalChallenge", "Core/FinalChallenge.cs", "Class", "The last task: fix every error in the program to reveal the passcode. A wrong fix is a mistake; three are allowed and the fourth fails the challenge."),
    ...members([
      ["data", "(private) The program and its errors, as written in the JSON file."],
      ["Mistakes; HintsLeft; HintedLine", "The wrong fixes so far; the hints still available; the line to which the last hint pointed (-1 when no hint was used)."],
      ["Lines", "The program as it looks now. Fixed lines show their corrected code."],
      ["FixedCount; IsAllFixed; IsFailed", "The errors fixed; whether every error is fixed; whether the mistakes are more than three."],
      ["GetError(lineNumber)", "The error on a line, or nothing when the line is fine."],
      ["SelectLine(lineNumber)", "The player says a line is wrong. For a line that is fine, `GameSession` adds a Bug."],
      ["CheckFix(lineNumber, fixIndex)", "Checks the fix that the player chose for a wrong line."],
      ["UseHint()", "Returns the first line that still has an error, with its clue. A hint costs nothing."],
      ["RevealPasscode()", "The passcode, or nothing while the program still has errors."],
    ], "Members of FinalChallenge"),
    ...classHead("FinalChallengeData", "Core/FinalChallenge.cs", "Class", "The final program of one language, as written in the JSON file."),
    ...members([
      ["title; lines", "The title; the program with its errors, one entry for each line."],
      ["errors", "The errors of the program (four for each language)."],
      ["passcode", "What the repaired program prints."],
    ], "Members of FinalChallengeData"),
    ...classHead("ProgramError", "Core/FinalChallenge.cs", "Class", "One wrong line of the Overlord's program."),
    ...members([
      ["line", "The line number (1 is the first line)."],
      ["fixChoices; correctFixIndex", "The four possible replacements for the line; the position of the right one."],
      ["explanation; hint", "Why the fix is right; a clue for the hint. The clue never gives the fix away."],
      ["isFixed", "Whether the player has repaired this line."],
    ], "Members of ProgramError"),
    h3("Enumerations"),
    ...table(["Enumeration", "Values", "Meaning"], [
      ["`Language`", "Python, Java, CSharp, JavaScript, TypeScript, CPlusPlus, Rust, SQL, PHP", "The nine languages that the player can choose from."],
      ["`Difficulty`", "Beginner, Amateur, Professional, Legend", "The four levels, played in this order."],
      ["`QuestionType`", "MultipleChoice, FindError, CorrectModule, CorrectLoop, CorrectDataStructure, QuickQuestion", "The six kinds of question: an ordinary question with four answers; finding the error in code; choosing the correct module or import; the correct loop; the correct data structure; and a short question."],
      ["`GameState`", "NotStarted, Playing, LevelComplete, FinalChallenge, Victory, GameOver, BadEnding", "Where the player is: before the start; answering the questions of a level; the map reward is shown; fixing the Overlord's program; the girl is saved; five Bugs in the cell; too many mistakes in the final challenge."],
      ["`FixResult`", "NeedsFix, Fixed, WrongFix, LineIsFine, AlreadyFixed", "The result of clicking a line or choosing a fix: the line really has an error (show its fixes); the right fix; a wrong fix (costs a mistake); the line has no error (adds a Bug); nothing happens."],
    ], [1.6, 4.2, 5.2], { caption: "The enumerations of the game rules", size: 17 }),
    h3("Relations of the game rules diagram"),
    ...relTable(0, "The relations in the game rules diagram"),
    note("A filled diamond (composition) means that the part belongs to one session only: the `BugCell`, the `CountdownTimer` and the `FinalChallenge` are created with " +
      "a `GameSession` and end with it. An empty diamond (aggregation) means that the whole only holds its parts: a `QuestionSet` holds 55 questions, but the questions are plain data."),
  ]);

  // ---------- 6.3 screens ----------
  add("portrait", [
    h2pb("6.3  Screens and Unity (Eden.Game and Eden.UI)"),
    p("The second part of the code connects the rules to the player. The **GameManager** is the centre: the screens call its methods, and they listen to its events. " +
      "The diagram is shown in three views: starting and running the game; the question and final program screens; and the story scenes with the small helpers."),
    h3("View 3: starting and running the game"),
    figure("16_class_c_manager", "portrait", "Class diagram, screens, view 3: starting and running the game", { maxHmm: 175 }),
    ...classHead("GameManager", "Game/GameManager.cs", "Class", "Connects the rules (`GameSession`) to Unity. The screens call its methods and listen to its events."),
    ...members([
      ["Session", "The current `GameSession` (nothing between adventures)."],
      ["IsPaused", "True while the game is paused."],
      ["LevelStarted; QuestionReady; TimerChanged", "Events: a level has begun; the next question is ready; the seconds left have changed."],
      ["AnswerResolved; LevelCompleted", "Events: an answer has been checked (with its `AnswerResult`); the last question of a level has been answered."],
      ["FinalStarted; GameEnded", "Events: the final challenge begins (after the Legend level); the adventure has ended (game over, bad ending or victory)."],
      ["StartAdventure(language)", "Loads the language and starts a new session. Returns false when its question file cannot be loaded."],
      ["EnterLevel()", "Called when the player leaves the level introduction."],
      ["BeginQuestion()", "Called when the warning card is closed: the timer starts."],
      ["UseHint()", "Returns the hint of the current question."],
      ["SubmitAnswer(choiceIndex)", "Passes the player's answer to the session."],
      ["Continue()", "Called when the player has read the result: the next question, the map, or game over."],
      ["NextLevel()", "Called when the map is closed. After the Legend level it raises `FinalStarted`."],
      ["SelectLine(lineNumber); SubmitFix(lineNumber, fixIndex)", "The two moves of the final challenge, passed on to the session."],
      ["PauseGame(); ResumeGame()", "Holds and releases the timer, and the game with it."],
      ["RestartGame()", "Try Again: a new adventure in the same language."],
      ["AbandonAdventure()", "Leave the Adventure: drops the adventure in progress."],
      ["ExitGame()", "Closes the game."],
    ], "Members of GameManager"),
    note("The order of calls during play is: `StartAdventure`, `LevelStarted`, `EnterLevel`, `QuestionReady`, `BeginQuestion`, `SubmitAnswer` (or the time runs out), " +
      "`AnswerResolved`, `Continue`, and then `QuestionReady` again, or `LevelCompleted`, `NextLevel` and `LevelStarted`."),
    ...classHead("QuestionLoader", "Game/QuestionLoader.cs", "Static class", "Reads the question file of a language from `Assets/Resources/Questions`. The file name is the language in lower case, for example `python.json`."),
    ...members([
      ["Exists(language)", "True when the question file of the language exists. A language can be chosen only then."],
      ["Load(language)", "Reads the file and returns a `QuestionBank`."],
    ], "Members of QuestionLoader"),
    ...classHead("AudioManager", "Game/AudioManager.cs", "Class", "Plays the sound effects and the music. It creates itself when the game starts, loads the WAV files from `Assets/Resources/Sounds`, and listens to the events of the `GameManager`."),
    ...members([
      ["SoundOn", "(static) Whether the sound is on. The choice is saved."],
      ["Play(sfx)", "(static) Plays one sound effect (see the list of `Sfx` values below)."],
      ["ToggleSound()", "(static) Turns all sound on or off. Also used by the M key."],
      ["WantedMusic()", "(private) The music that fits the screen: calm for the menus, Beginner and Amateur; steadier for Professional; darker for Legend; drums for the final challenge."],
    ], "Members of AudioManager"),
    ...classHead("UIManager", "UI/UIManager.cs", "Class", "Controls the first screens: the main menu, how to play, the briefing, the language choice and the level introduction. Only one panel is visible at a time."),
    ...members([
      ["Show(panel)", "Shows one panel and hides the others."],
      ["ShowMainMenu(); OpenBriefing(); OpenLanguageChoice(); ShowLevelIntro()", "Opens the main menu, the briefing, the language choice and the introduction of a level."],
      ["AskToLeaveAdventure()", "Back to Menu during an adventure: first asks the player to confirm."],
      ["LeaveAdventure()", "Goes back to the main menu. The adventure in progress is dropped."],
    ], "Members of UIManager"),
    ...classHead("BriefingScene", "UI/BriefingScene.cs", "Class", "The characters on the three briefing pages: the sad Coder tells the story, the Coder explains how it works, and the worried Coder and the Byte Spider give the warning."),
    ...members([["ShowPage(page)", "Called by `UIManager` when the page changes: the Coder's face, the speech bubbles and the Byte Spider."]], "Members of BriefingScene"),
    ...classHead("PauseUI", "UI/PauseUI.cs", "Class", "The Pause button (bottom-left) and the Esc key, the pause pop-up, and the question \"Leave the Adventure?\"."),
    ...members([
      ["OpenPause()", "Pauses the game and shows the pop-up: Resume, Sound, Leave the Adventure."],
      ["Resume()", "Closes the pop-up and goes on."],
      ["ConfirmLeave()", "Asks \"Leave the Adventure?\" before the adventure is dropped."],
    ], "Members of PauseUI"),
  ]);

  add("landscape", [
    h3("View 4: the question screens and the final program screens"),
    figure("17_class_d_screens", "landscape", "Class diagram, screens, view 4: the question screens and the final program screens", { maxHmm: 132 }),
  ]);
  add("portrait", [
    ...classHead("QuestionUI", "UI/QuestionUI.cs", "Class", "The play screens: the warning card before each question, the question itself (timer, bug counter, answers, hint and result), the map after a level, and the game over screen."),
    ...members([
      ["ShowWarning(session)", "The warning card: the type of the question, the time limit and her cell."],
      ["ShowQuestion(session)", "The question, its code and its four answers."],
      ["ShowTimer(secondsLeft, limit)", "Updates the timer bar and number. In the last 5 seconds the number pulses with each tick."],
      ["ShowResult(result, chosenIndex, cell)", "Marks the answers right or wrong, shows the explanation and updates the bug counter."],
      ["ShowMap(session)", "The Treasure Map after a level."],
      ["ShowGameOver()", "The game over screen."],
      ["ShowVictoryMap(onContinue)", "The map on which the Coder walks to her cell, at the end of the victory."],
    ], "Members of QuestionUI"),
    ...classHead("ReactionUI", "UI/ReactionUI.cs", "Class", "The characters react to the answers on the question screen. After a wrong answer, the Byte Spider drops down on its web and warns the player. After three correct answers in a row, the happy Coder praises the player."),
    ...members([["HideAll()", "Hides any reaction at once (the next question, the map or game over hides it)."]], "Members of ReactionUI"),
    ...classHead("MapWalker", "UI/MapWalker.cs", "Class", "The Coder on the Treasure Map: he says that the level is done, walks along the route to the next stop with a footstep sound, and hops when he arrives."),
    ...members([["Play(finished, line)", "The Coder has finished the stop `finished` (0 is Beginner) and walks to the next one."]], "Members of MapWalker"),
    ...classHead("FinalUI", "UI/FinalUI.cs", "Class", "The end of the adventure: the Overlord's introduction, the final challenge (click a wrong line, then choose its fix), and the endings."),
    ...members([
      ["ShowBoss(final)", "Plays the Overlord's scene in the dark."],
      ["ShowFinal(session)", "Shows the broken program."],
      ["ClickLine(lineNumber)", "The player says that this line is wrong."],
      ["ClickFix(fixIndex)", "The player chooses a fix for the selected line."],
      ["ClickHint()", "The one free hint: a line that still has an error turns gold and its clue is shown."],
      ["Refresh()", "Draws the whole final screen again from the state of the challenge."],
      ["ShowVictory(session)", "The victory: the power ball, the walk to her cell, the passcode and the hug, then the victory screen."],
    ], "Members of FinalUI"),
    ...classHead("BossWatcher", "UI/BossWatcher.cs", "Class", "The Overlord on the final program screen. He peeks in from the bottom-right corner, says that he is watching, and warns the player after each mistake."),
    ...members([["Say(line, delay)", "Shows a line in his speech bubble for a few seconds, after `delay` seconds."]], "Members of BossWatcher"),
    ...classHead("GameText", "UI/GameText.cs", "Static class", "All the words that the player reads, in one place and in formal English."),
    ...members([
      ["Name(language); LevelDetails(level); MapMessage(finished)", "The name of a language, the rules text of a level, and the message on the map."],
      ["BossScene; VictoryBattle(passcode); VictoryRescue(passcode); DefeatScene(cipherSealed)", "The words of the story scenes."],
    ], "Members of GameText"),
  ]);

  add("portrait", [
    h3pb("View 5: the story scenes and the small helpers"),
    figure("18_class_e_story", "portrait", "Class diagram, screens, view 5: the story scenes and the small helpers", { maxHmm: 125 }),
    ...classHead("StoryUI", "UI/StoryUI.cs", "Class", "Plays a short story scene, one beat at a time. The Next button moves on, and the last button ends the scene."),
    ...members([
      ["Play(beats, lastButton, done, passcode)", "Plays a list of beats and calls `done` when the scene ends."],
      ["ProfessionalScene()", "(static) Before the Professional level: the serious Coder explains the last two levels, then smiles about hints."],
      ["BossScene()", "(static) After the Legend level: the darkness, the Overlord, the shivering Coder, READY TO GO."],
      ["VictoryBattle(passcode); VictoryRescue(passcode)", "(static) The power ball and the injured Overlord; then the rescue in the Firewall Dungeon."],
      ["DefeatScene(cipherSealed)", "(static) The Coder panics and cries; the Overlord says that she can never be saved."],
    ], "Members of StoryUI"),
    ...classHead("Beat", "UI/StoryUI.cs", "Class", "One moment of a scene. A scene is a list of beats."),
    ...members([
      ["text; speaker", "The words (empty when nobody speaks) and who speaks: the Coder, the Overlord or the girl."],
      ["coder", "The Coder's face (hidden, normal, happy, serious, panic, confident or crying)."],
      ["overlord; overlordHurt", "Whether the Overlord is on screen; whether he is injured (dizzy eyes, broken crown)."],
      ["dark; shiver", "Whether the screen is black while the Overlord's voice speaks; whether the Coder shakes because he is terrified."],
      ["picture", "Her cell (closed or open) on the right, or the hug in the middle."],
      ["ball", "The white power ball: in the Coder's hand, or thrown at the Overlord."],
      ["typePasscode; heart; castle", "Whether the passcode appears letter by letter; whether a small red heart beats above the hug; whether the Firewall Dungeon is behind them."],
      ["sounds", "The sounds played during the beat, each after its delay."],
    ], "Members of Beat"),
    ...table(["Supporting type", "Values", "Meaning"], [
      ["`Speaker`", "Coder, Overlord, Girl", "Who speaks in a beat."],
      ["`Face`", "Hidden, Normal, Happy, Serious, Panic, Confident, Cry", "The Coder's face in a beat."],
      ["`Picture`", "None, Cell, CellOpen, Hug", "The picture shown in a beat."],
      ["`Ball`", "None, Hold, Throw", "The state of the white power ball."],
      ["`Cue`", "Sfx sfx, float at", "A sound and the number of seconds after the beat begins at which it plays."],
    ], [1.6, 4, 5.4], { caption: "The types used by Beat (nested in StoryUI)", size: 17 }),
    ...classHead("ShooSpider", "UI/ShooSpider.cs", "Class", "A Byte Spider on the language screen runs away when it is tapped or clicked, hides for a few seconds, and creeps back to its place."),
    ...members([
      ["away; distance", "The direction in which the spider runs (up its thread, or out of its corner) and how far."],
      ["runTime; hideTime; returnTime", "The seconds it takes to run away; the time it stays hidden (a random time between two values); the seconds it takes to come back."],
      ["OnPointerClick(eventData)", "Starts the run when the spider is at home. It pauses `IdleMotion` and plays the `SpiderScurry` sound."],
    ], "Members of ShooSpider"),
    ...table(["Helper", "Code file", "What it does"], [
      ["`SoundToggle`", "UI/SoundToggle.cs", "A \"Sound: On / Sound: Off\" button, on the main menu and on the pause screen. Clicking it, or pressing the M key anywhere, turns all sound on or off."],
      ["`IdleMotion`", "UI/IdleMotion.cs", "A gentle endless movement: a picture bobs up and down and sways around its pivot. Used for the Byte Spiders and the characters."],
      ["`PopIn`", "UI/PopIn.cs", "Every time its screen opens, the picture fades in and grows to its full size with a soft bounce. Used for the Treasure Map."],
    ], [1.6, 2.4, 7], { caption: "The small helpers without links in the diagram", size: 17 }),
  ]);

  add("portrait", [
    h3("The sound effects (Sfx)"),
    p("`Sfx` is the list of the 30 sound effects of `AudioManager.cs`. Each value is a WAV file of the same name in `Assets/Resources/Sounds` " +
      "(for example `BattleWon` is `battle_won.wav`). All of them were made by the team's own sound script."),
    ...table(["Group", "Values", "When they play"], [
      ["Buttons and answers", "Click, Correct, Wrong, BugOut, LevelComplete", "Every button; a right answer or fix; a wrong answer or fix; three correct answers drive a Bug out; the map after a level."],
      ["The timer", "ClockTick, ClockTock, Tick, TimeUp", "A soft tick-tock every second; a louder tick in the last 5 seconds; the alarm when the time runs out."],
      ["The ending screens", "Victory, Defeat", "The victory screen; game over and the bad ending."],
      ["The Overlord", "Boss, OverlordLaugh, OverlordGrowl", "The Overlord appears; he laughs while he talks to the Coder and in the defeat scene; he growls when the power ball hits him."],
      ["The battle", "PowerBall, BallThrow, BallHit, BattleWon", "The ball charges in the Coder's hand; it flies at the Overlord; the white flash; the lone horn when the Overlord is beaten."],
      ["The map and the Professional scene", "Step, Hop, Tension, HintUnlock", "The Coder's footsteps and hop on the map; a tense sting before the Professional level; a chime when hints are unlocked."],
      ["The rescue", "KeyBeep, AccessGranted, CellOpen, EdenSaved, Laugh", "A beep for each letter of the passcode; the passcode is accepted; her cell opens; the fanfare; the Coder and the girl laugh while they hug."],
      ["The defeat", "DefeatScene, GirlCry", "A deep bell tolls when the defeat scene begins; the girl cries on the defeat screens."],
      ["The language screen", "SpiderScurry", "A tapped Byte Spider runs away: its little legs skitter off."],
    ], [2.2, 3.6, 5.6], { caption: "The 30 values of Sfx", size: 17 }),
    p("The music is not part of `Sfx`: four looping pieces (`music_main`, `music_professional`, `music_legend` and `music_boss`) are chosen by `AudioManager` from the screen that is shown."),
    h3("Relations of the screens diagram"),
    ...relTable(1, "The relations in the screens diagram"),
    note("Almost every connection between the screens and the manager is a dependency that listens to an event (a dotted arrow). The manager never calls a screen directly; " +
      "this keeps the rules and the screens independent of each other."),
  ]);

  // =====================================================================
  // 7  How the diagrams fit together
  // =====================================================================
  add("portrait", [
    h1("7  How the Diagrams Fit Together"),
    p("The eight diagrams describe the same game from different sides. The table follows each part of the game through the diagrams: the use cases that describe " +
      "it, the sequence diagram and the stage of the activity diagram that show how it works, and the classes that do the work."),
    ...table(["Part of the game", "Use cases", "Sequence diagram", "Activity stage", "Main classes"], [
      ["Main menu, instructions and exit", "UC2, UC17", "–", "1", "`UIManager`"],
      ["Start an adventure", "UC1, UC3, UC4", "4.2", "1", "`UIManager`, `BriefingScene`, `GameManager`, `QuestionLoader`, `GameSession`, `QuestionBank`"],
      ["Levels and the Treasure Map", "UC8", "4.3", "2", "`QuestionUI`, `MapWalker`, `GameSession`, `QuestionBank`"],
      ["Answer a question", "UC5, UC6, UC7", "4.3", "3", "`QuestionUI`, `ReactionUI`, `GameManager`, `GameSession`, `CountdownTimer`, `BugCell`"],
      ["The final challenge", "UC9, UC7, UC10", "4.4", "4", "`FinalUI`, `BossWatcher`, `StoryUI`, `GameSession`, `FinalChallenge`"],
      ["The endings and Try Again", "UC10, UC15, UC16", "4.4", "5", "`FinalUI`, `StoryUI`, `QuestionUI`, `GameManager`"],
      ["Pause and leave", "UC11, UC12, UC13", "4.5", "–", "`PauseUI`, `GameManager`, `CountdownTimer`, `UIManager`"],
      ["Sound and music", "UC14", "4.5", "1", "`AudioManager`, `SoundToggle`"],
    ], [2.6, 1.7, 1.5, 1.2, 5.2], { caption: "The parts of the game in every diagram", size: 17, center: [2, 3] }),
    h2("7.1  Where everything is in the project"),
    ...table(["What", "Where"], [
      ["The diagram source (Mermaid code)", "`Eden_Design_Diagrams.md`; a page that draws them: `Eden_Design_Diagrams.html`"],
      ["The pictures of this document", "`Diagrams/png`, drawn by `Diagrams/render_diagrams.js`"],
      ["The game rules (Eden.Core)", "`TheLastCipherOfEden/Assets/Scripts/Core`, checked by `TheLastCipherOfEden/Tools/RulesTest`"],
      ["The manager and the sound (Eden.Game)", "`TheLastCipherOfEden/Assets/Scripts/Game`"],
      ["The screens (Eden.UI)", "`TheLastCipherOfEden/Assets/Scripts/UI`"],
      ["The questions and their checkers", "`TheLastCipherOfEden/Assets/Resources/Questions`, `TheLastCipherOfEden/Tools/QuestionCheck`"],
    ], [4, 7], { size: 17 }),
  ]);

  // =====================================================================
  // Appendix A
  // =====================================================================
  add("portrait", [
    h1("Appendix A  The Complete Diagrams"),
    p("The three large diagrams are shown here in one piece. On a page, their words are small, but the pictures are sharp, so they can be enlarged on a screen " +
      "to read every word. The same diagrams are explained in sections 5 and 6 as smaller views."),
    h2("A.1  Whole game flow (activity diagram)"),
    figure("06_activity_whole_game", "portrait", "The complete activity diagram", { maxHmm: 190 }),
  ]);
  add("portrait", [
    h2pb("A.2  Game rules (class diagram)"),
    figure("07_class_game_rules", "portrait", "The complete class diagram of the game rules (Eden.Core)", { maxHmm: 215 }),
  ]);
  add("portrait", [
    h2pb("A.3  Screens and Unity (class diagram)"),
    figure("08_class_screens", "portrait", "The complete class diagram of the screens and Unity (Eden.Game and Eden.UI)", { maxHmm: 215 }),
  ]);

  return sections;
};
