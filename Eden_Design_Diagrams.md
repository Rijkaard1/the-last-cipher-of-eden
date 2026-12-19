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

One sequence diagram for each of the 17 use cases of section 1 (UC1 to UC17). Diagram 2.n is the use case UCn.
When a use case includes or extends another one, the diagram shows it as a note that points to the diagram of that use case.

### 2.1 UC1 Start Adventure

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

    Player->>UI: Select Start Adventure on the main menu
    UI->>UI: OpenBriefing()
    UI->>BR: ShowPage(0)
    BR-->>Player: Briefing page 1 of 3
    Note over Player,BR: include UC3 Read Story and Briefing (diagram 2.3)
    Note over Player,UI: include UC4 Choose Programming Language (diagram 2.4)
    Player->>UI: Begin
    UI->>GM: StartAdventure(language)
    GM->>QL: Load(language)
    alt The question file is found
        QL-->>GM: QuestionBank (55 questions and the final program)
        GM->>GS: new GameSession(bank)
        GM->>GS: Start()
        GS->>Cell: Reset() bugs = 0, streak = 0
        GS->>QB: DrawLevel(Beginner)
        QB-->>GS: 12 of the 17 Beginner questions in a random order
        GM-->>UI: LevelStarted(Beginner)
        UI-->>Player: Level introduction with her cell (no Byte Spiders yet)
    else No question file
        GM-->>UI: false (nothing changes)
    end
```

### 2.2 UC2 View How to Play

```mermaid
sequenceDiagram
    actor Player
    participant UI as UIManager

    Player->>UI: Select How to Play on the main menu
    UI->>UI: Show(howToPlayPanel)
    UI-->>Player: The instructions screen fades in
    Player->>UI: Back
    UI->>UI: ShowMainMenu()
    UI-->>Player: The main menu fades in
```

### 2.3 UC3 Read Story and Briefing

```mermaid
sequenceDiagram
    actor Player
    participant UI as UIManager
    participant GT as GameText
    participant BR as BriefingScene

    UI->>UI: OpenBriefing() starts at page 1
    loop until the last page
        UI->>GT: BriefingHeadings and BriefingBodies for the page
        GT-->>UI: Heading and text
        UI->>BR: ShowPage(page)
        BR-->>Player: Page 1 the sad Coder tells the story, page 2 how the game works
        alt Next
            Player->>UI: Next
            UI->>UI: page = page + 1
        else Back on page 2 or 3
            Player->>UI: Back
            UI->>UI: page = page - 1
        end
    end
    UI->>BR: ShowPage(last page)
    BR-->>Player: Page 3 the warning with the Byte Spider. The button now says I Understand
    Player->>UI: I Understand
    UI->>UI: OpenLanguageChoice()
    UI-->>Player: The language screen
    Note over Player,UI: Back on page 1 returns to the main menu
```

### 2.4 UC4 Choose Programming Language

```mermaid
sequenceDiagram
    actor Player
    participant UI as UIManager
    participant QL as QuestionLoader
    participant GM as GameManager

    UI->>UI: OpenLanguageChoice() with no language chosen
    loop for each of the 9 languages
        UI->>QL: Exists(language)
        QL-->>UI: true or false
    end
    UI-->>Player: 9 language buttons (Ready or Coming soon). Begin is disabled
    Player->>UI: Choose one language
    UI->>UI: SelectLanguage(language)
    UI-->>Player: The language is marked Selected and Begin is enabled
    opt The player changes the mind
        Player->>UI: Choose another language
        UI-->>Player: The new language is marked Selected
    end
    Player->>UI: Begin
    UI->>GM: StartAdventure(language)
    Note over UI,GM: The language stays the same until the adventure ends. The adventure then goes on as in diagram 2.1
