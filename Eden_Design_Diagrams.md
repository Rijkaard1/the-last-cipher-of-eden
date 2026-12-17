# The Last Cipher of Eden - Design Diagrams

Mermaid code for the design presentation and the report. Updated 19 November 2026 to match the finished game.
To produce each diagram yourself:

1. Open https://mermaid.live in a browser.
2. Delete the sample code on the left side.
3. Copy one code block below (only the lines between the ```mermaid and ``` marks) and paste it.
4. The diagram appears on the right. Use **Actions > PNG / SVG** to download the picture.

`Eden_Design_Diagrams.html` shows all of them at once (made by `build_diagram_preview.py`).

---

## 1. Use Case Diagram

The Player is the only actor. The dotted arrows show `include` (always happens as part of
the use case) and `extend` (an optional extra step that happens only in some cases).

```mermaid
flowchart LR
    Player(["Player"])

    subgraph SYS["The Last Cipher of Eden"]
        direction TB
        UC1(["Start Adventure"])
        UC2(["View How to Play"])
        UC3(["Read Story and Briefing"])
        UC4(["Choose Programming Language"])
        UC5(["Answer Question"])
        UC6(["View Question Warning"])
        UC7(["Use Hint"])
        UC8(["Receive Map Reward"])
        UC9(["Fix Final Program"])
        UC10(["Watch Story Scene"])
        UC11(["Pause Game"])
        UC12(["Resume Game"])
        UC13(["Leave Adventure"])
        UC14(["Turn Sound On or Off"])
        UC15(["Try Again"])
        UC16(["Return to Main Menu"])
        UC17(["Exit Game"])
    end

    Player --- UC1
    Player --- UC2
    Player --- UC5
    Player --- UC9
    Player --- UC11
    Player --- UC12
    Player --- UC14
    Player --- UC15
    Player --- UC16
    Player --- UC17

    UC1 -. "include" .-> UC3
    UC1 -. "include" .-> UC4
    UC5 -. "include" .-> UC6
    UC7 -. "extend" .-> UC5
    UC8 -. "extend" .-> UC5
    UC7 -. "extend" .-> UC9
    UC9 -. "include" .-> UC10
    UC13 -. "extend" .-> UC11

    classDef actor fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000
    classDef usecase fill:#eef3fb,stroke:#1f3a68,color:#000000
    class Player actor
    class UC1,UC2,UC3,UC4,UC5,UC6,UC7,UC8,UC9,UC10,UC11,UC12,UC13,UC14,UC15,UC16,UC17 usecase
```

Notes:
- Use Hint extends Answer Question only in the Professional and Legend levels (one hint per question),
  and extends Fix Final Program once (one free hint that points to a line that still has an error).
- Receive Map Reward extends Answer Question when the last question of a level is answered.
- Watch Story Scene: before the Professional level, after the Legend level (the Overlord), and at the
  endings (the power ball, the rescue in the Firewall Dungeon, or the defeat).

---

## 2. Sequence Diagrams

### 2.1 Start Adventure and Choose Language

```mermaid
sequenceDiagram
    actor Player
    participant UI as UIManager
    participant BR as BriefingScene
    participant GM as GameManager
    participant QL as QuestionLoader
    participant GS as GameSession
    participant QB as QuestionBank
    participant Cell as BugCell

    Player->>UI: Select Start Adventure
    UI->>BR: ShowPage(story)
    BR-->>Player: The sad Coder tells the story
    Player->>BR: Next
    BR-->>Player: How it works, then the warning with the Byte Spider
    Player->>UI: Confirm the briefing
    UI-->>Player: Show the 9 programming languages
    Player->>UI: Choose one language
    UI->>GM: StartAdventure(language)
    GM->>QL: Load(language)
    QL-->>GM: QuestionBank (55 questions and the final program)
    GM->>GS: new GameSession(bank), Start()
    GS->>Cell: Reset() bugs = 0, streak = 0
    GS->>QB: DrawLevel(Beginner)
    QB-->>GS: 12 of the 17 Beginner questions, in a random order
    GM-->>UI: LevelStarted(Beginner)
    UI-->>Player: Level introduction with her cell (no Byte Spiders yet)
```

