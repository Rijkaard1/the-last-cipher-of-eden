using Eden.Core;
using Eden.Game;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// Controls the first screens: main menu, how to play, story briefing, language choice
    /// and the level introduction. Only one panel is visible at a time.
    /// The fields are filled in by the menu command  Eden > Build Main Scene.
    /// </summary>
    public class UIManager : MonoBehaviour
    {
        public static readonly Color Gold = new Color32(0xC9, 0xA2, 0x4B, 0xFF);
        public static readonly Color ButtonColor = new Color32(0x2E, 0x37, 0x63, 0xFF);
        public static readonly Color SelectedColor = new Color32(0x5A, 0x48, 0x1E, 0xFF);
        public static readonly Color DisabledColor = new Color32(0x1A, 0x1D, 0x2C, 0xFF);
        public static readonly Color Muted = new Color32(0x8A, 0x8F, 0xA8, 0xFF);

        [Header("Panels")]
        public GameObject mainMenuPanel;
        public GameObject howToPlayPanel;
        public GameObject briefingPanel;
        public GameObject languagePanel;
        public GameObject levelIntroPanel;

        [Header("Main menu")]
        public Button startButton;
        public Button howToPlayButton;
        public Button exitButton;
        public Button howToPlayBackButton;

        [Header("Briefing (story, instructions, warning)")]
        public Text briefingHeading;
        public Text briefingBody;
        public Text briefingPage;
        public Button briefingBackButton;
        public Button briefingNextButton;
        public Text briefingNextLabel;
        [Tooltip("The characters on the briefing pages (filled by Eden > Build Main Scene).")]
        public BriefingScene briefingScene;

        [Header("Language choice (same order as the Language list)")]
        public Button[] languageButtons;
        public Text[] languageLabels;
        public Text[] languageNotes;
        public Text selectedLanguageText;
        public Button languageBackButton;
        public Button beginButton;

        [Header("Level introduction")]
        public Text levelTitle;
        public Text levelLanguage;
        public Text levelDetails;
        public Text bugCounter;
        public Button levelMenuButton;
        public Button levelEnterButton;
        [Tooltip("Her cell with the current number of Bugs; cellSprites are cell_0 to cell_5.")]
        public Image levelCell;
        public Sprite[] cellSprites;

        [Header("Pause and the leave question")]
        public PauseUI pause;

        [Header("Story scenes (before Professional, after Legend)")]
        public StoryUI story;

        [Header("Screen changes")]
        [Tooltip("A cover in the night colour over every screen: it melts away each time the screen changes (null: no fade).")]
        public Image fader;

        private const float FadeFrom = 0.85f;     // how dark the cover is when a new screen appears
        private const float FadeTime = 0.35f;     // seconds for the cover to melt away
        private GameObject shownPanel;
        private float fadeStart = -10f;

        private int page;
        private bool hasChoice;
        private Language choice;

        private void Awake()
        {
            startButton.onClick.AddListener(OpenBriefing);
            howToPlayButton.onClick.AddListener(() => Show(howToPlayPanel));
            exitButton.onClick.AddListener(ExitGame);
            howToPlayBackButton.onClick.AddListener(ShowMainMenu);

            briefingBackButton.onClick.AddListener(BriefingBack);
            briefingNextButton.onClick.AddListener(BriefingNext);

            for (int i = 0; i < languageButtons.Length; i++)
            {
                Language language = (Language)i;
                languageButtons[i].onClick.AddListener(() => SelectLanguage(language));
            }
            languageBackButton.onClick.AddListener(OpenBriefing);
            beginButton.onClick.AddListener(BeginAdventure);
            levelMenuButton.onClick.AddListener(AskToLeaveAdventure);
            levelEnterButton.onClick.AddListener(() => GameManager.Instance.EnterLevel());
        }

        private void Start()
        {
            GameManager.Instance.LevelStarted += OnLevelStarted;
            ShowMainMenu();
        }

        // ------------------------------------------------------------ panels

        public void Show(GameObject panel)
        {
            // every screen is a direct child of the Canvas, so this also covers the play screens.
            // The Pause button and its pop-up are children too, but they are not screens; nor is the fade cover.
            foreach (Transform child in transform)
            {
                if (pause != null && pause.Owns(child.gameObject)) continue;
                if (fader != null && child == fader.transform) continue;
                child.gameObject.SetActive(child.gameObject == panel);
            }

            // a new screen fades in: the cover starts dark and melts away (the same screen again does not flicker)
            if (panel != shownPanel) fadeStart = Time.unscaledTime;
            shownPanel = panel;
            UpdateFade();
        }

        private void Update()
        {
            UpdateFade();
        }

        private void UpdateFade()
        {
            if (fader == null) return;
            float u = Mathf.Clamp01((Time.unscaledTime - fadeStart) / FadeTime);
            float alpha = FadeFrom * (1f - u) * (1f - u);   // fast at first, then gently
            var c = fader.color;
            fader.color = new Color(c.r, c.g, c.b, alpha);
            fader.enabled = alpha > 0.001f;
            if (fader.enabled) fader.transform.SetAsLastSibling();   // on top of every screen while it shows
        }

        public void ShowMainMenu() { Show(mainMenuPanel); }

        // ------------------------------------------------------------ briefing

        public void OpenBriefing()
        {
            ShowBriefingPage(0);
            Show(briefingPanel);
        }

        public void ShowBriefingPage(int index)
        {
            page = index;
            int count = GameText.BriefingHeadings.Length;
            briefingHeading.text = GameText.BriefingHeadings[page];
            briefingBody.text = GameText.BriefingBodies[page];
            briefingPage.text = (page + 1) + " / " + count;
            briefingNextLabel.text = page == count - 1 ? "I Understand" : "Next";
            if (briefingScene != null) briefingScene.ShowPage(page);   // the Coder's face, bubbles, the Byte Spider
        }

        private void BriefingBack()
        {
            if (page == 0) ShowMainMenu();
            else ShowBriefingPage(page - 1);
        }

        private void BriefingNext()
        {
            if (page < GameText.BriefingHeadings.Length - 1) ShowBriefingPage(page + 1);
            else OpenLanguageChoice();
        }

        // ------------------------------------------------------------ language choice

        public void OpenLanguageChoice()
        {
            hasChoice = false;
            RefreshLanguages();
            Show(languagePanel);
        }

        /// <summary>A language can be chosen only when its question file exists.</summary>
        public void RefreshLanguages()
        {
            for (int i = 0; i < languageButtons.Length; i++)
            {
                Language language = (Language)i;
                bool ready = QuestionLoader.Exists(language);
                bool selected = hasChoice && choice == language;

                languageButtons[i].interactable = ready;
                languageButtons[i].image.color = selected ? SelectedColor : (ready ? ButtonColor : DisabledColor);
                languageLabels[i].text = GameText.Name(language);
                languageLabels[i].color = ready ? Gold : Muted;
                languageNotes[i].text = ready ? (selected ? "Selected" : "Ready") : "Coming soon";
                languageNotes[i].color = ready ? Color.white : Muted;
            }

            beginButton.interactable = hasChoice;
            selectedLanguageText.text = hasChoice
                ? "Your language: " + GameText.Name(choice) + ". It cannot be changed during the adventure."
                : "Choose one language. It cannot be changed during the adventure.";
        }

        private void SelectLanguage(Language language)
        {
            hasChoice = true;
            choice = language;
            RefreshLanguages();
        }

        private void BeginAdventure()
        {
            if (!hasChoice) return;
            GameManager.Instance.StartAdventure(choice);   // raises LevelStarted, which shows the level introduction
        }

        // ------------------------------------------------------------ level introduction

        /// <summary>
        /// A level begins. Before the Professional level the Coder first explains, in a story scene, that the
        /// last two levels are harder and that hints are now available.
        /// </summary>
        private void OnLevelStarted(Difficulty level)
        {
            if (level == Difficulty.Professional && story != null)
                story.Play(StoryUI.ProfessionalScene(), "Continue", ShowLevelIntro);
            else
                ShowLevelIntro();
        }

        public void ShowLevelIntro()
        {
            var session = GameManager.Instance.Session;
            levelTitle.text = session.Level + " Level";
            levelLanguage.text = GameText.Name(session.Language);
            levelDetails.text = GameText.LevelDetails(session.Level);
            bugCounter.text = "Bugs in the cell:  " + session.Cell.BugCount + " / " + session.Cell.MaxBugs;
            QuestionUI.ShowCell(levelCell, cellSprites, session.Cell.BugCount);
            Show(levelIntroPanel);
        }

        /// <summary>Back to Menu during an adventure: asks "Are you sure?" first.</summary>
        public void AskToLeaveAdventure()
        {
            if (pause != null) pause.ConfirmLeave();
            else LeaveAdventure();   // a scene built before the pause pop-up existed
        }

        /// <summary>Back to the main menu. The adventure in progress is dropped.</summary>
        public void LeaveAdventure()
        {
            GameManager.Instance.AbandonAdventure();
            ShowMainMenu();
        }

        private void ExitGame()
        {
            GameManager.Instance.ExitGame();
        }
    }
}