```

### 2.5 UC5 Answer Question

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
    Note over Player,QUI: include UC6 View Question Warning (diagram 2.6)
    QUI-->>Player: Question, code and 4 answers

    loop every frame while the timer runs
        GM->>T: Tick(deltaTime)
        GM-->>QUI: TimerChanged(secondsLeft)
    end

    opt Professional or Legend level
        Note over Player,QUI: extend UC7 Use Hint (diagram 2.7)
    end

    alt The player answers in time
        Player->>QUI: Select an answer
        QUI->>GM: SubmitAnswer(choice)
        GM->>GS: SubmitAnswer(choice)
    else The time runs out
        GM->>GS: TimeUp() counts as wrong
    end
    GS->>T: Stop()

    alt The answer is correct
        GS->>Cell: AddCorrect()
        opt 3 correct in a row and bugs above 0
            Cell->>Cell: remove 1 bug, streak = 0
        end
    else The answer is wrong or the time ran out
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
        Note over Player,QUI: extend UC8 Receive Map Reward (diagram 2.8)
    end
```

### 2.6 UC6 View Question Warning

```mermaid
sequenceDiagram
    actor Player
    participant GM as GameManager
    participant QUI as QuestionUI
    participant GS as GameSession
    participant T as CountdownTimer

    GM->>QUI: QuestionReady(question)
    QUI->>GS: Level, QuestionNumber, TimeLimit, HintAvailable, Cell
    GS-->>QUI: The details of the question
    QUI-->>Player: Warning card: level and question number, type of question, time limit, her cell with the Bugs
    Note over QUI,T: The timer has not started. The player can read the card for as long as needed
    Player->>QUI: Ready
    QUI->>GM: BeginQuestion()
    GM->>GS: BeginQuestion()
    GS->>T: Start(timeLimit)
    QUI-->>Player: The question appears with its 4 answers
```

### 2.7 UC7 Use Hint

```mermaid
sequenceDiagram
    actor Player
    participant QUI as QuestionUI
    participant FUI as FinalUI
    participant GM as GameManager
    participant GS as GameSession
    participant FC as FinalChallenge

    alt A question in the Professional or Legend level (extends UC5)
        Player->>QUI: Show Hint
        QUI->>GM: UseHint()
        GM->>GS: UseHint()
        GS->>GS: hintUsed = true
        GS-->>GM: The hint of the question
        GM-->>QUI: Hint text
        QUI-->>Player: Hint: the clue is shown and the button is disabled
        Note over Player,QUI: One hint for each question. Beginner and Amateur have no hint button
    else The final challenge (extends UC9)
        Player->>FUI: Show Hint
        FUI->>GS: UseFinalHint()
        GS->>FC: UseHint()
        FC-->>GS: The first error that is not fixed (HintsLeft = 0)
        GS-->>FUI: ProgramError with its line and clue
        FUI-->>Player: The line turns gold and the clue is shown
        Note over Player,FUI: One free hint. It costs no Bug and no mistake
    end
```

### 2.8 UC8 Receive Map Reward

```mermaid
sequenceDiagram
    actor Player
    participant QUI as QuestionUI
    participant GM as GameManager
    participant AU as AudioManager
    participant MW as MapWalker
    participant GS as GameSession
    participant UI as UIManager

    Player->>QUI: Continue after the last answer of the level
    QUI->>GM: Continue()
    GM-->>QUI: LevelCompleted(level)
    GM-->>AU: LevelCompleted(level)
    AU-->>Player: The level complete sound
    QUI->>QUI: ShowMap(session)
    QUI-->>Player: Level Complete: Correct, Wrong and Bugs in the cell
    QUI->>MW: Play(stop, line)
    MW-->>Player: The Coder says You have done it, walks along the red route to the next stop and hops
    Player->>QUI: Follow the Map
    QUI->>GM: NextLevel()
    alt The Legend level was finished
        GM->>GS: StartFinalChallenge()
        GM-->>QUI: FinalStarted(final) goes to FinalUI
        Note over Player,GM: The adventure goes on as in diagram 2.9
    else Another level follows
        GM->>GS: NextLevel() draws the questions of the next level
        GM-->>UI: LevelStarted(next level)
        UI-->>Player: Level introduction (before Professional, a story scene first)
    end
```

