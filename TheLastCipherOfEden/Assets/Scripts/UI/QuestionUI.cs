using Eden.Core;
using Eden.Game;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// The play screens: the warning card before each question, the question itself
    /// (timer, bug counter, answers, hint, result), the map after a level and the game-over screen.
    /// The fields are filled in by the menu command  Eden > Build Main Scene.
    /// </summary>
    public class QuestionUI : MonoBehaviour
    {
        public static readonly Color Green = new Color32(0x2F, 0x8F, 0x5B, 0xFF);
        public static readonly Color Red = new Color32(0xD1, 0x49, 0x5B, 0xFF);
        public static readonly Color EmptyDot = new Color32(0x2A, 0x2F, 0x4A, 0xFF);
        /// <summary>A place in the cell with no Bug yet: a faint "ghost" Byte Spider.</summary>
        public static readonly Color EmptySpider = new Color(1f, 1f, 1f, 0.22f);

        public UIManager ui;

        [Header("Warning card")]
        public GameObject warningPanel;
        public Text warningProgress;
        public Text warningType;
        public Text warningDetails;
        public Button readyButton;

        [Header("Question: top bar")]
        public GameObject questionPanel;
        public Text progressText;
        public Text timerText;
        public RectTransform timerFill;
        public Image timerFillImage;
        public Image[] bugDots;
        [Tooltip("True when the bug counter shows small Byte Spiders instead of dots (set by Eden > Build Main Scene).")]
        public bool spiderIcons;
        public Text streakText;

        [Header("Question: content")]
        public Text questionText;
        public GameObject codeBox;
        public Text codeText;
        public Button[] answerButtons;
        public Text[] answerLabels;
        public Button hintButton;
        public Text hintText;

        [Header("Question: result")]
        public GameObject resultGroup;
        public Text resultTitle;
        public Text resultBody;
        public Button continueButton;

        [Header("Map after a level")]
        public GameObject mapPanel;
        public Text mapTitle;
        public Text mapBody;
        public Text mapStats;
        public Image[] mapNodes;      // Beginner, Amateur, Professional, Legend, Boss Bug
        public Text[] mapLabels;
        [Tooltip("The Treasure Map picture and its four versions: after Beginner, Amateur, Professional, Legend.")]
        public Image mapPicture;
        public Sprite[] mapSprites;
        [Tooltip("The Coder who walks on the map to the next stop (null in an older scene).")]
        public MapWalker mapWalker;
        [Tooltip("Plays the defeat scene before the game over screen (null in an older scene).")]
        public StoryUI story;

        [Header("Her cell (warning card); cellSprites are cell_0 to cell_5, one per number of Bugs")]
        public Image warningCell;
        public Sprite[] cellSprites;
        public Button mapContinueButton;

        [Header("Game over")]
        public GameObject gameOverPanel;
        public Button retryButton;
        public Button gameOverMenuButton;

        [Tooltip("The A. B. C. D. column of the answer buttons (filled by Eden > Build Main Scene).")]
        public Text[] answerLetters;

        private int chosen = -1;

        private void Awake()
        {
            readyButton.onClick.AddListener(StartQuestion);
            for (int i = 0; i < answerButtons.Length; i++)
            {
                int index = i;
                answerButtons[i].onClick.AddListener(() => Answer(index));
            }
            hintButton.onClick.AddListener(OpenHint);
            continueButton.onClick.AddListener(() => GameManager.Instance.Continue());
            mapContinueButton.onClick.AddListener(MapContinue);
            retryButton.onClick.AddListener(() => GameManager.Instance.RestartGame());
            gameOverMenuButton.onClick.AddListener(ui.LeaveAdventure);
        }

        private void Start()
        {
            var game = GameManager.Instance;
            game.QuestionReady += question => ShowWarning(game.Session);
            game.TimerChanged += left => ShowTimer(left, game.Session.TimeLimit);
            game.AnswerResolved += result => ShowResult(result, chosen, game.Session.Cell);
            game.LevelCompleted += level => ShowMap(game.Session);
            game.GameEnded += state => ShowGameOver();
            game.TestShowQuestion += StartQuestion;   // TEST ONLY (F7), remove with the test keys
        }

        // ------------------------------------------------------------ button actions

        private void StartQuestion()
        {
            ShowQuestion(GameManager.Instance.Session);
            GameManager.Instance.BeginQuestion();
        }

        private void Answer(int index)
        {
            chosen = index;
            GameManager.Instance.SubmitAnswer(index);
        }

        private void OpenHint()
        {
            string hint = GameManager.Instance.UseHint();
            if (hint == null) return;
            hintText.text = "Hint: " + hint;
            hintButton.interactable = false;
        }

        // ------------------------------------------------------------ warning card

        public void ShowWarning(GameSession session)
        {
            var q = session.CurrentQuestion;
            warningProgress.text = session.Level + " Level   |   Question " + session.QuestionNumber +
                                   " of " + session.QuestionsInLevel;
            warningType.text = GameText.Name(q.Type);
            warningDetails.text =
                "You have " + (int)session.TimeLimit + " seconds.\n" +
                "A wrong answer, or running out of time, adds a Bug to her cell.\n" +
                (session.HintAvailable ? "One hint is available for this question.\n" : "") +
                "Bugs in the cell:  " + session.Cell.BugCount + " / " + session.Cell.MaxBugs;
            ShowCell(warningCell, cellSprites, session.Cell.BugCount);
            ui.Show(warningPanel);
        }

        // ------------------------------------------------------------ question

        public void ShowQuestion(GameSession session)
        {
            var q = session.CurrentQuestion;
            chosen = -1;

            progressText.text = session.Level + "   |   Question " + session.QuestionNumber + " / " + session.QuestionsInLevel;
            questionText.text = q.text;
            questionText.fontSize = q.HasCode ? 32 : 42;
            codeBox.SetActive(q.HasCode);
            codeText.text = q.HasCode ? q.code : "";

            for (int i = 0; i < answerButtons.Length; i++)
            {
                bool used = i < q.choices.Length;
                answerButtons[i].gameObject.SetActive(used);
                if (!used) continue;
                answerButtons[i].interactable = true;
                answerButtons[i].image.color = UIManager.ButtonColor;
                if (HasLetterColumn)
                {
                    answerLetters[i].text = (char)('A' + i) + ".";
                    answerLabels[i].text = q.choices[i];
                }
                else   // a scene built before the letter column existed
                {
                    answerLabels[i].text = (char)('A' + i) + ".   " + q.choices[i];
                }
            }

            hintButton.gameObject.SetActive(session.HintAvailable);
            hintButton.interactable = true;
            hintText.gameObject.SetActive(true);
            hintText.text = "";
            resultGroup.SetActive(false);

            ShowTimer(session.TimeLimit, session.TimeLimit);
            ShowBugs(session.Cell);
            ui.Show(questionPanel);
            // after Show: text is measured on a visible panel
            if (q.HasCode) PlaceCodeBoxUnderQuestion();
            if (HasLetterColumn) AlignAnswerLetters();
        }

        private bool HasLetterColumn
        {
            get { return answerLetters != null && answerLetters.Length == answerLabels.Length; }
        }

        /// <summary>
        /// Each letter (A. B. C. D.) gets the same font size as its answer, which best fit may have
        /// made smaller, and sits level with the first line of the answer when the answer wraps.
        /// The letter and the answer are children of the same button.
        /// </summary>
        private void AlignAnswerLetters()
        {
            Canvas.ForceUpdateCanvases();   // so the answers are laid out with their best-fit size
            for (int i = 0; i < answerLabels.Length; i++)
            {
                var label = answerLabels[i];
                var letter = answerLetters[i];
                if (!label.gameObject.activeInHierarchy) continue;

                var generator = label.cachedTextGenerator;
                int size = generator.fontSizeUsedForBestFit;
                letter.fontSize = size > 0 ? size : label.fontSize;

                var position = letter.rectTransform.localPosition;
                position.y = label.rectTransform.localPosition.y;
                if (generator.lineCount > 1)
                {
                    // line positions are in pixels from the label's pivot; pixelsPerUnit turns them into units
                    var first = generator.lines[0];
                    float scale = label.pixelsPerUnit > 0f ? label.pixelsPerUnit : 1f;
                    position.y += (first.topY - first.height / 2f) / scale;
                }
                letter.rectTransform.localPosition = position;
            }
        }

        /// <summary>Gap between the last line of the question and the top of the code box.</summary>
        private const float CodeBoxGap = 28f;

        /// <summary>
        /// The question text has room for several lines, but most questions use only one.
        /// Moves the code box up so it starts just under the last line of the question.
        /// Both are children of the question panel, so their local positions can be compared.
        /// </summary>
        private void PlaceCodeBoxUnderQuestion()
        {
            var textRect = questionText.rectTransform;
            var boxRect = (RectTransform)codeBox.transform;

            Canvas.ForceUpdateCanvases();   // so preferredHeight uses the new text and font size
            float textHeight = Mathf.Min(questionText.preferredHeight, textRect.rect.height);
            float textTop = textRect.localPosition.y + textRect.rect.height * (1f - textRect.pivot.y);
            float boxTop = textTop - textHeight - CodeBoxGap;

            var position = boxRect.localPosition;
            position.y = boxTop - boxRect.rect.height * (1f - boxRect.pivot.y);
            boxRect.localPosition = position;
        }

        private const int UrgentSeconds = 5;   // the same last seconds in which AudioManager plays the louder tick

        private void Update()
        {
            PulseTimer();
        }

        /// <summary>
        /// In the last 5 seconds the timer number swells at the start of each second, in time with the louder
        /// tick, and settles back before the next one. It stays still while paused and once the time is stopped.
        /// </summary>
        private void PulseTimer()
        {
            if (timerText == null) return;
            float scale = 1f;
            var game = GameManager.Instance;
            if (game != null && game.Session != null && !game.IsPaused && game.Session.State == GameState.Playing
                && game.Session.Timer.IsRunning)
            {
                float left = game.Session.Timer.TimeLeft;
                if (left > 0f && left <= UrgentSeconds)
                {
                    float inSecond = left - Mathf.Floor(left);   // 1 when a new second has just begun, then down to 0
                    scale = 1f + 0.3f * inSecond * inSecond * inSecond;
                }
            }
            timerText.rectTransform.localScale = new Vector3(scale, scale, 1f);
        }

        public void ShowTimer(float secondsLeft, float limit)
        {
            float part = limit > 0f ? Mathf.Clamp01(secondsLeft / limit) : 0f;
            timerText.text = Mathf.CeilToInt(secondsLeft).ToString();
            timerFill.anchorMax = new Vector2(part, 1f);
            Color color = part > 0.25f ? UIManager.Gold : Red;
            timerFillImage.color = color;
            timerText.color = color;
        }

        public void ShowBugs(BugCell cell)
        {
            PaintBugs(bugDots, cell.BugCount, spiderIcons);
            streakText.text = cell.BugCount > 0
                ? "Streak  " + cell.CorrectStreak + " / " + GameRules.StreakToRemoveBug
                : "";
        }

        /// <summary>
        /// The bug counter. With Byte Spider icons: a Bug in the cell is a full-colour spider, an empty place a
        /// faint ghost spider. With the old dots (a scene built before the icons): red and dark dots.
        /// Used by the question screen and the final challenge.
        /// </summary>
        public static void PaintBugs(Image[] places, int bugs, bool spiders)
        {
            for (int i = 0; i < places.Length; i++)
            {
                bool full = i < bugs;
                places[i].color = spiders ? (full ? Color.white : EmptySpider) : (full ? Red : EmptyDot);
            }
        }

        // ------------------------------------------------------------ result

        /// <summary>chosenIndex is -1 when the time ran out.</summary>
        public void ShowResult(AnswerResult result, int chosenIndex, BugCell cell)
        {
            for (int i = 0; i < answerButtons.Length; i++)
            {
                answerButtons[i].interactable = false;
                if (i == result.CorrectIndex) answerButtons[i].image.color = Green;
                else if (i == chosenIndex) answerButtons[i].image.color = Red;
            }

            hintButton.gameObject.SetActive(false);
            hintText.gameObject.SetActive(false);
            resultGroup.SetActive(true);

            resultTitle.text = result.IsCorrect ? "Correct!" : (result.TimedOut ? "Time Is Up!" : "Wrong!");
            resultTitle.color = result.IsCorrect ? Green : Red;

            string note = "";
            if (result.BugRemoved) note = "\nThree correct answers in a row: one Bug is driven out of the cell.";
            else if (result.GameOver) note = "\nThe fifth Bug crawls into the cell.";
            else if (result.BugAdded) note = "\nA Bug crawls into the cell.";
            resultBody.text = result.Explanation + note;

            ShowBugs(cell);
            ui.Show(questionPanel);
        }

        /// <summary>
        /// Her cell with the right number of Byte Spiders on it (cell_0 to cell_5).
        /// Used by the warning card and the level introduction.
        /// </summary>
        public static void ShowCell(Image picture, Sprite[] cells, int bugs)
        {
            if (picture == null || cells == null || cells.Length == 0) return;
            picture.sprite = cells[Mathf.Clamp(bugs, 0, cells.Length - 1)];
        }

        // ------------------------------------------------------------ map and endings

        public void ShowMap(GameSession session)
        {
            int done = (int)session.Level;
            mapTitle.text = session.Level + " Level Complete";
            mapBody.text = GameText.MapMessage(session.Level);
            mapStats.text = "Correct  " + session.CorrectAnswers + "     |     Wrong  " + session.WrongAnswers +
                            "     |     Bugs in the cell  " + session.Cell.BugCount + " / " + session.Cell.MaxBugs;

            // the Treasure Map for this point of the adventure (after Beginner, Amateur, Professional or Legend)
            if (mapPicture != null && mapSprites != null && done < mapSprites.Length)
                mapPicture.sprite = mapSprites[done];

            // the old line of points (only in a scene built before the Treasure Map)
            for (int i = 0; i < mapNodes.Length; i++)
            {
                mapNodes[i].color = i <= done ? UIManager.Gold : (i == done + 1 ? Color.white : EmptyDot);
                mapLabels[i].color = i <= done + 1 ? Color.white : UIManager.Muted;
            }
            mapOverride = null;
            var continueLabel = mapContinueButton.GetComponentInChildren<Text>();
            if (continueLabel != null) continueLabel.text = "Follow the Map";
            ui.Show(mapPanel);

            // the Coder says "You have done it!" and walks to the next stop
            if (mapWalker != null)
            {
                mapBody.text = "";   // he says it himself now
                mapWalker.Play(done, GameText.MapCoderLine(session.Level));
            }
        }

        /// <summary>Five Bugs: the Coder panics and cries, the Overlord speaks, then the game over screen.</summary>
        public void ShowGameOver()
        {
            if (story != null) story.Play(StoryUI.DefeatScene(false), "Continue", ShowGameOverPanel);
            else ShowGameOverPanel();
        }

        /// <summary>The game over screen; the girl cries in her cell.</summary>
        private void ShowGameOverPanel()
        {
            ui.Show(gameOverPanel);
            AudioManager.Play(Sfx.GirlCry);
        }

        // ------------------------------------------------------------ the map after the victory

        private System.Action mapOverride;

        private void MapContinue()
        {
            if (mapOverride == null)
            {
                GameManager.Instance.NextLevel();
                return;
            }
            var next = mapOverride;
            mapOverride = null;
            next();
        }

        /// <summary>
        /// After the Overlord is defeated: the map once more, and the Coder walks to her cell.
        /// Its button ("Enter Her Cell") runs onContinue instead of starting a level.
        /// </summary>
        public void ShowVictoryMap(System.Action onContinue)
        {
            mapOverride = onContinue;
            mapTitle.text = GameText.VictoryMapTitle;
            mapBody.text = "";
            mapStats.text = "";
            var label = mapContinueButton.GetComponentInChildren<Text>();
            if (label != null) label.text = "Enter Her Cell";
            if (mapPicture != null && mapSprites != null && mapSprites.Length > 0)
                mapPicture.sprite = mapSprites[mapSprites.Length - 1];   // after Legend: her cell is next
            ui.Show(mapPanel);
            if (mapWalker != null) mapWalker.Play(mapSprites != null ? mapSprites.Length - 1 : 3, GameText.VictoryMapLine);
        }
    }
}
