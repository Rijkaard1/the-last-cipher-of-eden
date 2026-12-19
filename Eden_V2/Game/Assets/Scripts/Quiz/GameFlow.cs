using System;
using System.IO;
using System.Threading.Tasks;
using Eden.Client;
using Eden.Core;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Eden.Game
{
    /// <summary>Fixer: the mode Code Fixer has the screen and the keys (see <see cref="FixerFlow"/>).</summary>
    public enum FlowState { Exploring, Asking, Feedback, StageDone, Fixer }

    /// <summary>
    /// The game of the slice: walk, open a gate, answer its three questions, open the next gate, finish the stage. The rules are in <see cref="StageSession"/> (and so in Eden.Core);
    /// this class joins them to the scene, the screen and the online service. The public methods are what the keys and buttons call, and what the tests call.
    /// </summary>
    public sealed class GameFlow : MonoBehaviour
    {
        public PlayerController? Player;
        public QuestionGate[] Gates = Array.Empty<QuestionGate>();
        public string Language = "python";
        public int RegionId = 1;
        /// <summary>How near the player must be to a gate to open it.</summary>
        public float OpenDistance = 3.6f;
        /// <summary>The clock for the timer of a question (seconds). The tests replace it.</summary>
        public Func<float> Clock = () => Time.unscaledTime;
        /// <summary>False in the tests: they use a service of their own.</summary>
        public bool ConnectAtStart = true;

        public QuestionBank? Bank { get; private set; }
        public StageSession? Session { get; private set; }
        public OnlineService? Online { get; set; }
        public FlowState State { get; private set; } = FlowState.Exploring;
        public AnswerFeedback? LastFeedback { get; private set; }
        public RunSubmission? Submission { get; private set; }
        /// <summary>What the server decided about the stage (the real score), or null while it has not answered or cannot be reached.</summary>
        public RunResult? ServerResult { get; private set; }
        public bool ServerTried { get; private set; }
        public float QuestionShownAt { get; private set; }
        public QuestionGate? OpenGate { get; private set; }
        /// <summary>The mode Code Fixer (the key C in the village).</summary>
        public FixerFlow? Fixer { get; private set; }

        public event Action? Changed;

        private DateTimeOffset _startedAt;

        private void Start()
        {
            Bank = QuestionBank.Load(Path.Combine(Application.streamingAssetsPath, "questions", Language + ".json"));
            NewStage();
            if (Online == null) Online = new OnlineService(Environment.GetEnvironmentVariable("EDEN_DB") is { Length: > 0 } db ? db : Path.Combine(Application.persistentDataPath, "eden.db"), ServerAddress());
            GameUI.Create(this);
            Fixer = FixerFlow.Create(this);
            if (ConnectAtStart) _ = ConnectAsync();
        }

        /// <summary>The address of the server: the variable EDEN_SERVER, or the setting of the player, or the server on this computer.</summary>
        public static string ServerAddress() =>
            Environment.GetEnvironmentVariable("EDEN_SERVER") is { Length: > 0 } fromEnvironment ? fromEnvironment : PlayerPrefs.GetString("eden_server", "http://localhost:8080/api/v1");

        private async Task ConnectAsync()
        {
            try { await Online!.ConnectAsync(); }
            catch (Exception e)
            {
                if (this == null) return;   // the scene was closed while the call was going on: the database was closed with it
                Debug.LogWarning("The server could not be reached: " + e.Message);
            }
            if (this != null) Changed?.Invoke();
        }

        /// <summary>Starts a new stage: new questions, all gates shut.</summary>
        public void NewStage()
        {
            if (Bank == null) throw new InvalidOperationException("The questions were not loaded.");
            Session = new StageSession(Bank, RegionId, new System.Random());
            foreach (var gate in Gates) gate.Close();
            Submission = null; ServerResult = null; ServerTried = false; LastFeedback = null; OpenGate = null;
            _startedAt = DateTimeOffset.UtcNow;
            SetState(FlowState.Exploring);
        }

        private void SetState(FlowState state)
        {
            State = state;
            if (Player != null) Player.Frozen = state != FlowState.Exploring;
            Changed?.Invoke();
        }

        /// <summary>Code Fixer takes the screen and the keys: the player cannot walk and no gate opens until <see cref="ExitFixer"/>.</summary>
        public void EnterFixer() { if (State == FlowState.Exploring) SetState(FlowState.Fixer); }

        /// <summary>Back to the village, where the stage was left.</summary>
        public void ExitFixer() { if (State == FlowState.Fixer) SetState(FlowState.Exploring); }

        public void NotifyChanged() => Changed?.Invoke();

        /// <summary>The gate that the player can open now: the next shut gate, and near enough.</summary>
        public QuestionGate? OpenableGate()
        {
            if (Session == null || State != FlowState.Exploring || !Session.AtGateBoundary || Session.Complete) return null;
            foreach (var gate in Gates)
                if (gate.Index == Session.GateOfCurrent && !gate.IsOpen && (Player == null || gate.DistanceTo(Player.transform.position) <= OpenDistance)) return gate;
            return null;
        }

        /// <summary>The key E (or the button): opens the gate that is near, and shows its first question.</summary>
        public bool TryOpenGate()
        {
            var gate = OpenableGate();
            if (gate == null) return false;
            OpenGate = gate;
            ShowQuestion();
            return true;
        }

        private void ShowQuestion()
        {
            QuestionShownAt = Clock();
            SetState(FlowState.Asking);
        }

        public float SecondsLeft => Session == null ? 0 : Mathf.Max(0, Session.TimeLimitMs / 1000f - (Clock() - QuestionShownAt));

        /// <summary>The player chose answer 0 to 3 (a click or the keys 1 to 4), or the time ran out (-1).</summary>
        public AnswerFeedback? Choose(int choice)
        {
            if (State != FlowState.Asking || Session == null) return null;
            var ms = Mathf.RoundToInt((Clock() - QuestionShownAt) * 1000f);
            if (choice >= 0 && ms < GameRules.MinAnswerMs) return null;   // nobody can read a question and answer in 0.3 seconds: the click is ignored
            LastFeedback = Session.Answer(choice, choice < 0 ? Session.TimeLimitMs : ms);
            SetState(FlowState.Feedback);
            return LastFeedback;
        }

        /// <summary>After the feedback: the next question of the gate, or the gate opens, or the stage ends.</summary>
        public void Continue()
        {
            if (State != FlowState.Feedback || Session == null) return;
            if (Session.Complete) { FinishStage(); return; }
            if (Session.AtGateBoundary)
            {
                OpenGate?.Open();
                OpenGate = null;
                SetState(FlowState.Exploring);
                return;
            }
            ShowQuestion();
        }

        private void FinishStage()
        {
            OpenGate?.Open();
            OpenGate = null;
            Submission = Session!.ToSubmission(_startedAt, DateTimeOffset.UtcNow, null);
            SetState(FlowState.StageDone);
            _ = SendAsync(Submission);
        }

        private async Task SendAsync(RunSubmission submission)
        {
            try { if (Online != null) ServerResult = await Online.SendRunAsync(submission); }
            catch (Exception e)
            {
                if (this == null) return;
                Debug.LogWarning("The result could not be sent now: " + e.Message);
            }
            if (this == null) return;
            ServerTried = true;
            Changed?.Invoke();
        }

        private void Update()
        {
            if (Session == null) return;
            if (State == FlowState.Asking && SecondsLeft <= 0) Choose(-1);
            var keys = Keyboard.current;
            if (keys == null) return;
            switch (State)
            {
                case FlowState.Exploring when keys.eKey.wasPressedThisFrame: TryOpenGate(); break;
                case FlowState.Asking:
                    if (keys.digit1Key.wasPressedThisFrame) Choose(0);
                    else if (keys.digit2Key.wasPressedThisFrame) Choose(1);
                    else if (keys.digit3Key.wasPressedThisFrame) Choose(2);
                    else if (keys.digit4Key.wasPressedThisFrame) Choose(3);
                    break;
                case FlowState.Feedback when keys.spaceKey.wasPressedThisFrame || keys.enterKey.wasPressedThisFrame: Continue(); break;
                case FlowState.StageDone when keys.rKey.wasPressedThisFrame: NewStage(); break;
            }
        }

        private void OnDestroy() => Online?.Dispose();
    }
}