### 2.9 UC9 Fix Final Program

```mermaid
sequenceDiagram
    actor Player
    participant FUI as FinalUI
    participant BW as BossWatcher
    participant GS as GameSession
    participant FC as FinalChallenge
    participant Cell as BugCell

    GS->>FC: StartFinalChallenge() after the Legend map
    Note over Player,FUI: include UC10 Watch Story Scene: the Overlord appears (diagram 2.10)
    FUI-->>Player: The broken program, Wrong fixes 0 / 3
    BW-->>Player: I am watching you, little coder

    loop until all errors are fixed, the 4th wrong fix, or 5 bugs
        opt Once
            Note over Player,FUI: extend UC7 Use Hint (diagram 2.7)
        end
        Player->>FUI: Click a line
        FUI->>GS: SelectLine(line)
        alt The line has no error
            GS->>Cell: AddBug()
            BW-->>Player: Another Byte Spider enters her cell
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

    alt All errors are fixed (Victory)
        FC-->>FUI: RevealPasscode()
        Note over Player,FUI: include UC10 Watch Story Scene: the battle, the rescue (diagram 2.10)
        FUI-->>Player: Victory screen: Main Menu or Try Again
    else The 4th wrong fix (BadEnding)
        Note over Player,FUI: include UC10 Watch Story Scene: the defeat (diagram 2.10)
        FUI-->>Player: Bad ending screen: Main Menu or Try Again
    else 5 bugs in the cell (GameOver)
        FUI-->>Player: Defeat scene, then the game over screen
    end
```

### 2.10 UC10 Watch Story Scene

```mermaid
sequenceDiagram
    actor Player
    participant SC as FinalUI or UIManager
    participant ST as StoryUI
    participant AU as AudioManager

    SC->>ST: Play(scene, lastButtonText, onDone)
    ST->>ST: Show the first Beat
    loop for each Beat of the scene
        ST-->>Player: The characters with their faces, the speech bubble and the effects
        ST->>AU: Play(sound cues of the Beat)
        AU-->>Player: The sound effects of the Beat
        Player->>ST: Next
    end
    ST-->>Player: The last Beat: the button shows Continue, READY TO GO or Follow the Map
    Player->>ST: The last button
    ST->>SC: onDone()
    SC-->>Player: The screen that follows the scene
    Note over Player,SC: The scenes: before Professional, the Overlord, the victory battle, the rescue, the defeat
```

### 2.11 UC11 Pause Game

```mermaid
sequenceDiagram
    actor Player
    participant PU as PauseUI
    participant GM as GameManager
    participant T as CountdownTimer
    participant AU as AudioManager

    Player->>PU: Pause button or Esc
    PU->>PU: OpenPause() checks that an adventure is going on
    alt No adventure (menus and ending screens)
        PU-->>Player: Nothing happens
    else An adventure is going on
        PU->>GM: PauseGame()
        GM->>GM: IsPaused = true
        GM->>T: Pause() holds a running countdown
        AU->>GM: Reads IsPaused
        AU-->>Player: The music drops to 30 percent
        PU-->>Player: Paused pop-up: Back to Menu, Resume, Sound. The question is hidden
    end
```

### 2.12 UC12 Resume Game

```mermaid
sequenceDiagram
    actor Player
    participant PU as PauseUI
    participant GM as GameManager
    participant T as CountdownTimer
    participant AU as AudioManager

    Note over PU,GM: The Paused pop-up is open (diagram 2.11)
    Player->>PU: Resume or Esc
    PU->>GM: ResumeGame()
    GM->>GM: IsPaused = false
    alt The state is Playing
        GM->>T: Resume()
        Note over GM,T: The countdown goes on only if Pause() held it. A stopped timer stays stopped
    else Level introduction, map or final challenge
        Note over GM,T: There is no countdown to continue
    end
    PU->>PU: Close()
    AU->>GM: Reads IsPaused
    AU-->>Player: The music returns to full volume
    PU-->>Player: Back to the same screen
```

