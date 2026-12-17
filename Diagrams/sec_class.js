// Section 6 (class diagrams) and section 7 (how the diagrams fit together), short version.
// The attributes and methods in the overview tables are read from ../Eden_Design_Diagrams.md, so they always match the diagrams.
const fs = require("fs");
const path = require("path");

module.exports = function (L) {
  const { p, bullets, h1, h2, h2pb, h3, h3pb, note, table, figure } = L;

  // ---------- members of every class, read from the .md file ----------
  const md = fs.readFileSync(path.join(__dirname, "..", "Eden_Design_Diagrams.md"), "utf8").replace(/\r\n/g, "\n");
  const classMasters = [...md.matchAll(/```mermaid\n([\s\S]*?)```/g)].map((m) => m[1]).filter((c) => c.startsWith("classDiagram"));
  const info = {};
  classMasters.forEach((code) => {
    for (const [, name, body] of code.matchAll(/\n {4}class (\w+) \{\n([\s\S]*?)\n {4}\}/g)) {
      const attrs = [], methods = [];
      body.split("\n").map((l) => l.trim()).filter((l) => l && !l.startsWith("<<")).forEach((l) => {
        const priv = l.startsWith("-") ? "-" : "";
        const m = l.match(/(\w+\([^)]*\))/);
        if (m) { methods.push(priv + m[1]); return; }
        const left = l.replace(/^[+-]/, "").replace(/\$+$/, "").split("=")[0].trim();
        const tokens = left.match(/[A-Za-z_]\w*/g) || [];
        if (!tokens.length) return;
        attrs.push(priv + (tokens[tokens.length - 1] === "event" ? tokens[0] + " (event)" : tokens[tokens.length - 1]));
      });
      info[name] = { attrs, methods };
    }
  });
  const ROLE = {
    GameRules: "Every number of the rules in one place (a static class).",
    GameSession: "One adventure from the language choice to the ending. It holds the rules only, so it can be tested alone.",
    AnswerResult: "What happened after one answer. The screens read it to decide what to show.",
    BugCell: "Her cell: the Bugs (the lives of the game) and the streak of correct answers.",
    CountdownTimer: "The countdown of one question, with pause and resume.",
    QuestionBank: "The questions of the chosen language; draws a random set for each level.",
    QuestionSet: "The whole content of one language file.",
    Question: "One question with its answers, hint and explanation.",
    FinalChallenge: "The rules of the final program: fixes, mistakes, the hint and the passcode.",
    FinalChallengeData: "The final program of one language, as written in the file.",
    ProgramError: "One wrong line of the final program, with its possible fixes.",
    GameManager: "Connects the rules to Unity. The screens call its methods and listen to its events.",
    QuestionLoader: "Reads the question file of a language (a static class).",
    AudioManager: "Plays the sound effects and the music.",
    UIManager: "Controls the first screens: menu, instructions, briefing, language choice and level introduction.",
    BriefingScene: "The characters on the three briefing pages.",
    PauseUI: "The Pause button, the pause pop-up and the question \"Leave the Adventure?\".",
    SoundToggle: "The Sound On/Off button; the M key does the same.",
    QuestionUI: "The play screens: warning card, question, result, map and game over.",
    ReactionUI: "The Byte Spider and the Coder react to the answers.",
    MapWalker: "The Coder walks along the Treasure Map to the next stop.",
    FinalUI: "The Overlord's introduction, the final program and the endings.",
    BossWatcher: "The Overlord on the final screen; he warns the player after each mistake.",
    StoryUI: "Plays the story scenes, one beat at a time.",
    Beat: "One moment of a story scene (words, faces, pictures, sounds).",
    ShooSpider: "A tapped Byte Spider on the language screen runs away, hides, and comes back.",
    IdleMotion: "A gentle endless bobbing and swaying of a picture.",
    PopIn: "A picture fades in and grows with a soft bounce.",
    GameText: "All the words that the player reads, in formal English (a static class).",
  };
  const overview = (names, cap) => table(["Class", "Role", "Attributes", "Methods"], names.map((n) => [
    "**" + n + "**", ROLE[n], (info[n] && info[n].attrs.join(", ")) || "–", (info[n] && info[n].methods.join(", ")) || "–",
  ]), [1.7, 3, 3.1, 4.2], { caption: cap, size: 15 });

  const sections = [];
  const add = (orient, children) => sections.push({ orient, children: children.flat() });

  // =====================================================================
  // 6  Class diagrams
  // =====================================================================
  add("portrait", [
    h1("6  Class Diagrams"),
    p("A class diagram shows **the building blocks of the code**: the classes, the data each one holds, what each one can do, and how they are connected. " +
      "The code has two parts, and each has its own class diagram. Both are large, so each is shown as focused views: the classes of a view are drawn with all their members, and " +
      "classes that are only needed to show a connection are plain boxes."),
    ...table(["Part", "Namespace", "Folder (in Assets/Scripts)", "What it is"], [
      ["**Game rules**", "`Eden.Core`", "`Core`", "Plain C# classes with no Unity code, so the rules test (`Tools/RulesTest`) can check them on their own."],
      ["**Screens and Unity**", "`Eden.Game`, `Eden.UI`", "`Game`, `UI`", "Unity components that connect the rules to the player: the manager, the screens, the story scenes, the sound and the helpers."],
    ], [2, 2.2, 2.2, 6], { size: 17 }),
    h2("6.1  Game rules (Eden.Core)"),
    p("**GameSession** is the centre: it follows one adventure and uses the other classes for the details. View 1 shows the session and its parts; view 2 shows " +
      "the questions and the final challenge."),
  ]);
  add("landscape", [
    h3("View 1: the session and its parts"),
    figure("14_class_a_session", "landscape", "Class diagram, game rules, view 1: the session and its parts", { maxHmm: 130 }),
    p("`GameSession` owns a `BugCell` and a `CountdownTimer` (composition: they exist only as part of a session) and, after the Legend level, a `FinalChallenge`. " +
      "It draws its questions from a `QuestionBank`, follows the numbers in `GameRules`, and returns an `AnswerResult` after every answer.", { size: 19 }),
  ]);
  add("portrait", [
    h3pb("View 2: the questions and the final challenge"),
    p("The questions of one language come from a JSON file that becomes a `QuestionSet`. The `QuestionBank` holds it and draws the questions for each level. " +
      "The final program is held in `FinalChallengeData`, and `FinalChallenge` applies the rules to it.", { keepNext: true }),
    figure("15_class_b_questions", "portrait", "Class diagram, game rules, view 2: the questions and the final challenge", { maxHmm: 185 }),
    h3pb("The classes of the game rules"),
    ...overview(["GameRules", "GameSession", "AnswerResult", "BugCell", "CountdownTimer", "QuestionBank", "QuestionSet", "Question", "FinalChallenge",
      "FinalChallengeData", "ProgramError"], "The classes of the game rules (a minus sign in front of a member means private)"),
    ...table(["Enumeration", "Values", "Meaning"], [
      ["`Language`", "Python, Java, CSharp, JavaScript, TypeScript, CPlusPlus, Rust, SQL, PHP", "The nine languages."],
      ["`Difficulty`", "Beginner, Amateur, Professional, Legend", "The four levels, in this order."],
      ["`QuestionType`", "MultipleChoice, FindError, CorrectModule, CorrectLoop, CorrectDataStructure, QuickQuestion", "The six kinds of question."],
      ["`GameState`", "NotStarted, Playing, LevelComplete, FinalChallenge, Victory, GameOver, BadEnding", "Where the player is in the adventure."],
      ["`FixResult`", "NeedsFix, Fixed, WrongFix, LineIsFine, AlreadyFixed", "The result of clicking a line or choosing a fix: the line has an error; the right fix; a wrong fix (a mistake); a line without an error (adds a Bug); nothing happens."],
    ], [1.6, 4.6, 4.8], { caption: "The enumerations of the game rules", size: 16 }),
    note("A filled diamond (composition) means that the part belongs to one session only: the `BugCell`, the `CountdownTimer` and the `FinalChallenge` are created with " +
      "a `GameSession` and end with it. An empty diamond (aggregation) means that the whole only holds its parts."),
  ]);

  add("portrait", [
    h2pb("6.2  Screens and Unity (Eden.Game and Eden.UI)"),
    p("The **GameManager** is the centre: the screens call its methods and listen to its events. The manager never calls a screen directly, so the rules and the " +
      "screens stay independent of each other. View 3 shows starting and running the game; view 4 the question and final program screens; view 5 the story scenes and helpers.", { keepNext: true }),
    h3("View 3: starting and running the game"),
    figure("16_class_c_manager", "portrait", "Class diagram, screens, view 3: starting and running the game", { maxHmm: 175 }),
  ]);
  add("landscape", [
    h3("View 4: the question screens and the final program screens"),
    figure("17_class_d_screens", "landscape", "Class diagram, screens, view 4: the question screens and the final program screens", { maxHmm: 132 }),
  ]);
  add("portrait", [
    h3pb("View 5: the story scenes and the small helpers"),
    figure("18_class_e_story", "portrait", "Class diagram, screens, view 5: the story scenes and the small helpers", { maxHmm: 110 }),
    p("A story scene is a list of **beats**. Each beat says who speaks, the Coder's face, whether the Overlord is on screen, whether the screen is dark, which picture and " +
      "which sounds play. `StoryUI` plays the beats one after another. `ShooSpider` makes a Byte Spider on the language screen run away when it is tapped, and it " +
      "plays the `SpiderScurry` sound."),
    h3("The classes of the screens and Unity"),
    ...overview(["GameManager", "QuestionLoader", "AudioManager", "UIManager", "BriefingScene", "PauseUI", "SoundToggle", "QuestionUI", "ReactionUI", "MapWalker",
      "FinalUI", "BossWatcher", "StoryUI", "Beat", "ShooSpider", "IdleMotion", "PopIn", "GameText"], "The classes of the screens and Unity (a minus sign in front of a member means private)"),
    h3("The sound effects (Sfx)"),
    p("`Sfx` lists the 30 sound effects of `AudioManager.cs`. Each value is a WAV file of the same name in `Assets/Resources/Sounds` (for example `BattleWon` is " +
      "`battle_won.wav`), all made by the team's own sound script."),
    ...table(["Group", "Values"], [
      ["Buttons and answers", "Click, Correct, Wrong, BugOut, LevelComplete"],
      ["The timer", "ClockTick, ClockTock, Tick, TimeUp"],
      ["The endings", "Victory, Defeat, DefeatScene, GirlCry"],
      ["The Overlord and the battle", "Boss, OverlordLaugh, OverlordGrowl, PowerBall, BallThrow, BallHit, BattleWon"],
      ["The map and the Professional scene", "Step, Hop, Tension, HintUnlock"],
      ["The rescue", "KeyBeep, AccessGranted, CellOpen, EdenSaved, Laugh"],
      ["The language screen", "SpiderScurry"],
    ], [3, 8], { size: 16 }),
  ]);

  // =====================================================================
  // 7  How the diagrams fit together
  // =====================================================================
  add("portrait", [
    h1("7  How the Diagrams Fit Together"),
    p("The eight diagrams describe the same game from different sides. The table follows each part of the game through them: the use cases, the sequence diagram " +
      "and the activity stage that show how it works, and the classes that do the work."),
    ...table(["Part of the game", "Use cases", "Sequence", "Activity stage", "Main classes"], [
      ["Main menu, instructions and exit", "UC2, UC17", "–", "1", "`UIManager`"],
      ["Start an adventure", "UC1, UC3, UC4", "4.2", "1", "`UIManager`, `BriefingScene`, `GameManager`, `QuestionLoader`, `GameSession`, `QuestionBank`"],
      ["Levels and the Treasure Map", "UC8", "4.3", "2", "`QuestionUI`, `MapWalker`, `GameSession`, `QuestionBank`"],
      ["Answer a question", "UC5, UC6, UC7", "4.3", "3", "`QuestionUI`, `ReactionUI`, `GameManager`, `GameSession`, `CountdownTimer`, `BugCell`"],
      ["The final challenge", "UC9, UC7, UC10", "4.4", "4", "`FinalUI`, `BossWatcher`, `StoryUI`, `GameSession`, `FinalChallenge`"],
      ["The endings and Try Again", "UC10, UC15, UC16", "4.4", "5", "`FinalUI`, `StoryUI`, `QuestionUI`, `GameManager`"],
      ["Pause and leave", "UC11, UC12, UC13", "4.5", "–", "`PauseUI`, `GameManager`, `CountdownTimer`, `UIManager`"],
      ["Sound and music", "UC14", "4.5", "1", "`AudioManager`, `SoundToggle`"],
    ], [2.6, 1.7, 1.2, 1.2, 5.2], { caption: "The parts of the game in every diagram", size: 16, center: [2, 3] }),
    p("The diagram source is `Eden_Design_Diagrams.md`; the code is in `TheLastCipherOfEden/Assets/Scripts` (`Core`, `Game`, `UI`)."),
  ]);

  return sections;
};
