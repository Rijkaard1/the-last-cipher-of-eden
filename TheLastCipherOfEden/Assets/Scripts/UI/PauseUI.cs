using Eden.Core;
using Eden.Game;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// Pause during an adventure, and the "Are you sure?" question before leaving it.
    ///
    /// The Pause button (bottom-left) and the Esc key work on every screen of an adventure
    /// that is still going: level introduction, warning card, question, map, Boss Bug and
    /// final challenge. They are hidden on the menus and on the ending screens.
    ///
    /// One pop-up is used for both:
    ///   Paused                - the timer stops and the screen behind is covered.
    ///                           Back to Menu asks first; Resume goes on.
    ///   Leave the Adventure?  - Leave drops the adventure; Stay goes back.
    ///
    /// The fields are filled in by the menu command  Eden > Build Main Scene.
    /// </summary>
    public class PauseUI : MonoBehaviour
    {
        public UIManager ui;

        [Header("Pause button (always on top during an adventure)")]
        public Button pauseButton;

        [Header("Pop-up")]
        public GameObject popup;
        public Text popupTitle;
        public Text popupBody;
        public Button leftButton;
        public Text leftLabel;
        public Button rightButton;
        public Text rightLabel;
        [Tooltip("The Sound On/Off button under the pop-up, shown only on the pause screen.")]
        public GameObject soundToggle;

        private enum Mode { Closed, Paused, ConfirmLeave }

        private Mode mode = Mode.Closed;
        private bool confirmFromPause;   // Stay goes back to the pause pop-up instead of closing

        private void Awake()
        {
            pauseButton.onClick.AddListener(OpenPause);
            leftButton.onClick.AddListener(LeftPressed);
            rightButton.onClick.AddListener(RightPressed);
        }

        private void Start()
        {
            Close();
        }

        /// <summary>The Pause button and the pop-up are not screens: UIManager.Show leaves them alone.</summary>
        public bool Owns(GameObject child)
        {
            return child == pauseButton.gameObject || child == popup;
        }

        private static bool AdventureGoingOn
        {
            get
            {
                var game = GameManager.Instance;
                if (game == null || game.Session == null) return false;
                var state = game.Session.State;
                return state == GameState.Playing || state == GameState.LevelComplete || state == GameState.FinalChallenge;
            }
        }

        private void Update()
        {
            bool showButton = mode == Mode.Closed && AdventureGoingOn;
            if (pauseButton.gameObject.activeSelf != showButton) pauseButton.gameObject.SetActive(showButton);

            if (!Input.GetKeyDown(KeyCode.Escape)) return;
            switch (mode)
            {
                case Mode.Closed: OpenPause(); break;
                case Mode.Paused: Resume(); break;
                case Mode.ConfirmLeave: Stay(); break;
            }
        }

        // ------------------------------------------------------------ pause

        public void OpenPause()
        {
            if (!AdventureGoingOn) return;
            GameManager.Instance.PauseGame();
            mode = Mode.Paused;
            popupTitle.text = "Paused";
            popupBody.text = "The timer is stopped, and the question stays hidden until you come back.\n" +
                             "Press Esc or Resume to go on.";
            leftLabel.text = "Back to Menu";
            rightLabel.text = "Resume";
            if (soundToggle != null) soundToggle.SetActive(true);
            OpenPopup();
        }

        public void Resume()
        {
            GameManager.Instance.ResumeGame();
            Close();
        }

        // ------------------------------------------------------------ are you sure?

        /// <summary>Asks before the adventure is dropped. Used by every Back to Menu during an adventure.</summary>
        public void ConfirmLeave()
        {
            if (!AdventureGoingOn)   // nothing to lose
            {
                ui.LeaveAdventure();
                return;
            }
            confirmFromPause = mode == Mode.Paused;
            if (!confirmFromPause) GameManager.Instance.PauseGame();
            mode = Mode.ConfirmLeave;
            popupTitle.text = "Leave the Adventure?";
            popupBody.text = "All progress will be lost: your level, your answers and the Bugs in the cell.\n" +
                             "Next time you start again from the Beginner level.";
            leftLabel.text = "Leave";
            rightLabel.text = "Stay";
            if (soundToggle != null) soundToggle.SetActive(false);
            OpenPopup();
        }

        private void Stay()
        {
            if (confirmFromPause) OpenPause();
            else Resume();
        }

        private void Leave()
        {
            Close();
            ui.LeaveAdventure();   // also clears the pause in GameManager
        }

        // ------------------------------------------------------------ pop-up

        private void LeftPressed()
        {
            if (mode == Mode.Paused) ConfirmLeave();
            else if (mode == Mode.ConfirmLeave) Leave();
        }

        private void RightPressed()
        {
            if (mode == Mode.Paused) Resume();
            else if (mode == Mode.ConfirmLeave) Stay();
        }

        private void OpenPopup()
        {
            popup.SetActive(true);
            popup.transform.SetAsLastSibling();   // in front of every screen
            pauseButton.gameObject.SetActive(false);
        }

        private void Close()
        {
            mode = Mode.Closed;
            confirmFromPause = false;
            popup.SetActive(false);
        }
    }
}