### 2.13 UC13 Leave Adventure

```mermaid
sequenceDiagram
    actor Player
    participant PU as PauseUI
    participant UI as UIManager
    participant GM as GameManager

    Note over PU,GM: extend UC11 Pause Game: the Paused pop-up is open. The Menu button of the level introduction starts here too
    Player->>PU: Back to Menu
    PU->>PU: ConfirmLeave()
    PU-->>Player: Leave the Adventure? All progress will be lost. Leave or Stay
    alt Leave
        Player->>PU: Leave
        PU->>PU: Close()
        PU->>UI: LeaveAdventure()
        UI->>GM: AbandonAdventure()
        GM->>GM: Session = null, IsPaused = false
        UI->>UI: ShowMainMenu()
        UI-->>Player: The main menu
    else Stay or Esc
        Player->>PU: Stay
        PU->>PU: OpenPause()
        PU-->>Player: Back to the Paused pop-up
    end
```

### 2.14 UC14 Turn Sound On or Off

```mermaid
sequenceDiagram
    actor Player
    participant ST as SoundToggle
    participant AU as AudioManager
    participant PP as PlayerPrefs

    alt The Sound button (main menu or Paused pop-up)
        Player->>ST: Click Sound
        ST->>AU: ToggleSound()
    else The M key on any screen
        Player->>AU: Press M
        AU->>AU: ToggleSound()
    end
    AU->>AU: SetSound(not SoundOn)
    AU->>PP: SetInt(Eden.SoundOn, 1 or 0)
    AU->>PP: Save()
    AU-->>Player: All music and sound effects are muted or play again
    AU-->>ST: SoundChanged
    ST->>ST: Refresh()
    ST-->>Player: The button shows Sound: On or Sound: Off
    Note over AU,PP: The next time the game starts, AudioManager reads the saved choice
```

### 2.15 UC15 Try Again

```mermaid
sequenceDiagram
    actor Player
    participant ES as FinalUI or QuestionUI
    participant GM as GameManager
    participant QL as QuestionLoader
    participant GS as GameSession
    participant Cell as BugCell
    participant QB as QuestionBank
    participant UI as UIManager

    Note over ES,GM: An ending screen is open: victory, bad ending or game over
    Player->>ES: Try Again
    ES->>GM: RestartGame()
    GM->>GM: language = Session.Language
    GM->>GM: StartAdventure(language)
    GM->>QL: Load(language)
    QL-->>GM: QuestionBank
    GM->>GS: new GameSession(bank)
    GM->>GS: Start()
    GS->>Cell: Reset() bugs = 0, streak = 0
    GS->>QB: DrawLevel(Beginner)
    QB-->>GS: 12 questions in a new random order
    GM-->>UI: LevelStarted(Beginner)
    UI-->>Player: Level introduction of the Beginner level (the same language)
```

### 2.16 UC16 Return to Main Menu

```mermaid
sequenceDiagram
    actor Player
    participant ES as FinalUI or QuestionUI
    participant UI as UIManager
    participant GM as GameManager

    Note over ES,UI: An ending screen is open: victory, bad ending or game over
    Player->>ES: Main Menu
    ES->>UI: LeaveAdventure()
    UI->>GM: AbandonAdventure()
    GM->>GM: Session = null, IsPaused = false
    UI->>UI: ShowMainMenu()
    UI-->>Player: The main menu
    Note over Player,UI: There is no question here: the adventure is over, so nothing can be lost
```

### 2.17 UC17 Exit Game

```mermaid
sequenceDiagram
    actor Player
    participant UI as UIManager
    participant GM as GameManager
    participant APP as Application

    Player->>UI: Exit on the main menu
    UI->>GM: ExitGame()
    GM->>APP: Quit()
    APP-->>Player: The game window closes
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
waits; Resume continues, and Leave the Adventure goes back to the main menu (see sequence diagrams 2.11 to 2.13).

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