### 2.2 Answer a Question

```mermaid
sequenceDiagram
    actor Player
    participant QUI as QuestionUI
    participant GM as GameManager
    participant GS as GameSession
    participant T as CountdownTimer
    participant Cell as BugCell
    participant RE as ReactionUI

    GM->>QUI: QuestionReady(question)
    QUI-->>Player: Warning card: type, time limit, her cell
    Player->>QUI: Ready
    QUI->>GM: BeginQuestion()
    GM->>GS: BeginQuestion()
    GS->>T: Start(timeLimit)
    QUI-->>Player: Question, code and 4 answers

    loop every frame while the timer runs
        GM->>T: Tick(deltaTime)
        GM-->>QUI: TimerChanged(secondsLeft)
    end

    opt Professional or Legend level
        Player->>QUI: Show Hint
        QUI->>GM: UseHint()
        GM-->>QUI: hint text
    end

    alt Player answers in time
        Player->>QUI: Select an answer
        QUI->>GM: SubmitAnswer(choice)
        GM->>GS: SubmitAnswer(choice)
    else Time runs out
        GM->>GS: TimeUp() counts as wrong
    end
    GS->>T: Stop()

    alt Answer is correct
        GS->>Cell: AddCorrect()
        opt 3 correct in a row and bugs above 0
            Cell->>Cell: remove 1 bug, streak = 0
        end
    else Answer is wrong or the time ran out
        GS->>Cell: AddBug(), streak = 0
    end
    GS-->>GM: AnswerResult
    GM-->>QUI: AnswerResolved(result)
    QUI-->>Player: Correct or Wrong, the explanation, the bug counter
    GM-->>RE: AnswerResolved(result)
    RE-->>Player: Wrong: a Byte Spider drops. 3 in a row: the happy Coder praises the player

    Player->>QUI: Continue
    QUI->>GM: Continue()
    alt 5 bugs in the cell
        GM-->>QUI: GameEnded(GameOver)
        QUI-->>Player: Defeat scene, then the game over screen
    else The level has more questions
        GM-->>QUI: QuestionReady(next question)
    else The level is complete
        GM-->>QUI: LevelCompleted(level)
        QUI-->>Player: Treasure Map: the Coder walks to the next stop
    end
```

### 2.3 Final Challenge and the Endings

```mermaid
sequenceDiagram
    actor Player
    participant FUI as FinalUI
    participant ST as StoryUI
    participant BW as BossWatcher
    participant GS as GameSession
    participant FC as FinalChallenge
    participant Cell as BugCell

    GS->>FC: StartFinalChallenge() after the Legend map
    FUI->>ST: Play(BossScene)
    ST-->>Player: The darkness, the Overlord laughs, the shivering Coder asks for help
    Player->>ST: READY TO GO
    FUI-->>Player: The broken program, Wrong fixes 0 / 3
    BW-->>Player: I am watching you, little coder.

    loop until all errors are fixed, the 4th wrong fix, or 5 bugs
        opt once: Show Hint
            Player->>FUI: Show Hint
            FUI->>GS: UseFinalHint()
            GS->>FC: UseHint()
            FC-->>FUI: first line with an error and its clue (the line turns gold)
        end
        Player->>FUI: Click a line
        FUI->>GS: SelectLine(line)
        alt The line has no error
            GS->>Cell: AddBug()
            BW-->>Player: Another Byte Spider enters her cell.
        else The line has an error
            FUI-->>Player: Show 4 possible fixes
            Player->>FUI: Choose a fix
            FUI->>GS: SubmitFix(line, fix)
            GS->>FC: CheckFix(line, fix)
            alt Right fix
                FC-->>FUI: Fixed: the line turns green
            else Wrong fix
                FC->>FC: mistakes = mistakes + 1
                BW-->>Player: The Overlord warns how many mistakes are left
            end
        end
    end

    alt All errors fixed (Victory)
        FC-->>FUI: RevealPasscode()
        FUI->>ST: Play(VictoryBattle)
        ST-->>Player: The power ball hits the Overlord, he growls and gives the passcode
        FUI-->>Player: The map: the Coder walks to her cell
        FUI->>ST: Play(VictoryRescue)
        ST-->>Player: Firewall Dungeon: the passcode is typed, the cell opens, the hug
        FUI-->>Player: Victory screen: Main Menu or Try Again
    else The 4th wrong fix (BadEnding)
        FUI->>ST: Play(DefeatScene)
        ST-->>Player: The Coder cries, the Overlord laughs
        FUI-->>Player: Bad ending screen: the girl cries, Main Menu or Try Again
    else 5 bugs in the cell (GameOver)
        FUI-->>Player: Defeat scene, then the game over screen
    end
```

