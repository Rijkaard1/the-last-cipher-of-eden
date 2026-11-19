using System.Collections.Generic;
using Eden.Core;
using Eden.Game;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// The end of the adventure: the Boss Bug's introduction, the final challenge
    /// (click a wrong line of the program, then choose its fix), and the two endings.
    /// The fields are filled in by the menu command  Eden > Build Main Scene.
    /// </summary>
    public class FinalUI : MonoBehaviour
    {
        public static readonly Color LineColor = new Color32(0x16, 0x1B, 0x30, 0xFF);
        public static readonly Color CodeColor = new Color32(0xD8, 0xE6, 0xC8, 0xFF);

        public UIManager ui;
        public QuestionUI play;

        [Header("Boss Bug introduction")]
        public GameObject bossPanel;
        public Text bossSubtitle;
        public Button bossButton;

        [Header("Final challenge: top bar")]
        public GameObject finalPanel;
        public Text mistakesText;
        public Image[] bugDots;
        [Tooltip("True when the bug counter shows small Byte Spiders instead of dots (set by Eden > Build Main Scene).")]
        public bool spiderIcons;

        [Header("Final challenge: the program")]
        public Button[] lineButtons;
        public Text[] lineNumbers;
        public Text[] lineTexts;

        [Header("Final challenge: the fixes")]
        public Text fixedText;
        public Text sideHint;
        public GameObject fixGroup;
        public Text fixTitle;
        public Button[] fixButtons;
        public Text[] fixLabels;
        public Text feedbackText;
        public Button endButton;
        public Text endLabel;

        [Header("Final challenge: the hint (one, free)")]
        public Button hintButton;
        public Text hintLabel;

        [Header("Characters")]
        [Tooltip("Plays the scene after the Legend level (the Overlord appears); null in an older scene.")]
        public StoryUI story;
        [Tooltip("The Overlord peeking in from the corner of the final program, warning after each mistake.")]
        public BossWatcher watcher;

        [Header("Victory")]
        public GameObject victoryPanel;
        public Text passcodeText;
        public Text victoryStats;
        public Button victoryMenuButton;
        public Button victoryRetryButton;

        [Header("Bad ending")]
        public GameObject badPanel;
        public Button badRetryButton;
        public Button badMenuButton;

        private GameSession session;
        private int selectedLine = -1;
        private readonly HashSet<int> clearedLines = new HashSet<int>();                     // accused, but had no error
        private readonly Dictionary<int, HashSet<int>> triedFixes = new Dictionary<int, HashSet<int>>();

        private void Awake()
        {
            bossButton.onClick.AddListener(() => ShowFinal(GameManager.Instance.Session));
            for (int i = 0; i < lineButtons.Length; i++)
            {
                int lineNumber = i + 1;
                lineButtons[i].onClick.AddListener(() => ClickLine(lineNumber));
            }
            for (int i = 0; i < fixButtons.Length; i++)
            {
                int index = i;
                fixButtons[i].onClick.AddListener(() => ClickFix(index));
            }
            endButton.onClick.AddListener(ShowEnding);
            if (hintButton != null)   // null until the scene is rebuilt with Eden > Build Main Scene
                hintButton.onClick.AddListener(ClickHint);
            victoryMenuButton.onClick.AddListener(ui.LeaveAdventure);
            if (victoryRetryButton != null)   // null until the scene is rebuilt with Eden > Build Main Scene
                victoryRetryButton.onClick.AddListener(() => GameManager.Instance.RestartGame());
            badMenuButton.onClick.AddListener(ui.LeaveAdventure);
            badRetryButton.onClick.AddListener(() => GameManager.Instance.RestartGame());
        }

        private void Start()
        {
            GameManager.Instance.FinalStarted += ShowBoss;
        }

        // ==================== TEST ONLY: remove before the game is released ====================
        //   F11 = the final challenge is solved: every remaining error gets its right fix
        //         (then click Open the Cell to watch the whole victory)
        //   F12 = the final challenge is lost: wrong fixes until the fourth one (the bad ending)
        // To remove: delete this block (with the GameManager test keys).
        private void Update()
        {
            if (session == null || session.State != GameState.FinalChallenge) return;
            if (!finalPanel.activeInHierarchy || GameManager.Instance.IsPaused) return;

            if (Input.GetKeyDown(KeyCode.F11))
            {
                for (int line = 1; line <= session.Final.Lines.Length; line++)
                {
                    var error = session.Final.GetError(line);
                    if (error != null && !error.isFixed) session.SubmitFix(line, error.correctFixIndex);
                }
                selectedLine = -1;
                PlaySound(FixResult.Fixed);
                Refresh();
            }
            else if (Input.GetKeyDown(KeyCode.F12))
            {
                ProgramError target = null;
                for (int line = 1; line <= session.Final.Lines.Length && target == null; line++)
                {
                    var error = session.Final.GetError(line);
                    if (error != null && !error.isFixed) target = error;
                }
                if (target == null) return;
                int wrong = (target.correctFixIndex + 1) % target.fixChoices.Length;
                for (int i = 0; i < 10 && session.State == GameState.FinalChallenge; i++)
                    session.SubmitFix(target.line, wrong);
                selectedLine = -1;
                PlaySound(FixResult.WrongFix);
                if (watcher != null) watcher.Say(GameText.BossWins);
                Refresh();
            }
        }
        // ==================== end of TEST ONLY ====================

        // ------------------------------------------------------------ Boss Bug introduction

        public void ShowBoss(FinalChallenge final)
        {
            if (story != null)
            {
                // the story scene: the Coder's joy, the darkness, the Overlord, and READY TO GO
                story.Play(StoryUI.BossScene(), "READY TO GO", () => ShowFinal(GameManager.Instance.Session));
                return;
            }
            bossSubtitle.text = final.Title;   // a scene built before the story scene existed
            ui.Show(bossPanel);
        }

        // ------------------------------------------------------------ final challenge

        public void ShowFinal(GameSession current)
        {
            session = current;
            selectedLine = -1;
            clearedLines.Clear();
            triedFixes.Clear();
            feedbackText.text = "";
            endButton.gameObject.SetActive(false);
            Refresh();
            ui.Show(finalPanel);
        }

        /// <summary>The player says this line is wrong.</summary>
        public void ClickLine(int lineNumber)
        {
            if (session == null || session.State != GameState.FinalChallenge) return;

            var result = session.SelectLine(lineNumber);
            switch (result)
            {
                case FixResult.NeedsFix:
                    selectedLine = lineNumber;
                    feedbackText.text = "";
                    break;
                case FixResult.LineIsFine:
                    clearedLines.Add(lineNumber);
                    selectedLine = -1;
                    Say("Line " + lineNumber + " has no error. A Bug crawls into the cell.", QuestionUI.Red);
                    if (watcher != null)
                        watcher.Say(session.State == GameState.GameOver ? GameText.BossCellFull : GameText.BossLineIsFine);
                    break;
            }
            PlaySound(result);
            Refresh();
        }

        /// <summary>The player picks a fix for the selected line.</summary>
        public void ClickFix(int fixIndex)
        {
            if (session == null || session.State != GameState.FinalChallenge || selectedLine < 0) return;

            int line = selectedLine;
            var error = session.Final.GetError(line);
            var result = session.SubmitFix(line, fixIndex);
            PlaySound(result);
            switch (result)
            {
                case FixResult.Fixed:
                    selectedLine = -1;
                    Say("Line " + line + " is fixed. " + error.explanation, QuestionUI.Green);
                    break;
                case FixResult.WrongFix:
                    if (!triedFixes.ContainsKey(line)) triedFixes[line] = new HashSet<int>();
                    triedFixes[line].Add(fixIndex);
                    Say("That fix is wrong. Wrong fixes used: " + session.Final.Mistakes + " of " +
                        session.Final.MaxMistakes + " allowed.", QuestionUI.Red);
                    if (watcher != null)
                        watcher.Say(session.State == GameState.BadEnding ? GameText.BossWins
                                    : GameText.BossWrongFix(session.Final.MaxMistakes - session.Final.Mistakes));
                    break;
            }
            Refresh();
        }

        /// <summary>The one free hint: a line that still has an error turns gold, and its clue is shown.</summary>
        public void ClickHint()
        {
            if (session == null || session.State != GameState.FinalChallenge) return;

            var error = session.UseFinalHint();
            if (error != null)
                Say("Hint: look at line " + error.line + ". " + error.hint, UIManager.Gold);
            Refresh();
        }

        /// <summary>The sound for what just happened. An ending has its own sound.</summary>
        private void PlaySound(FixResult result)
        {
            switch (session.State)
            {
                case GameState.Victory: AudioManager.Play(Sfx.Victory); return;
                case GameState.BadEnding:
                case GameState.GameOver: AudioManager.Play(Sfx.Defeat); return;
            }
            if (result == FixResult.Fixed) AudioManager.Play(Sfx.Correct);
            else if (result == FixResult.WrongFix || result == FixResult.LineIsFine) AudioManager.Play(Sfx.Wrong);
        }

        private void Say(string message, Color color)
        {
            feedbackText.text = message;
            feedbackText.color = color;
        }

        /// <summary>Redraws the whole final screen from the current state of the challenge.</summary>
        public void Refresh()
        {
            var final = session.Final;
            bool open = session.State == GameState.FinalChallenge;

            // ---- top bar
            mistakesText.text = "Wrong fixes   " + Mathf.Min(final.Mistakes, final.MaxMistakes) + " / " + final.MaxMistakes;
            mistakesText.color = final.Mistakes >= final.MaxMistakes ? QuestionUI.Red : UIManager.Gold;
            QuestionUI.PaintBugs(bugDots, session.Cell.BugCount, spiderIcons);
            fixedText.text = "Errors fixed   " + final.FixedCount + " / " + final.ErrorCount;

            // ---- the program
            for (int i = 0; i < lineButtons.Length; i++)
            {
                bool used = i < final.Lines.Length;
                lineButtons[i].gameObject.SetActive(used);
                if (!used) continue;

                int number = i + 1;
                string code = final.Lines[i];
                var error = final.GetError(number);
                bool blank = string.IsNullOrWhiteSpace(code);
                bool isFixed = error != null && error.isFixed;
                bool cleared = clearedLines.Contains(number);
                bool hinted = number == final.HintedLine && !isFixed;   // the hint's line stays gold until fixed

                lineNumbers[i].text = number.ToString();
                lineNumbers[i].color = hinted ? UIManager.Gold : UIManager.Muted;
                lineTexts[i].text = code;
                lineTexts[i].color = cleared ? UIManager.Muted : (hinted ? UIManager.Gold : CodeColor);
                lineButtons[i].interactable = open && !blank && !isFixed && !cleared;
                lineButtons[i].image.color = isFixed ? QuestionUI.Green
                                           : number == selectedLine ? UIManager.SelectedColor
                                           : LineColor;
            }

            // ---- the fixes for the selected line
            bool choosing = open && selectedLine > 0;
            fixGroup.SetActive(choosing);
            sideHint.gameObject.SetActive(open && !choosing);
            if (choosing)
            {
                var error = final.GetError(selectedLine);
                fixTitle.text = "Choose the fix for line " + selectedLine;
                for (int i = 0; i < fixButtons.Length; i++)
                {
                    bool used = i < error.fixChoices.Length;
                    fixButtons[i].gameObject.SetActive(used);
                    if (!used) continue;
                    bool tried = triedFixes.ContainsKey(selectedLine) && triedFixes[selectedLine].Contains(i);
                    fixLabels[i].text = error.fixChoices[i].Trim();
                    fixButtons[i].interactable = !tried;
                    fixButtons[i].image.color = tried ? QuestionUI.Red : UIManager.ButtonColor;
                }
            }

            // ---- the hint button: shown while the challenge is open, until the hint is used
            if (hintButton != null)
            {
                hintButton.gameObject.SetActive(open);
                hintButton.interactable = final.HintsLeft > 0;
                if (hintLabel != null) hintLabel.text = final.HintsLeft > 0 ? "Show Hint" : "Hint Used";
            }

            // ---- the challenge is over: one button leads to the ending
            if (open) return;
            endButton.gameObject.SetActive(true);
            switch (session.State)
            {
                case GameState.Victory:
                    Say("The program runs. It prints the passcode:  " + final.RevealPasscode(), QuestionUI.Green);
                    endLabel.text = "Open the Cell";
                    break;
                case GameState.BadEnding:
                    Say("That was the fourth wrong fix. The cipher is sealed.", QuestionUI.Red);
                    endLabel.text = "Continue";
                    break;
                default:
                    Say("The fifth Bug crawls into the cell.", QuestionUI.Red);
                    endLabel.text = "Continue";
                    break;
            }
        }

        // ------------------------------------------------------------ endings

        private void ShowEnding()
        {
            switch (session.State)
            {
                case GameState.Victory: PlayVictory(); break;
                case GameState.BadEnding:
                    if (story != null) story.Play(StoryUI.DefeatScene(true), "Continue", ShowBadPanel);
                    else ShowBadPanel();
                    break;
                default: play.ShowGameOver(); break;   // five Bugs: the defeat scene plays there
            }
        }

        /// <summary>The bad ending screen; the girl cries in her cell.</summary>
        private void ShowBadPanel()
        {
            ui.Show(badPanel);
            AudioManager.Play(Sfx.GirlCry);
        }

        /// <summary>
        /// The victory: the Coder's power ball and the injured Overlord, the walk to her cell on the map,
        /// her cell, the passcode and the hug, then the victory screen.
        /// </summary>
        private void PlayVictory()
        {
            var current = session;
            if (story == null)
            {
                ShowVictory(current);
                return;
            }
            string passcode = current.Final.RevealPasscode();
            story.Play(StoryUI.VictoryBattle(passcode), "Follow the Map", () =>
                play.ShowVictoryMap(() =>
                    story.Play(StoryUI.VictoryRescue(passcode), "Continue", () => ShowVictory(current), passcode)));
        }

        public void ShowVictory(GameSession current)
        {
            passcodeText.text = current.Final.RevealPasscode();
            victoryStats.text = GameText.Name(current.Language) + "     |     Correct  " + current.CorrectAnswers +
                                "     |     Wrong  " + current.WrongAnswers +
                                "     |     Bugs in the cell  " + current.Cell.BugCount + " / " + current.Cell.MaxBugs;
            ui.Show(victoryPanel);
        }
    }
}
