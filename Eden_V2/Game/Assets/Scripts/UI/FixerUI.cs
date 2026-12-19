using System.Text;
using Eden.Client;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.Game
{
    /// <summary>
    /// The screen of the mode Code Fixer, made of uGUI objects that this class builds when the game starts: the program with its numbered lines, the four replacements of the
    /// line that was selected, the explanation after a repair, and the result of the run. It only shows what <see cref="FixerFlow"/> says. All text is formal English.
    /// </summary>
    public sealed class FixerUI : MonoBehaviour
    {
        /// <summary>The longest program of the content has 14 lines.</summary>
        public const int MaxLines = 14;

        private sealed class Row
        {
            public GameObject Object = null!;
            public Image Background = null!;
            public Button Button = null!;
            public Text Text = null!;
        }

        private static readonly Color PanelColor = new Color(0.07f, 0.09f, 0.16f, 0.96f);
        private static readonly Color Gold = new Color(0.96f, 0.78f, 0.26f);
        private static readonly Color Green = new Color(0.15f, 0.5f, 0.25f);
        private static readonly Color Red = new Color(0.6f, 0.2f, 0.2f);
        private static readonly Color Blue = new Color(0.17f, 0.22f, 0.38f);
        private static readonly Color RowIdle = new Color(0.04f, 0.06f, 0.11f, 1f);

        private FixerFlow _fixer = null!;
        private Font _font = null!;
        private Font _mono = null!;
        private GameObject _panel = null!, _done = null!, _codeBack = null!;
        private Text _header = null!, _stats = null!, _description = null!, _notice = null!, _explanation = null!, _footer = null!, _doneText = null!;
        private RectTransform _codeRect = null!;
        private readonly RectTransform[] _fixRects = new RectTransform[4];
        private readonly Row[] _rows = new Row[MaxLines];
        private readonly Button[] _fixes = new Button[4];
        private readonly Image[] _fixBackgrounds = new Image[4];
        private readonly Text[] _fixTexts = new Text[4];

        public static FixerUI Create(FixerFlow fixer)
        {
            var go = new GameObject("FixerUI");
            var ui = go.AddComponent<FixerUI>();
            ui._fixer = fixer;
            ui.Build();
            fixer.Changed += ui.Refresh;
            if (fixer.Flow.Online != null) fixer.Flow.Online.Changed += ui.Refresh;
            ui.Refresh();
            return ui;
        }

        private void Build()
        {
            _font = UiKit.BuiltinFont();
            _mono = UiKit.MonoFont(24);
            UiKit.EnsureEventSystem();
            var root = UiKit.MakeCanvas(transform, "Canvas", 20);

            // the program: 1840 x 1000, below the strip with the online status at the top right
            var panel = UiKit.Rect(root, "Fixer", new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0, -30), new Vector2(1840, 1000));
            UiKit.Fill(panel, PanelColor);
            _panel = panel.gameObject;
            _panel.SetActive(false);

            _header = UiKit.Label(panel, "Header", UiKit.FromTop(panel, "Header", 12, new Vector2(1760, 44)), _font, 32, TextAnchor.MiddleLeft, Gold);
            _stats = UiKit.Label(panel, "Stats", UiKit.FromTop(panel, "Stats", 58, new Vector2(1760, 36)), _font, 26, TextAnchor.MiddleLeft, new Color(0.85f, 0.93f, 1f));
            _description = UiKit.Label(panel, "Description", UiKit.FromTop(panel, "Description", 98, new Vector2(1760, 62)), _font, 26, TextAnchor.UpperLeft, Color.white);

            var codeBack = UiKit.FromTop(panel, "CodeBack", 164, new Vector2(1760, 8 + MaxLines * 34 + 8));
            UiKit.Fill(codeBack, new Color(0.02f, 0.03f, 0.06f, 1f));
            _codeBack = codeBack.gameObject;
            _codeRect = codeBack;
            for (var i = 0; i < MaxLines; i++)
            {
                var line = i + 1;
                var rect = UiKit.FromTop(codeBack, "Line" + line, 8 + i * 34, new Vector2(1744, 34));
                var row = new Row { Object = rect.gameObject, Background = UiKit.Fill(rect, RowIdle) };
                row.Button = rect.gameObject.AddComponent<Button>();
                row.Button.targetGraphic = row.Background;
                Plain(row.Button);
                row.Button.onClick.AddListener(() => { Release(); _fixer.SelectLine(line); });
                row.Text = UiKit.FillLabel(rect, "Text", _mono, 24, TextAnchor.MiddleLeft, new Color(0.7f, 1f, 0.8f), left: 14, wrap: false);
                _rows[i] = row;
            }

            _notice = UiKit.Label(panel, "Notice", UiKit.FromTop(panel, "Notice", 664, new Vector2(1760, 60)), _font, 28, TextAnchor.UpperLeft, Color.white);
            for (var i = 0; i < 4; i++)
            {
                var index = i;
                var rect = UiKit.FromTop(panel, "Fix" + i, 762 + i * 44, new Vector2(1760, 40));
                _fixRects[i] = rect;
                _fixBackgrounds[i] = UiKit.Fill(rect, Blue);
                _fixes[i] = rect.gameObject.AddComponent<Button>();
                _fixes[i].targetGraphic = _fixBackgrounds[i];
                Plain(_fixes[i]);
                _fixes[i].onClick.AddListener(() => { Release(); _fixer.ChooseFix(index); });
                _fixTexts[i] = UiKit.FillLabel(rect, "Text", _mono, 24, TextAnchor.MiddleLeft, Color.white, left: 18, wrap: false);
            }
            _explanation = UiKit.Label(panel, "Explanation", UiKit.FromTop(panel, "Explanation", 728, new Vector2(1760, 210)), _font, 28, TextAnchor.UpperLeft, Color.white);
            var footer = UiKit.Rect(panel, "Footer", new Vector2(0.5f, 0), new Vector2(0.5f, 0), new Vector2(0, 12), new Vector2(1760, 36));
            _footer = UiKit.Label(panel, "Footer", footer, _font, 26, TextAnchor.MiddleCenter, Gold);

            var done = UiKit.Rect(root, "Done", new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(1100, 640));
            UiKit.Fill(done, PanelColor);
            _done = done.gameObject;
            _done.SetActive(false);
            _doneText = UiKit.FillLabel(done, "Text", _font, 34, TextAnchor.MiddleCenter, Color.white);
            _doneText.rectTransform.offsetMin = new Vector2(40, 40);
            _doneText.rectTransform.offsetMax = new Vector2(-40, -40);
        }

        /// <summary>
        /// A button without Unity's own colour changes (the screen colours the rows itself) and without keyboard navigation (the keys of the mode are read by <see cref="FixerFlow"/>).
        /// The mouse over a button makes it a little lighter.
        /// </summary>
        private static void Plain(Button button)
        {
            button.navigation = new Navigation { mode = Navigation.Mode.None };
            var colors = button.colors;
            colors.normalColor = Color.white; colors.selectedColor = Color.white; colors.disabledColor = Color.white;
            colors.highlightedColor = new Color(1.35f, 1.35f, 1.35f); colors.pressedColor = new Color(0.8f, 0.8f, 0.8f);
            colors.fadeDuration = 0.05f;
            button.colors = colors;
        }

        /// <summary>A button that was clicked stays "selected" in Unity, and Space or Enter would press it again. The mode reads those keys itself, so nothing may stay selected.</summary>
        private static void Release() => UnityEngine.EventSystems.EventSystem.current?.SetSelectedGameObject(null);

        /// <summary>Redraws everything from the state of the mode.</summary>
        public void Refresh()
        {
            var session = _fixer.Session;
            var step = _fixer.Step;
            _panel.SetActive(step is FixerStep.Lines or FixerStep.Fixes or FixerStep.Feedback);
            _done.SetActive(step == FixerStep.Done);
            if (session == null) return;
            if (step == FixerStep.Done) DrawResult(); else if (_panel.activeSelf) DrawProgram();
        }

        private void DrawProgram()
        {
            var session = _fixer.Session!;
            var step = _fixer.Step;
            var program = session.Current;
            var snapshot = session.Snapshot;
            var choosing = step == FixerStep.Lines || step == FixerStep.Fixes;

            _header.text = $"Code Fixer  -  Program {session.ProgramNumber} of {session.Total}:  {program.File.Title}  ({program.File.Difficulty})";
            _stats.text = $"Mistakes {session.Mistakes} of {session.MistakesAllowed}      Programs completed {snapshot.FixerProgramsCompleted}      " +
                          $"Lines repaired {session.LinesRepaired} of {program.File.Errors.Count}      Score {snapshot.Score}      Streak {snapshot.Streak}      Coins {snapshot.Coins}";
            _description.text = program.File.Description;

            // the box fits the program, and what is below it moves up to meet it
            var codeHeight = 16 + program.File.Lines.Count * 34;
            _codeRect.sizeDelta = new Vector2(1760, codeHeight);
            var noticeTop = 164 + codeHeight + 12;
            _notice.rectTransform.anchoredPosition = new Vector2(0, -noticeTop);
            _explanation.rectTransform.anchoredPosition = new Vector2(0, -(noticeTop + 64));
            for (var i = 0; i < 4; i++) _fixRects[i].anchoredPosition = new Vector2(0, -(noticeTop + 64 + i * 44));

            for (var i = 0; i < MaxLines; i++)
            {
                var row = _rows[i];
                var line = i + 1;
                row.Object.SetActive(i < program.File.Lines.Count);
                if (i >= program.File.Lines.Count) continue;
                row.Text.text = $"{line,2}   {session.DisplayLine(line)}";
                var selected = session.SelectedLine == line;
                row.Background.color = session.IsRepaired(line) ? Green
                    : session.WasSoundTried(line) ? Red
                    : selected ? new Color(0.45f, 0.36f, 0.1f)
                    : choosing && _fixer.CursorLine == line && step == FixerStep.Lines ? Blue
                    : RowIdle;
                row.Text.color = session.IsRepaired(line) ? Color.white : new Color(0.7f, 1f, 0.8f);
                row.Button.interactable = choosing && session.CanSelect(line);
            }

            var last = _fixer.LastFeedback;
            _notice.text = _fixer.Notice;
            _notice.color = _fixer.Tone == NoticeTone.Bad ? new Color(1f, 0.55f, 0.5f) : _fixer.Tone == NoticeTone.Good ? new Color(0.6f, 1f, 0.7f) : Color.white;

            var fixing = step == FixerStep.Fixes && session.SelectedLine > 0;
            _explanation.gameObject.SetActive(step == FixerStep.Feedback);
            for (var i = 0; i < 4; i++) _fixes[i].gameObject.SetActive(false);
            if (fixing)
            {
                var error = program.ErrorAt(session.SelectedLine)!;
                for (var i = 0; i < 4 && i < error.FixChoices.Count; i++)
                {
                    var wrong = session.WasWrongFix(session.SelectedLine, i);
                    _fixes[i].gameObject.SetActive(true);
                    _fixes[i].interactable = !wrong;
                    _fixBackgrounds[i].color = wrong ? Red : Blue;
                    _fixTexts[i].text = $"{i + 1}.  {error.FixChoices[i]}";
                }
            }
            if (step == FixerStep.Feedback)
            {
                var sb = new StringBuilder();
                if (last != null && !string.IsNullOrEmpty(last.Explanation)) sb.Append(last.Explanation);
                if (session.Complete) sb.Append(sb.Length > 0 ? "\n\n" : "").Append(session.Mistakes >= session.MistakesAllowed ? "The run is over." : "All ten programs are complete.");
                _explanation.text = sb.ToString();
            }

            _footer.text = step switch
            {
                FixerStep.Lines => "Select a line: click it, or use the Up and Down keys and Enter.   A line without an error costs one mistake.   Esc leaves Code Fixer.",
                FixerStep.Fixes => "Choose a replacement: click it, or press 1, 2, 3 or 4.   Esc returns to the lines.",
                _ => session.Complete ? "Press Space to see the result." : session.ProgramRepaired ? "Press Space for the next program." : "Press Space to continue.",
            };
        }

        private void DrawResult()
        {
            var session = _fixer.Session!;
            var s = session.Snapshot;
            var sb = new StringBuilder();
            sb.AppendLine(_fixer.LeftEarly ? "You left Code Fixer." : s.WrongAnswers >= session.MistakesAllowed ? "The third mistake ended this run." : "All ten programs are complete.").AppendLine();
            sb.AppendLine($"Programs completed: {s.FixerProgramsCompleted} of {session.Total}");
            sb.AppendLine($"Mistakes: {s.WrongAnswers} of {session.MistakesAllowed}");
            sb.AppendLine($"Longest streak: {s.LongestStreak}").AppendLine();
            if (_fixer.ServerResult != null)
            {
                var r = _fixer.ServerResult;
                sb.AppendLine(r.Verified ? "The server has checked the result." : ErrorMessages.ForRejection(r.RejectReason));
                if (r.Verified)
                {
                    sb.AppendLine($"Score {r.Score}     XP {r.XpEarned}     Coins {r.CoinsEarned}");
                    if (r.BoardPosition != null) sb.AppendLine($"Place on the Code Fixer board: {r.BoardPosition}");
                }
            }
            else if (_fixer.ServerTried) sb.AppendLine($"Score {s.Score}\nThe server cannot be reached. The result is saved and will be sent later.");
            else sb.AppendLine($"Score {s.Score}\nSending the result to the server...");
            if (_fixer.LeftEarly) sb.AppendLine("The result so far was kept. Only a finished run enters the board.");
            sb.AppendLine().Append("Press R to play again.   Press Esc to return to the village.");
            _doneText.text = sb.ToString();
        }
    }
}