### 2.4 Pause, Resume and Leave the Adventure

```mermaid
sequenceDiagram
    actor Player
    participant PU as PauseUI
    participant GM as GameManager
    participant T as CountdownTimer
    participant AU as AudioManager
    participant UI as UIManager

    Player->>PU: Pause button or Esc
    PU->>GM: PauseGame()
    GM->>T: Pause()
    AU-->>Player: The music becomes quieter
    PU-->>Player: Pause screen: Resume, Sound, Leave the Adventure

    alt Resume
        Player->>PU: Resume (or Esc)
        PU->>GM: ResumeGame()
        GM->>T: Resume() only if it was running before
        PU-->>Player: Back to the same screen
    else Leave the Adventure
        Player->>PU: Leave the Adventure
        PU-->>Player: Leave the Adventure? All progress will be lost.
        alt Yes
            Player->>PU: Confirm
            PU->>UI: LeaveAdventure()
            UI->>GM: AbandonAdventure()
            UI-->>Player: Main menu
        else No
            Player->>PU: Cancel
            PU-->>Player: Back to the pause screen
        end
    end
```

---

## 3. Activity Diagram (Whole Game Flow)

```mermaid
flowchart TD
    Start(("Start")) --> Menu["Show main menu"]
    Menu --> Choice{"Player selects"}
    Choice -- "How to Play" --> Help["Show instructions"]
    Help --> Menu
    Choice -- "Sound On/Off" --> Sound["Turn sound on or off (saved)"]
    Sound --> Menu
    Choice -- "Exit" --> Quit(("End"))
    Choice -- "Start Adventure" --> Brief["Briefing: the story, how it works, the warning"]

    Brief --> Lang["Player chooses 1 of 9 languages"]
    Lang --> Init["Bugs = 0, streak = 0, level = Beginner"]
    Init --> Draw["Draw this level's questions at random: 12, 10, 8 or 5 of 17, 15, 13 or 10"]
    Draw --> Intro["Level introduction with her cell"]
    Intro --> Warn["Warning card: type, time limit, her cell"]
    Warn --> Ask["Show question and start the timer"]
    Ask --> HintQ{"Professional or Legend?"}
    HintQ -- "Yes" --> Hint["One hint is available"]
    HintQ -- "No" --> Wait
    Hint --> Wait["Player answers or time runs out"]
    Wait --> Correct{"Answer correct?"}

    Correct -- "Yes" --> StreakUp["streak = streak + 1"]
    StreakUp --> Streak3{"streak = 3 and bugs > 0?"}
    Streak3 -- "Yes" --> Remove["Remove 1 bug, streak = 0, the Coder praises the player"]
    Streak3 -- "No" --> More
    Remove --> More

    Correct -- "No or time up" --> AddBug["Add 1 bug, streak = 0, a Byte Spider drops"]
    AddBug --> Five{"bugs = 5?"}
    Five -- "Yes" --> Over["Defeat scene, game over: all progress lost"]
    Five -- "No" --> More

    More{"More questions in this level?"}
    More -- "Yes" --> Warn
    More -- "No" --> Map["Treasure Map: the Coder walks to the next stop"]
    Map --> Last{"Legend level completed?"}
    Last -- "No" --> NextL["Go to the next level"]
    NextL --> ProQ{"Next level is Professional?"}
    ProQ -- "Yes" --> ProScene["Story scene: the serious Coder explains the last levels"]
    ProQ -- "No" --> Draw
    ProScene --> Draw

    Last -- "Yes" --> Boss["Story scene: the Overlord in the dark"]
    Boss --> Prog["Show the program with errors, mistakes = 0, one free hint"]
    Prog --> Pick["Player clicks a line (or uses the hint)"]
    Pick --> HasErr{"Does the line have an error?"}
    HasErr -- "No" --> FinalBug["Add 1 bug to the cell"]
    FinalBug --> Five2{"bugs = 5?"}
    Five2 -- "Yes" --> Over
    Five2 -- "No" --> Pick
    HasErr -- "Yes" --> Fix["Player chooses one of 4 fixes"]
    Fix --> FixOK{"Fix correct?"}
    FixOK -- "No" --> Mist["mistakes = mistakes + 1"]
    Mist --> Over3{"mistakes > 3?"}
    Over3 -- "No" --> Pick
    Over3 -- "Yes" --> Bad["Defeat scene, bad ending: the cipher is sealed"]
    FixOK -- "Yes" --> AllFixed{"All errors fixed?"}
    AllFixed -- "No" --> Pick
    AllFixed -- "Yes" --> Battle["The power ball hits the Overlord; he gives the passcode"]
    Battle --> Rescue["The map to her cell; in the Firewall Dungeon the passcode opens the cell; the hug"]
    Rescue --> Win["Victory screen"]

    Over --> EndChoice{"Main Menu or Try Again?"}
    Bad --> EndChoice
    Win --> EndChoice
    EndChoice -- "Try Again" --> Init
    EndChoice -- "Main Menu" --> Menu
```

