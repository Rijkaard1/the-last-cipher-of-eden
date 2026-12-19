using System;
using System.Linq;
using Eden.Client;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace Eden.Game
{
    /// <summary>
    /// The screen of the slice, made of uGUI objects that this class builds when the game starts (no prefab to keep in step): the head-up display, the prompt at a gate, the
    /// question, the feedback and the result of the stage. It only shows what <see cref="GameFlow"/> says. All text is formal English.
    /// </summary>
    public sealed class GameUI : MonoBehaviour
    {
        private GameFlow _flow = null!;
        private Font _font = null!;
        private Font _mono = null!;
        private Text _hud = null!, _online = null!, _prompt = null!;
        private GameObject _promptBack = null!, _hudBack = null!;
        private GameObject _quiz = null!, _stage = null!;
        private Text _quizHeader = null!, _question = null!, _code = null!, _feedback = null!, _stageText = null!, _footer = null!;
        private Image _timerBar = null!;
        private readonly Button[] _answers = new Button[4];
        private readonly Text[] _answerText = new Text[4];

        public static GameUI Create(GameFlow flow)
        {
            var go = new GameObject("GameUI");
            var ui = go.AddComponent<GameUI>();
            ui._flow = flow;
            ui.Build();
            flow.Changed += ui.Refresh;
            if (flow.Online != null) flow.Online.Changed += ui.Refresh;
            ui.Refresh();
            return ui;
        }

        private static readonly Color Dark = new Color(0.07f, 0.09f, 0.16f, 0.94f);
        private static readonly Color Gold = new Color(0.96f, 0.78f, 0.26f);

        private void Build()
        {
            _font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            _mono = Font.CreateDynamicFontFromOSFont(new[] { "Consolas", "Courier New" }, 26);
            if (FindFirstObjectByType<EventSystem>() == null)
            {
                var events = new GameObject("EventSystem");
                events.AddComponent<EventSystem>();
                events.AddComponent<InputSystemUIInputModule>();
            }
            var canvasGo = new GameObject("Canvas");
            canvasGo.transform.SetParent(transform, false);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            var scaler = canvasGo.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);
            scaler.matchWidthOrHeight = 0.5f;
            canvasGo.AddComponent<GraphicRaycaster>();
            var root = canvasGo.transform;

            // a dark strip behind the text at the top, so that it can be read over the sky
            var hudBack = Rect(root, "HudBack", new Vector2(0, 1), new Vector2(0, 1), new Vector2(16, -14), new Vector2(790, 124));
            hudBack.gameObject.AddComponent<Image>().color = new Color(0.03f, 0.05f, 0.1f, 0.72f);
            _hudBack = hudBack.gameObject;
            _hud = Label(hudBack, "Hud", new Vector2(0, 0), new Vector2(1, 1), Vector2.zero, Vector2.zero, 34, TextAnchor.MiddleLeft, Color.white);
            _hud.rectTransform.offsetMin = new Vector2(16, 0);
            var onlineBack = Rect(root, "OnlineBack", new Vector2(1, 1), new Vector2(1, 1), new Vector2(-16, -14), new Vector2(960, 54));
            onlineBack.gameObject.AddComponent<Image>().color = new Color(0.03f, 0.05f, 0.1f, 0.72f);
            _online = Label(onlineBack, "Online", new Vector2(0, 0), new Vector2(1, 1), Vector2.zero, Vector2.zero, 26, TextAnchor.MiddleRight, new Color(0.85f, 0.93f, 1f));
            _online.rectTransform.offsetMax = new Vector2(-16, 0);
            var promptBack = Rect(root, "PromptBack", new Vector2(0.5f, 0), new Vector2(0.5f, 0), new Vector2(0, 120), new Vector2(900, 110));
            promptBack.gameObject.AddComponent<Image>().color = new Color(0.03f, 0.05f, 0.1f, 0.72f);
            _prompt = Label(promptBack, "Prompt", new Vector2(0, 0), new Vector2(1, 1), Vector2.zero, Vector2.zero, 40, TextAnchor.MiddleCenter, Gold);
            _promptBack = promptBack.gameObject;

            _quiz = Panel(root, "Quiz", new Vector2(1180, 900));
            ((RectTransform)_quiz.transform).anchoredPosition = new Vector2(0, -60);   // below the strip at the top
            _quizHeader = Label(_quiz.transform, "Header", new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -18), new Vector2(1100, 50), 30, TextAnchor.MiddleLeft, Gold);
            var timerBack = Rect(_quiz.transform, "TimerBack", new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -76), new Vector2(1100, 14));
            timerBack.gameObject.AddComponent<Image>().color = new Color(1, 1, 1, 0.15f);
            _timerBar = Rect(timerBack, "Timer", new Vector2(0, 0), new Vector2(1, 1), Vector2.zero, Vector2.zero).gameObject.AddComponent<Image>();
            _timerBar.color = Gold;
            _question = Label(_quiz.transform, "Question", new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -104), new Vector2(1100, 90), 36, TextAnchor.UpperLeft, Color.white);
            var codeBack = Rect(_quiz.transform, "CodeBack", new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -200), new Vector2(1100, 170));
            codeBack.gameObject.AddComponent<Image>().color = new Color(0.02f, 0.03f, 0.06f, 1f);
            _code = Label(codeBack, "Code", new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(1060, 150), 30, TextAnchor.MiddleLeft, new Color(0.7f, 1f, 0.8f));
            _code.font = _mono;
            for (var i = 0; i < 4; i++)
            {
                var index = i;
                var button = Rect(_quiz.transform, "Answer" + i, new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -388 - i * 74), new Vector2(1100, 64));
                var image = button.gameObject.AddComponent<Image>();
                image.color = new Color(0.17f, 0.22f, 0.38f, 1f);
                _answers[i] = button.gameObject.AddComponent<Button>();
                _answers[i].targetGraphic = image;
                _answers[i].onClick.AddListener(() => _flow.Choose(index));
                _answerText[i] = Label(button, "Text", new Vector2(0, 0), new Vector2(1, 1), Vector2.zero, Vector2.zero, 32, TextAnchor.MiddleLeft, Color.white);
                _answerText[i].rectTransform.offsetMin = new Vector2(22, 0);
            }
            _feedback = Label(_quiz.transform, "Feedback", new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -700), new Vector2(1100, 130), 30, TextAnchor.UpperLeft, Color.white);
            _footer = Label(_quiz.transform, "Footer", new Vector2(0.5f, 0), new Vector2(0.5f, 0), new Vector2(0, 16), new Vector2(1100, 44), 28, TextAnchor.MiddleCenter, Gold);

            _stage = Panel(root, "Stage", new Vector2(1000, 560));
            _stageText = Label(_stage.transform, "Text", new Vector2(0, 0), new Vector2(1, 1), Vector2.zero, Vector2.zero, 36, TextAnchor.MiddleCenter, Color.white);
            _stageText.rectTransform.offsetMin = new Vector2(40, 40);
            _stageText.rectTransform.offsetMax = new Vector2(-40, -40);
        }

        private RectTransform Rect(Transform parent, string name, Vector2 anchorMin, Vector2 anchorMax, Vector2 position, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rect = (RectTransform)go.transform;
            rect.anchorMin = anchorMin; rect.anchorMax = anchorMax;
            rect.pivot = new Vector2(anchorMin.x == anchorMax.x ? anchorMin.x : 0.5f, anchorMin.y == anchorMax.y ? anchorMin.y : 0.5f);
            rect.anchoredPosition = position; rect.sizeDelta = size;
            return rect;
        }

        private Text Label(Transform parent, string name, Vector2 anchorMin, Vector2 anchorMax, Vector2 position, Vector2 size, int fontSize, TextAnchor align, Color color)
        {
            var text = Rect(parent, name, anchorMin, anchorMax, position, size).gameObject.AddComponent<Text>();
            text.font = _font; text.fontSize = fontSize; text.alignment = align; text.color = color; text.horizontalOverflow = HorizontalWrapMode.Wrap; text.verticalOverflow = VerticalWrapMode.Overflow;
            text.raycastTarget = false;
            return text;
        }

        private GameObject Panel(Transform parent, string name, Vector2 size)
        {
            var rect = Rect(parent, name, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, size);
            rect.gameObject.AddComponent<Image>().color = Dark;
            rect.gameObject.SetActive(false);
            return rect.gameObject;
        }

        private void Update()
        {
            if (_flow == null || _flow.State != FlowState.Asking || _flow.Session == null) return;
            var fraction = Mathf.Clamp01(_flow.SecondsLeft / (_flow.Session.TimeLimitMs / 1000f));
            _timerBar.rectTransform.anchorMax = new Vector2(fraction, 1);
            _timerBar.color = fraction > 0.25f ? Gold : new Color(0.95f, 0.35f, 0.3f);
        }

        /// <summary>Redraws everything from the state of the game.</summary>
        public void Refresh()
        {
            var session = _flow.Session;
            if (session == null) return;
            var snapshot = session.Snapshot;
            _hud.text = $"Chapter {session.Region.Id}  -  Gate {Math.Min(session.GateOfCurrent + 1, StageSession.Gates)} of {StageSession.Gates}\n" +
                        $"Bugs {snapshot.Bugs} of 5      Score {snapshot.Score}      Streak {snapshot.Streak}";
            _online.text = _flow.Online?.StatusText ?? "";
            _prompt.text = _flow.OpenableGate() != null ? "Press E to open the gate" : _flow.State == FlowState.Exploring && session.AtGateBoundary && !session.Complete ? "Walk to the gate." : "";
            // the mode Code Fixer is opened from the village with the key C
            if (_flow.State == FlowState.Exploring) _prompt.text += (_prompt.text.Length > 0 ? "\n" : "") + "<size=28><color=#ffffff>Press C to play Code Fixer.</color></size>";
            _promptBack.SetActive(_prompt.text.Length > 0);
            _hudBack.SetActive(_flow.State != FlowState.Fixer);   // Code Fixer has its own header

            _quiz.SetActive(_flow.State == FlowState.Asking || _flow.State == FlowState.Feedback);
            _stage.SetActive(_flow.State == FlowState.StageDone);
            if (_quiz.activeSelf) DrawQuestion();
            if (_stage.activeSelf) DrawStage();
        }

        private void DrawQuestion()
        {
            var session = _flow.Session!;
            var asking = _flow.State == FlowState.Asking;
            // in the feedback the question that was answered is still on the screen (the session has moved on, so it is read from the last answer)
            var entry = asking ? session.Current : session.Answered > 0 ? session.Last : session.Current;
            if (entry == null) return;
            var number = asking ? session.NumberInGate : ((session.Answered - 1) % StageSession.QuestionsPerGate) + 1;
            var gate = asking ? session.GateOfCurrent : (session.Answered - 1) / StageSession.QuestionsPerGate;
            _quizHeader.text = $"Gate {gate + 1}  -  Question {number} of {StageSession.QuestionsPerGate}";
            _question.text = entry.File.Text;
            _code.text = entry.File.Code;
            _code.transform.parent.gameObject.SetActive(!string.IsNullOrEmpty(entry.File.Code));
            for (var i = 0; i < 4; i++)
            {
                _answers[i].gameObject.SetActive(entry.File.Choices != null && i < entry.File.Choices.Count);
                if (entry.File.Choices != null && i < entry.File.Choices.Count) _answerText[i].text = $"{i + 1}.  {entry.File.Choices[i]}";
                _answers[i].interactable = asking;
                _answers[i].targetGraphic.color = new Color(0.17f, 0.22f, 0.38f, 1f);
            }
            if (asking) { _feedback.text = ""; _footer.text = "Choose an answer: click it, or press 1, 2, 3 or 4."; return; }

            var fb = _flow.LastFeedback!;
            var chosen = session.LastChoice;
            if (chosen >= 0 && chosen < 4) _answers[chosen].targetGraphic.color = fb.Correct ? new Color(0.15f, 0.5f, 0.25f) : new Color(0.6f, 0.2f, 0.2f);
            _answers[Mathf.Clamp(fb.RightIndex, 0, 3)].targetGraphic.color = new Color(0.15f, 0.5f, 0.25f);
            _feedback.text = (fb.TimedOut ? "The time has run out. " : fb.Correct ? $"Correct. You earned {fb.PointsGained} points.  " : "That is not correct. A Bug has entered the cage.  ") +
                             $"The right answer is {fb.RightIndex + 1}.\n{fb.Explanation}";
            _footer.text = session.Complete ? "Press Space to finish the stage." : session.AtGateBoundary ? "Press Space. The gate will open." : "Press Space for the next question.";
        }

        private void DrawStage()
        {
            var s = _flow.Session!.Snapshot;
            var sb = new System.Text.StringBuilder();
            sb.AppendLine(s.Result == "lost" ? "The cage is full. The stage is lost." : "Stage complete.").AppendLine();
            sb.AppendLine($"Correct answers: {s.CorrectAnswers} of {_flow.Session.Answered}");
            sb.AppendLine($"Bugs left in the cage: {s.Bugs}");
            sb.AppendLine($"Longest streak: {s.LongestStreak}").AppendLine();
            if (_flow.ServerResult != null)
            {
                var r = _flow.ServerResult;
                sb.AppendLine(r.Verified ? "The server has checked the result." : ErrorMessages.ForRejection(r.RejectReason));
                if (r.Verified) sb.AppendLine($"Score {r.Score}     XP {r.XpEarned}     Coins {r.CoinsEarned}");
            }
            else if (_flow.ServerTried) sb.AppendLine($"Score {s.Score}\nThe server cannot be reached. The result is saved and will be sent later.");
            else sb.AppendLine($"Score {s.Score}\nSending the result to the server...");
            sb.AppendLine().Append("Press R to play the stage again.");
            _stageText.text = sb.ToString();
        }
    }
}