Pause is possible at any moment of an adventure (Pause button or Esc): the timer stops and the game
waits; Resume continues, and Leave the Adventure goes back to the main menu (see sequence diagram 2.4).

---

## 4. Class Diagrams

The code has two parts. The game rules (namespace `Eden.Core`) are plain C# classes that know nothing
about Unity, so the rules test can check them on their own. The screens (namespaces `Eden.Game` and
`Eden.UI`) are Unity components that show the rules to the player.
`-` means private, `+` means public, `$` means static, and `<<static>>` is a class with only static members.

### 4.1 The Game Rules (Eden.Core)

```mermaid
classDiagram
    direction TB

    class GameRules {
        <<static>>
        +int MaxBugs = 5$
        +int StreakToRemoveBug = 3$
        +int MaxFinalMistakes = 3$
        +int FinalHints = 1$
        +QuestionCount(level)$ int
        +TimeLimit(level)$ float
        +HintAllowed(level)$ bool
        +IsLastLevel(level)$ bool
    }

    class GameSession {
        -QuestionBank bank
        -List~Question~ levelQuestions
        -int questionIndex
        -bool hintUsed
        +GameState State
        +Difficulty Level
        +BugCell Cell
        +CountdownTimer Timer
        +FinalChallenge Final
        +int CorrectAnswers
        +int WrongAnswers
        +Start() void
        +NextLevel() void
        +BeginQuestion() void
        +UseHint() string
        +SubmitAnswer(choiceIndex) AnswerResult
        +TimeUp() AnswerResult
        +StartFinalChallenge() void
        +SelectLine(lineNumber) FixResult
        +SubmitFix(lineNumber, fixIndex) FixResult
        +UseFinalHint() ProgramError
    }

    class AnswerResult {
        +bool IsCorrect
        +bool TimedOut
        +int CorrectIndex
        +string Explanation
        +bool BugAdded
        +bool BugRemoved
        +int BugCount
        +bool LevelCompleted
        +bool GameOver
    }

    class BugCell {
        +int BugCount
        +int CorrectStreak
        +bool IsFull
        +AddBug() void
        +AddCorrect() bool
        +Reset() void
    }

    class CountdownTimer {
        +float TimeLimit
        +float TimeLeft
        +bool IsRunning
        +bool IsPaused
        +Start(timeLimit) void
        +Stop() void
        +Pause() void
        +Resume() void
        +Tick(deltaSeconds) bool
    }

    class QuestionBank {
        -QuestionSet set
        -Random random
        +Language Language
        +GetAll(level) List~Question~
        +DrawLevel(level) List~Question~
    }

    class QuestionSet {
        +string language
        +Question[] questions
        +FinalChallengeData finalChallenge
    }

    class Question {
        +int id
        +Difficulty Difficulty
        +QuestionType Type
        +string text
        +string code
        +string[] choices
        +int correctIndex
        +string hint
        +string explanation
        +CheckAnswer(choiceIndex) bool
    }

    class FinalChallenge {
        -FinalChallengeData data
        +int Mistakes
        +int HintsLeft
        +int HintedLine
        +string[] Lines
        +int FixedCount
        +bool IsAllFixed
        +bool IsFailed
        +GetError(lineNumber) ProgramError
        +SelectLine(lineNumber) FixResult
        +CheckFix(lineNumber, fixIndex) FixResult
        +UseHint() ProgramError
        +RevealPasscode() string
    }

    class FinalChallengeData {
        +string title
        +string[] lines
        +ProgramError[] errors
        +string passcode
    }

    class ProgramError {
        +int line
        +string[] fixChoices
        +int correctFixIndex
        +string explanation
        +string hint
        +bool isFixed
    }

    class Language {
        <<enumeration>>
        Python
        Java
        CSharp
        JavaScript
        TypeScript
        CPlusPlus
        Rust
        SQL
        PHP
    }

    class Difficulty {
        <<enumeration>>
        Beginner
        Amateur
        Professional
        Legend
    }

    class QuestionType {
        <<enumeration>>
        MultipleChoice
        FindError
        CorrectModule
        CorrectLoop
        CorrectDataStructure
        QuickQuestion
    }

    class GameState {
        <<enumeration>>
        NotStarted
        Playing
        LevelComplete
        FinalChallenge
        Victory
        GameOver
        BadEnding
    }

    class FixResult {
        <<enumeration>>
        NeedsFix
        Fixed
        WrongFix
        LineIsFine
        AlreadyFixed
    }

    GameSession "1" --> "1" QuestionBank : draws questions from
    GameSession "1" *-- "1" BugCell : has
    GameSession "1" *-- "1" CountdownTimer : has
    GameSession "1" *-- "0..1" FinalChallenge : runs
    GameSession ..> AnswerResult : returns
    GameSession ..> GameRules : follows
    GameSession --> GameState
    QuestionBank "1" o-- "1" QuestionSet : reads
    QuestionSet "1" o-- "55" Question : holds
    QuestionSet "1" o-- "1" FinalChallengeData : holds
    FinalChallenge "1" --> "1" FinalChallengeData : built from
    FinalChallengeData "1" *-- "many" ProgramError : contains
    FinalChallenge ..> FixResult : returns
    Question --> Difficulty
    Question --> QuestionType
    QuestionBank --> Language
```

### 4.2 The Screens and Unity (Eden.Game and Eden.UI)

```mermaid
classDiagram
    direction TB

    class GameManager {
        +GameSession Session
        +bool IsPaused
        +LevelStarted event
        +QuestionReady event
        +TimerChanged event
        +AnswerResolved event
        +LevelCompleted event
        +FinalStarted event
        +GameEnded event
        +StartAdventure(language) bool
        +EnterLevel() void
        +BeginQuestion() void
        +UseHint() string
        +SubmitAnswer(choiceIndex) void
        +Continue() void
        +NextLevel() void
        +SelectLine(lineNumber) FixResult
        +SubmitFix(lineNumber, fixIndex) FixResult
        +PauseGame() void
        +ResumeGame() void
        +RestartGame() void
        +AbandonAdventure() void
        +ExitGame() void
    }

    class QuestionLoader {
        <<static>>
        +Exists(language)$ bool
        +Load(language)$ QuestionBank
    }

    class AudioManager {
        +bool SoundOn$
        +Play(sfx)$ void
        +ToggleSound()$ void
        -WantedMusic() AudioClip
    }

    class UIManager {
        +Show(panel) void
        +ShowMainMenu() void
        +OpenBriefing() void
        +OpenLanguageChoice() void
        +ShowLevelIntro() void
        +AskToLeaveAdventure() void
        +LeaveAdventure() void
    }

    class BriefingScene {
        +ShowPage(page) void
    }

    class QuestionUI {
        +ShowWarning(session) void
        +ShowQuestion(session) void
        +ShowTimer(secondsLeft, limit) void
        +ShowResult(result, chosenIndex, cell) void
        +ShowMap(session) void
        +ShowGameOver() void
        +ShowVictoryMap(onContinue) void
    }

    class ReactionUI {
        +HideAll() void
    }

    class MapWalker {
        +Play(finished, line) void
    }

    class FinalUI {
        +ShowBoss(final) void
        +ShowFinal(session) void
        +ClickLine(lineNumber) void
        +ClickFix(fixIndex) void
        +ClickHint() void
        +Refresh() void
        +ShowVictory(session) void
    }

    class BossWatcher {
        +Say(line, delay) void
    }

    class StoryUI {
        +Play(beats, lastButton, done, passcode) void
        +ProfessionalScene()$ Beat[]
        +BossScene()$ Beat[]
        +VictoryBattle(passcode)$ Beat[]
        +VictoryRescue(passcode)$ Beat[]
        +DefeatScene(cipherSealed)$ Beat[]
    }

    class Beat {
        +string text
        +Speaker speaker
        +Face coder
        +bool overlord
        +bool overlordHurt
        +bool dark
        +bool shiver
        +Picture picture
        +Ball ball
        +bool typePasscode
        +bool heart
        +bool castle
        +Cue[] sounds
    }

    class PauseUI {
        +OpenPause() void
        +Resume() void
        +ConfirmLeave() void
    }

    class SoundToggle
    class IdleMotion
    class PopIn

    class ShooSpider {
        +Vector2 away
        +float distance
        +float runTime
        +Vector2 hideTime
        +float returnTime
        +OnPointerClick(eventData) void
    }

    class GameText {
        <<static>>
        +Name(language)$ string
        +LevelDetails(level)$ string
        +MapMessage(finished)$ string
        +string[] BossScene$
        +VictoryBattle(passcode)$ string[]
        +VictoryRescue(passcode)$ string[]
        +DefeatScene(cipherSealed)$ string[]
    }

    class Sfx {
        <<enumeration>>
        Click
        Correct
        Wrong
        BugOut
        Tick
        ClockTick
        ClockTock
        TimeUp
        LevelComplete
        Boss
        Victory
        Defeat
        OverlordLaugh
        OverlordGrowl
        Laugh
        GirlCry
        KeyBeep
        AccessGranted
        CellOpen
        EdenSaved
        DefeatScene
        PowerBall
        BallThrow
        BallHit
        Step
        Hop
        Tension
        HintUnlock
        BattleWon
        SpiderScurry
    }

    GameManager "1" --> "1" GameSession : runs the rules
    GameManager ..> QuestionLoader : loads the language
    UIManager --> GameManager : starts and leaves
    UIManager *-- BriefingScene
    UIManager *-- PauseUI
    UIManager --> StoryUI : Professional scene
    QuestionUI --> UIManager : shows its screens
    QuestionUI ..> GameManager : listens to its events
    QuestionUI *-- MapWalker
    QuestionUI --> StoryUI : defeat scene (5 bugs)
    ReactionUI ..> GameManager : listens to AnswerResolved
    FinalUI --> UIManager : shows its screens
    FinalUI --> QuestionUI : map to her cell, game over
    FinalUI ..> GameManager : listens to FinalStarted
    FinalUI *-- BossWatcher
    FinalUI --> StoryUI : Overlord and ending scenes
    StoryUI *-- "many" Beat : plays
    PauseUI --> GameManager : pause and resume
    AudioManager ..> GameManager : listens to its events
    StoryUI ..> AudioManager : plays the scene sounds
    AudioManager --> Sfx
    SoundToggle ..> AudioManager : Sound On/Off
    ShooSpider ..> AudioManager : plays SpiderScurry
    ShooSpider ..> IdleMotion : pauses it while the spider runs away
    StoryUI ..> GameText : formal words
    QuestionUI ..> GameText
    FinalUI ..> GameText
```

Small helpers not drawn with links: `SoundToggle` (a Sound On/Off button), `IdleMotion` (gentle breathing
of the characters), `PopIn` (a screen part that pops in). `ShooSpider` makes a Byte Spider on the language screen
run away when it is tapped and creep back a few seconds later. `Sfx` lists all 30 sound effects of `AudioManager.cs`:
each one is a WAV file of the same name (for example `BattleWon` is `battle_won.wav`).
