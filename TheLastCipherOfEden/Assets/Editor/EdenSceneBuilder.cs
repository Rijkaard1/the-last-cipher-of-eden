using System;
using System.IO;
using Eden.Core;
using Eden.Game;
using Eden.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Eden.EditorTools
{
    /// <summary>
    /// Builds Assets/Scenes/Main.unity with every first screen as normal GameObjects.
    /// Menu:  Eden > Build Main Scene.   Running it again REPLACES the scene, so change the
    /// look here (or stop using this tool once you start editing the scene by hand).
    /// </summary>
    public static class EdenSceneBuilder
    {
        private const string ScenePath = "Assets/Scenes/Main.unity";
        private const string LogoPath = "Assets/Art/UI/eden_logo.png";

        private static readonly Color Night = new Color32(0x14, 0x18, 0x2B, 0xFF);
        private static readonly Color Gold = UIManager.Gold;
        private static readonly Color Red = new Color32(0xD1, 0x49, 0x5B, 0xFF);
        private static readonly Color Paper = new Color32(0xE8, 0xE2, 0xCF, 0xFF);

        private static Font font;        // normal text (Chakra Petch)
        private static Font titleFont;   // titles and headings (Orbitron)
        private static Font buttonFont;  // button labels (Chakra Petch SemiBold)
        private static Font codeFont;    // code in the questions (JetBrains Mono)
        private static Sprite cornerLogo;
        private static Sprite roundFill;     // white box with round corners, tinted by each Image
        private static Sprite roundBorder;   // the matching outline

        [MenuItem("Eden/Build Main Scene")]
        public static void Build()
        {
            font = LoadFont("ChakraPetch-Regular");
            titleFont = LoadFont("Orbitron-Bold");
            buttonFont = LoadFont("ChakraPetch-SemiBold");
            codeFont = LoadFont("JetBrainsMono-Regular");
            Sprite logo = LoadLogo();
            cornerLogo = logo;
            roundFill = LoadRound("Assets/Art/UI/round_fill.png");
            roundBorder = LoadRound("Assets/Art/UI/round_border.png");

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            // ---- camera
            var camGo = new GameObject("Main Camera", typeof(Camera), typeof(AudioListener));
            camGo.tag = "MainCamera";
            camGo.transform.position = new Vector3(0, 0, -10);
            var cam = camGo.GetComponent<Camera>();
            cam.orthographic = true;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Night;

            // ---- canvas
            var canvasGo = new GameObject("Canvas", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            canvasGo.layer = LayerMask.NameToLayer("UI");
            var canvas = canvasGo.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceCamera;
            canvas.worldCamera = cam;
            canvas.planeDistance = 5;
            var scaler = canvasGo.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);
            scaler.matchWidthOrHeight = 0.5f;

            new GameObject("EventSystem", typeof(EventSystem), typeof(StandaloneInputModule));
            new GameObject("Game", typeof(GameManager));

            var ui = canvasGo.AddComponent<UIManager>();
            var root = canvasGo.transform;

            BuildMainMenu(ui, root, logo);
            BuildHowToPlay(ui, root);
            BuildBriefing(ui, root);
            BuildLanguageChoice(ui, root);
            BuildLevelIntro(ui, root);

            var play = canvasGo.AddComponent<QuestionUI>();
            play.ui = ui;
            BuildWarningCard(play, root);
            BuildQuestion(play, root);
            BuildMap(play, root);
            BuildGameOver(play, root);

            var final = canvasGo.AddComponent<FinalUI>();
            final.ui = ui;
            final.play = play;
            BuildBoss(final, root);
            BuildFinal(final, root);
            BuildVictory(final, root);
            BuildBadEnding(final, root);

            // the story scenes (before Professional, after Legend)
            var story = BuildStory(ui, root);
            ui.story = story;
            final.story = story;
            play.story = story;   // the defeat scene before the game over screen

            // built last, so the Pause button and its pop-up are in front of every screen
            var pause = canvasGo.AddComponent<PauseUI>();
            pause.ui = ui;
            ui.pause = pause;
            BuildPause(pause, root);

            // the fade cover for screen changes: over everything, in the night colour, never blocking a click
            var fader = NewRect(root, "ScreenFade");
            fader.anchorMin = Vector2.zero;
            fader.anchorMax = Vector2.one;
            fader.offsetMin = Vector2.zero;
            fader.offsetMax = Vector2.zero;
            ui.fader = fader.gameObject.AddComponent<Image>();
            ui.fader.color = new Color(Night.r, Night.g, Night.b, 0f);
            ui.fader.raycastTarget = false;
            ui.fader.enabled = false;

            // what the scene shows before Play is pressed
            ui.ShowBriefingPage(0);
            ui.RefreshLanguages();
            ui.levelTitle.text = "Beginner Level";
            ui.levelLanguage.text = "Python";
            ui.levelDetails.text = GameText.LevelDetails(Difficulty.Beginner);
            ui.bugCounter.text = "Bugs in the cell:  0 / " + GameRules.MaxBugs;
            ui.Show(ui.mainMenuPanel);

            Directory.CreateDirectory("Assets/Scenes");
            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            PlayerSettings.productName = GameText.Title;
            AssetDatabase.SaveAssets();
            Debug.Log("[Eden] Scene built: " + ScenePath);
        }

        // ================================================================ screens

        private static void BuildMainMenu(UIManager ui, Transform root, Sprite logo)
        {
            var panel = Panel(root, "MainMenuPanel", false);
            ui.mainMenuPanel = panel.gameObject;

            var img = Child(panel, "Logo", 0.5f, 0.80f, 260, 260).gameObject.AddComponent<Image>();
            img.sprite = logo;
            img.preserveAspect = true;

            Label(panel, "Title", GameText.Title, 76, Gold, 0.5f, 0.595f, 1760, 120, FontStyle.Bold);
            Label(panel, "Subtitle", GameText.Subtitle, 34, Paper, 0.5f, 0.515f, 1500, 60);

            ui.startButton = MakeButton(panel, "StartButton", "Start Adventure", 0.5f, 0.385f, 520, 96);
            ui.howToPlayButton = MakeButton(panel, "HowToPlayButton", "How to Play", 0.5f, 0.270f, 520, 96);
            ui.exitButton = MakeButton(panel, "ExitButton", "Exit", 0.5f, 0.155f, 520, 96);
            MakeSoundToggle(panel, 0.915f, 0.925f);   // top-right corner

            Label(panel, "Footer", "DTI413 Innovation Project  |  Kasem Bundit University", 22, UIManager.Muted,
                  0.5f, 0.055f, 1500, 40);
        }

        private static void BuildHowToPlay(UIManager ui, Transform root)
        {
            var panel = Panel(root, "HowToPlayPanel");
            ui.howToPlayPanel = panel.gameObject;

            Label(panel, "Heading", "How to Play", 54, Gold, 0.5f, 0.885f, 1500, 100, FontStyle.Bold);
            Rule(panel, 0.825f);
            var body = Label(panel, "Body", GameText.HowToPlay, 29, Paper, 0.5f, 0.50f, 1480, 640);
            body.alignment = TextAnchor.UpperLeft;
            body.lineSpacing = 1.1f;
            ui.howToPlayBackButton = MakeButton(panel, "BackButton", "Back", 0.5f, 0.10f, 360, 84);
        }

        private static void BuildBriefing(UIManager ui, Transform root)
        {
            var panel = Panel(root, "BriefingPanel");
            ui.briefingPanel = panel.gameObject;

            ui.briefingHeading = Label(panel, "Heading", "The Story", 54, Gold, 0.5f, 0.885f, 1500, 100, FontStyle.Bold);
            Rule(panel, 0.825f);

            // The Coder tells the briefing in speech bubbles; on the warning page the Byte Spider joins him.
            var scene = panel.gameObject.AddComponent<BriefingScene>();
            ui.briefingScene = scene;
            scene.coderNormal = LoadCharacter("boy");
            scene.coderSad = LoadCharacter("boy_sad");
            scene.coderWorried = LoadCharacter("boy_worried");

            // ---- the Byte Spider on its thread (warning page), hanging from the top-right corner
            var spider = NewRect(panel, "ByteSpider");
            spider.anchorMin = spider.anchorMax = new Vector2(0.86f, 0.97f);
            spider.pivot = new Vector2(0.5f, 1f);              // it sways around the top of its thread
            spider.sizeDelta = new Vector2(300, 680);
            spider.anchoredPosition = Vector2.zero;
            var thread = NewRect(spider, "Thread");
            thread.anchorMin = thread.anchorMax = new Vector2(0.5f, 1f);
            thread.pivot = new Vector2(0.5f, 1f);
            thread.sizeDelta = new Vector2(3, 470);
            thread.anchoredPosition = Vector2.zero;
            var threadImage = thread.gameObject.AddComponent<Image>();
            threadImage.color = new Color(Paper.r, Paper.g, Paper.b, 0.55f);
            threadImage.raycastTarget = false;
            var spiderPicture = NewRect(spider, "Spider");
            spiderPicture.anchorMin = spiderPicture.anchorMax = new Vector2(0.5f, 1f);
            spiderPicture.pivot = new Vector2(0.5f, 1f);
            spiderPicture.sizeDelta = new Vector2(300, 300);
            spiderPicture.anchoredPosition = new Vector2(0, -365);   // the top of its body meets the end of the thread
            var spiderImage = spiderPicture.gameObject.AddComponent<Image>();
            spiderImage.sprite = LoadCharacter("bug");
            spiderImage.preserveAspect = true;
            spiderImage.raycastTarget = false;
            scene.spider = spider;

            // ---- the Coder, standing on the left (pivot at his feet, so he breathes upwards)
            var coder = Child(panel, "Coder", 0.16f, 0.45f, 430, 602);
            coder.pivot = new Vector2(0.5f, 0f);
            coder.anchoredPosition = new Vector2(0, -301);
            var coderImage = coder.gameObject.AddComponent<Image>();
            coderImage.sprite = scene.coderSad;
            coderImage.preserveAspect = true;
            coderImage.raycastTarget = false;
            scene.coder = coder;
            scene.coderImage = coderImage;

            // ---- pages 1 and 2: the Coder's big speech bubble
            Text storyText;
            scene.storyBubble = SpeechBubble(panel, "StoryBubble", 0.625f, 0.49f, 1280, 590, 0f, 0.664f, Gold, 32, out storyText);
            ui.briefingBody = storyText;

            // ---- page 3: the Coder's warning, and the Byte Spider's bubble (red edge, pointing right)
            scene.warningBubble = SpeechBubble(panel, "WarningBubble", 0.53f, 0.66f, 880, 200, 0f, 0.2f, Gold, 30, out scene.warningText);
            scene.spiderBubble = SpeechBubble(panel, "SpiderBubble", 0.53f, 0.36f, 880, 330, 1f, 0.87f, Red, 28, out scene.spiderText);
            scene.warningBubble.gameObject.SetActive(false);
            scene.spiderBubble.gameObject.SetActive(false);
            spider.gameObject.SetActive(false);

            ui.briefingBackButton = MakeButton(panel, "BackButton", "Back", 0.30f, 0.10f, 360, 84);
            ui.briefingPage = Label(panel, "Page", "1 / 3", 30, UIManager.Muted, 0.5f, 0.10f, 200, 60);
            ui.briefingNextButton = MakeButton(panel, "NextButton", "Next", 0.70f, 0.10f, 360, 84);
            ui.briefingNextLabel = ui.briefingNextButton.GetComponentInChildren<Text>();
        }

        private static void BuildLanguageChoice(UIManager ui, Transform root)
        {
            var panel = Panel(root, "LanguagePanel");
            ui.languagePanel = panel.gameObject;

            Label(panel, "Heading", "Choose Your Language", 54, Gold, 0.5f, 0.885f, 1500, 100, FontStyle.Bold);
            Rule(panel, 0.825f);
            ui.selectedLanguageText = Label(panel, "Selected", "", 28, Paper, 0.5f, 0.775f, 1500, 50);

            int count = Enum.GetValues(typeof(Language)).Length;
            ui.languageButtons = new Button[count];
            ui.languageLabels = new Text[count];
            ui.languageNotes = new Text[count];

            var grid = Child(panel, "Languages", 0.5f, 0.48f, 1380, 480);
            float[] columns = { 0.5f / 3f, 0.5f, 2.5f / 3f };
            float[] rows = { 5f / 6f, 0.5f, 1f / 6f };
            for (int i = 0; i < count; i++)
            {
                var language = (Language)i;
                var button = MakeButton(grid, language + "Button", "", columns[i % 3], rows[i / 3], 430, 136);
                var label = button.GetComponentInChildren<Text>();
                label.font = titleFont;
                label.fontSize = 36;
                Place(label.rectTransform, 0.5f, 0.62f, 420, 70);
                ui.languageButtons[i] = button;
                ui.languageLabels[i] = label;
                ui.languageNotes[i] = Label(button.transform, "Note", "", 22, Color.white, 0.5f, 0.22f, 420, 36);
            }

            ui.languageBackButton = MakeButton(panel, "BackButton", "Back", 0.30f, 0.10f, 360, 84);
            ui.beginButton = MakeButton(panel, "BeginButton", "Begin Adventure", 0.70f, 0.10f, 420, 84);

            // Byte Spiders in the free corners, grinning evil at the player.
            // Top-right: one hangs on a thread beside the languages and sways.
            var evil = LoadCharacter("bug_evil");
            var hanging = NewRect(panel, "HangingSpider");
            hanging.anchorMin = hanging.anchorMax = new Vector2(0.925f, 0.97f);
            hanging.pivot = new Vector2(0.5f, 1f);
            hanging.sizeDelta = new Vector2(230, 540);
            hanging.anchoredPosition = Vector2.zero;
            var thread = NewRect(hanging, "Thread");
            thread.anchorMin = thread.anchorMax = new Vector2(0.5f, 1f);
            thread.pivot = new Vector2(0.5f, 1f);
            thread.sizeDelta = new Vector2(3, 300);
            thread.anchoredPosition = Vector2.zero;
            var threadImage = thread.gameObject.AddComponent<Image>();
            threadImage.color = new Color(Paper.r, Paper.g, Paper.b, 0.55f);
            threadImage.raycastTarget = false;
            var hangingSpider = NewRect(hanging, "Spider");
            hangingSpider.anchorMin = hangingSpider.anchorMax = new Vector2(0.5f, 1f);
            hangingSpider.pivot = new Vector2(0.5f, 1f);
            hangingSpider.sizeDelta = new Vector2(230, 230);
            hangingSpider.anchoredPosition = new Vector2(0, -220);   // the top of its body meets the end of the thread
            AddPicture(hangingSpider, evil).raycastTarget = true;   // a tap sends it up its thread (ShooSpider)
            var swing = hanging.gameObject.AddComponent<IdleMotion>();
            swing.bob = 0f;
            swing.sway = 4f;
            swing.speed = 1.3f;
            var climb = hanging.gameObject.AddComponent<ShooSpider>();
            climb.away = Vector2.up;
            climb.distance = 650f;

            // Bottom corners: two peek in at a tilt and bob; a tap sends them out of their corner.
            PeekingSpider(panel, "PeekingSpiderLeft", 0.075f, 0.15f, 18f, 1.0f, evil, new Vector2(-1f, -1f));
            PeekingSpider(panel, "PeekingSpiderRight", 0.925f, 0.15f, -18f, 2.6f, evil, new Vector2(1f, -1f));
        }

        /// <param name="shooAway">When not zero, the spider runs away in this direction when tapped (ShooSpider).</param>
        private static void PeekingSpider(Transform parent, string name, float x, float y, float angle, float phase, Sprite sprite,
                                          Vector2 shooAway = default)
        {
            var spider = Child(parent, name, x, y, 220, 220);
            var picture = AddPicture(spider, sprite);
            var motion = spider.gameObject.AddComponent<IdleMotion>();
            motion.baseAngle = angle;
            motion.bob = 6f;
            motion.sway = 3f;
            motion.speed = 1.6f;
            motion.phase = phase;

            if (shooAway != Vector2.zero)
            {
                picture.raycastTarget = true;
                var shoo = spider.gameObject.AddComponent<ShooSpider>();
                shoo.away = shooAway;
                shoo.distance = 450f;
            }
        }

        /// <summary>Her cell with 0 to 5 Byte Spiders on it (cell_0 to cell_5).</summary>
        private static Sprite[] LoadCells()
        {
            var cells = new Sprite[GameRules.MaxBugs + 1];
            for (int n = 0; n < cells.Length; n++)
                cells[n] = LoadCharacter("cell_" + n);
            return cells;
        }

        private static Image AddPicture(RectTransform rect, Sprite sprite)
        {
            var image = rect.gameObject.AddComponent<Image>();
            image.sprite = sprite;
            image.preserveAspect = true;
            image.raycastTarget = false;
            return image;
        }

        /// <summary>One small Byte Spider in the bug counter (QuestionUI.PaintBugs colours it full or faint).</summary>
        private static Image SpiderIcon(Transform parent, string name, float x, float y, Sprite icon)
        {
            var image = AddPicture(Child(parent, name, x, y, 64, 48), icon);
            image.color = QuestionUI.EmptySpider;
            return image;
        }

        private static void BuildLevelIntro(UIManager ui, Transform root)
        {
            var panel = Panel(root, "LevelIntroPanel");
            ui.levelIntroPanel = panel.gameObject;

            ui.levelLanguage = Label(panel, "Language", "Python", 36, Paper, 0.5f, 0.80f, 1500, 60);
            ui.levelTitle = Label(panel, "Title", "Beginner Level", 84, Gold, 0.5f, 0.68f, 1500, 140, FontStyle.Bold);
            Rule(panel, 0.59f);
            ui.levelDetails = Label(panel, "Details", "", 36, Paper, 0.5f, 0.51f, 1500, 60);
            ui.bugCounter = Label(panel, "BugCounter", "", 40, Red, 0.5f, 0.41f, 1500, 70, FontStyle.Bold);
            ui.levelMenuButton = MakeButton(panel, "MenuButton", "Back to Menu", 0.30f, 0.12f, 400, 84);
            ui.levelEnterButton = MakeButton(panel, "EnterButton", "Enter the Level", 0.70f, 0.12f, 400, 84);

            // her cell on the right, with the current number of Byte Spiders on it
            ui.cellSprites = LoadCells();
            ui.levelCell = AddPicture(Child(panel, "Cell", 0.84f, 0.47f, 380, 418), ui.cellSprites[0]);
        }

        // ================================================================ play screens

        private static void BuildWarningCard(QuestionUI play, Transform root)
        {
            var panel = Panel(root, "WarningPanel");
            play.warningPanel = panel.gameObject;

            Label(panel, "Heading", "Warning", 54, Red, 0.5f, 0.885f, 1500, 100, FontStyle.Bold);
            Rule(panel, 0.825f);
            play.warningProgress = Label(panel, "Progress", "Beginner Level   |   Question 1 of 12", 32, Paper,
                                         0.5f, 0.715f, 1500, 60);
            play.warningType = Label(panel, "Type", "Multiple Choice", 64, Gold, 0.5f, 0.585f, 1700, 110, FontStyle.Bold);
            play.warningDetails = Label(panel, "Details", "", 32, Paper, 0.5f, 0.375f, 1400, 240);
            play.warningDetails.lineSpacing = 1.25f;
            play.readyButton = MakeButton(panel, "ReadyButton", "I'm Ready", 0.5f, 0.12f, 400, 84);

            // her cell on the right, with the current number of Byte Spiders on it
            play.cellSprites = LoadCells();
            play.warningCell = AddPicture(Child(panel, "Cell", 0.85f, 0.44f, 340, 374), play.cellSprites[0]);
        }

        private static void BuildQuestion(QuestionUI play, Transform root)
        {
            var panel = Panel(root, "QuestionPanel");
            play.questionPanel = panel.gameObject;

            // ---- top bar: progress, timer, bugs
            play.progressText = Label(panel, "Progress", "Beginner   |   Question 1 / 12", 28, Paper,
                                      0.255f, 0.915f, 560, 50);
            play.progressText.alignment = TextAnchor.MiddleLeft;

            play.timerText = Label(panel, "Timer", "40", 56, Gold, 0.5f, 0.925f, 300, 70, FontStyle.Bold);
            var bar = Child(panel, "TimerBar", 0.5f, 0.868f, 480, 12);
            var barImage = bar.gameObject.AddComponent<Image>();
            barImage.color = QuestionUI.EmptyDot;
            barImage.raycastTarget = false;
            var fill = NewRect(bar, "Fill");
            fill.anchorMin = Vector2.zero;
            fill.anchorMax = Vector2.one;
            fill.offsetMin = Vector2.zero;
            fill.offsetMax = Vector2.zero;
            play.timerFill = fill;
            play.timerFillImage = fill.gameObject.AddComponent<Image>();
            play.timerFillImage.color = Gold;
            play.timerFillImage.raycastTarget = false;

            Label(panel, "BugsLabel", "Bugs", 28, Paper, 0.765f, 0.915f, 120, 50).alignment = TextAnchor.MiddleRight;
            // the bug counter: one small Byte Spider for each place in the cell
            var bugIcon = LoadCharacter("bug_icon");
            play.bugDots = new Image[GameRules.MaxBugs];
            for (int i = 0; i < play.bugDots.Length; i++)
                play.bugDots[i] = SpiderIcon(panel, "Bug" + (i + 1), 0.825f + i * 0.03f, 0.915f, bugIcon);
            play.spiderIcons = bugIcon != null;
            play.streakText = Label(panel, "Streak", "", 22, UIManager.Muted, 0.879f, 0.866f, 300, 36);

            // ---- left column: the question and its code
            play.questionText = Label(panel, "QuestionText", "", 32, Color.white, 0.29f, 0.725f, 880, 200);
            play.questionText.alignment = TextAnchor.UpperLeft;
            play.questionText.supportRichText = false;

            var code = Box(panel, "CodeBox", 0.29f, 0.36f, 880, 440, new Color32(0x0C, 0x0F, 0x1D, 0xFF));
            play.codeBox = code.gameObject;
            var codeTextRt = NewRect(code, "Code");
            codeTextRt.anchorMin = Vector2.zero;
            codeTextRt.anchorMax = Vector2.one;
            codeTextRt.offsetMin = new Vector2(30, 24);
            codeTextRt.offsetMax = new Vector2(-30, -24);
            play.codeText = codeTextRt.gameObject.AddComponent<Text>();
            play.codeText.font = codeFont;
            play.codeText.fontSize = 24;
            play.codeText.color = new Color32(0xD8, 0xE6, 0xC8, 0xFF);
            play.codeText.alignment = TextAnchor.UpperLeft;
            play.codeText.horizontalOverflow = HorizontalWrapMode.Overflow;
            play.codeText.verticalOverflow = VerticalWrapMode.Overflow;
            play.codeText.lineSpacing = 1.1f;
            play.codeText.supportRichText = false;
            play.codeText.raycastTarget = false;

            // ---- right column: the answers
            float[] rows = { 0.735f, 0.615f, 0.495f, 0.375f };
            play.answerButtons = new Button[rows.Length];
            play.answerLabels = new Text[rows.Length];
            play.answerLetters = new Text[rows.Length];
            const float LetterWidth = 56f;   // the "A." column; the answer text starts right of it
            for (int i = 0; i < rows.Length; i++)
            {
                var button = MakeButton(panel, "Answer" + (char)('A' + i), "", 0.75f, rows[i], 730, 108);
                var label = button.GetComponentInChildren<Text>();
                label.font = font;
                label.color = Color.white;
                label.alignment = TextAnchor.MiddleLeft;
                label.supportRichText = false;
                label.resizeTextForBestFit = true;
                label.verticalOverflow = VerticalWrapMode.Truncate;   // best fit only shrinks text when it may not overflow
                label.resizeTextMinSize = 18;
                label.resizeTextMaxSize = 28;
                // the answer text sits right of the letter column, so a second line starts under the first word
                Place(label.rectTransform, 0.5f, 0.5f, 660 - LetterWidth, 92);
                label.rectTransform.anchoredPosition = new Vector2(LetterWidth / 2f, 0f);

                var letter = Label(button.transform, "Letter", (char)('A' + i) + ".", 28, Color.white,
                                   0.5f, 0.5f, LetterWidth, 92);
                letter.alignment = TextAnchor.MiddleLeft;
                letter.supportRichText = false;
                letter.rectTransform.anchoredPosition = new Vector2(-330f + LetterWidth / 2f, 0f);

                play.answerButtons[i] = button;
                play.answerLabels[i] = label;
                play.answerLetters[i] = letter;
            }

            // ---- under the answers: the hint before answering, the result after
            play.hintButton = MakeButton(panel, "HintButton", "Show Hint", 0.75f, 0.262f, 300, 66);
            play.hintButton.GetComponentInChildren<Text>().fontSize = 28;
            play.hintText = Label(panel, "HintText", "", 25, Gold, 0.75f, 0.15f, 730, 120);
            play.hintText.alignment = TextAnchor.UpperCenter;
            play.hintText.supportRichText = false;

            var result = NewRect(panel, "Result");
            result.anchorMin = Vector2.zero;
            result.anchorMax = Vector2.one;
            result.offsetMin = Vector2.zero;
            result.offsetMax = Vector2.zero;
            play.resultGroup = result.gameObject;
            play.resultTitle = Label(result, "Title", "Correct!", 40, QuestionUI.Green, 0.75f, 0.278f, 730, 60, FontStyle.Bold);
            play.resultBody = Label(result, "Body", "", 24, Paper, 0.75f, 0.185f, 730, 110);
            play.resultBody.alignment = TextAnchor.UpperCenter;
            play.resultBody.supportRichText = false;
            play.resultBody.resizeTextForBestFit = true;
            play.resultBody.resizeTextMinSize = 16;
            play.resultBody.resizeTextMaxSize = 24;
            play.continueButton = MakeButton(result, "ContinueButton", "Continue", 0.75f, 0.082f, 320, 66);
            play.continueButton.GetComponentInChildren<Text>().fontSize = 28;
            play.resultGroup.SetActive(false);

            BuildReactions(panel);
        }

        /// <summary>
        /// The characters that react to answers (ReactionUI), built last so they are in front of the question.
        /// They use the left and middle of the screen, away from the answers, the result and Continue.
        /// </summary>
        private static void BuildReactions(RectTransform panel)
        {
            var reactions = panel.gameObject.AddComponent<ReactionUI>();

            // ---- wrong answer: the grinning Byte Spider drops on its web between the two columns
            var spider = NewRect(panel, "ReactionSpider");
            spider.anchorMin = spider.anchorMax = new Vector2(0.515f, 0.97f);
            spider.pivot = new Vector2(0.5f, 1f);              // it sways around the top of its web
            spider.sizeDelta = new Vector2(230, 860);
            spider.anchoredPosition = Vector2.zero;
            var web = NewRect(spider, "Web");
            web.anchorMin = web.anchorMax = new Vector2(0.5f, 1f);
            web.pivot = new Vector2(0.5f, 1f);
            web.sizeDelta = new Vector2(3, 700);
            web.anchoredPosition = Vector2.zero;
            var webImage = web.gameObject.AddComponent<Image>();
            webImage.color = new Color(Paper.r, Paper.g, Paper.b, 0.6f);
            webImage.raycastTarget = false;
            var spiderPicture = NewRect(spider, "Spider");
            spiderPicture.anchorMin = spiderPicture.anchorMax = new Vector2(0.5f, 1f);
            spiderPicture.pivot = new Vector2(0.5f, 1f);
            spiderPicture.sizeDelta = new Vector2(230, 230);
            spiderPicture.anchoredPosition = new Vector2(0, -620);   // the top of its body meets the end of the web
            AddPicture(spiderPicture, LoadCharacter("bug_evil"));
            reactions.spider = spider;
            reactions.spiderBubble = SpeechBubble(panel, "SpiderReactionBubble", 0.26f, 0.20f, 700, 190, 1f, 0.75f,
                                                  Red, 30, out reactions.spiderText);

            // ---- a Bug driven out: the happy Coder rises from the bottom-left corner
            var coder = Child(panel, "ReactionCoder", 0.1f, 0f, 300, 420);
            coder.pivot = new Vector2(0.5f, 0f);
            coder.anchoredPosition = new Vector2(0, -120);   // his legs stay below the screen
            AddPicture(coder, LoadCharacter("boy_happy"));
            reactions.coder = coder;
            reactions.coderBubble = SpeechBubble(panel, "CoderReactionBubble", 0.36f, 0.17f, 720, 190, 0f, 0.55f,
                                                 Gold, 30, out reactions.coderText);
        }

        private static void BuildMap(QuestionUI play, Transform root)
        {
            var panel = Panel(root, "MapPanel");
            play.mapPanel = panel.gameObject;

            play.mapTitle = Label(panel, "Heading", "Beginner Level Complete", 54, Gold, 0.5f, 0.885f, 1500, 100, FontStyle.Bold);
            Rule(panel, 0.825f);
            play.mapBody = Label(panel, "Body", "", 34, Paper, 0.5f, 0.70f, 1400, 130);

            // the Treasure Map for this point of the adventure; it pops in each time the screen opens
            string[] after = { "beginner", "amateur", "professional", "legend" };
            play.mapSprites = new Sprite[after.Length];
            for (int i = 0; i < after.Length; i++)
                play.mapSprites[i] = LoadCharacter("map_route_" + after[i]);   // Characters/map/map_route_*.svg
            var map = Child(panel, "TreasureMap", 0.5f, 0.465f, 1132, 372);
            map.gameObject.AddComponent<CanvasGroup>();
            play.mapPicture = AddPicture(map, play.mapSprites[0]);
            map.gameObject.AddComponent<PopIn>();
            play.mapNodes = new Image[0];   // the old line of points is no longer built
            play.mapLabels = new Text[0];

            // the Coder on the map: a child of the map picture, so he moves in the map's own coordinates
            var walker = panel.gameObject.AddComponent<MapWalker>();
            walker.map = map;
            var mapCoder = NewRect(map, "Coder");
            mapCoder.anchorMin = mapCoder.anchorMax = new Vector2(0.5f, 0.5f);
            mapCoder.pivot = new Vector2(0.5f, 0f);          // his feet
            mapCoder.sizeDelta = new Vector2(76, 106);
            walker.coder = mapCoder;
            walker.coderImage = AddPicture(mapCoder, LoadCharacter("boy_happy"));
            walker.bubble = SpeechBubble(mapCoder, "Bubble", 0.5f, 1.85f, 580, 130, 0.5f, 0f, Gold, 24, out walker.bubbleText);
            mapCoder.gameObject.SetActive(false);
            play.mapWalker = walker;

            play.mapStats = Label(panel, "Stats", "", 30, Paper, 0.5f, 0.235f, 1500, 50);
            play.mapContinueButton = MakeButton(panel, "ContinueButton", "Follow the Map", 0.5f, 0.12f, 420, 84);
        }

        private static void BuildGameOver(QuestionUI play, Transform root)
        {
            var panel = Panel(root, "GameOverPanel");
            play.gameOverPanel = panel.gameObject;

            Label(panel, "Title", "The Cell Is Full", 80, Red, 0.5f, 0.66f, 1700, 130, FontStyle.Bold);
            Rule(panel, 0.575f);
            Label(panel, "Body", "Five Bugs fill her cell. She cannot be saved this time.\n" +
                  "All progress is lost. The adventure must begin again.", 36, Paper, 0.5f, 0.45f, 1400, 160)
                .lineSpacing = 1.25f;
            play.gameOverMenuButton = MakeButton(panel, "MenuButton", "Main Menu", 0.34f, 0.17f, 400, 84);
            play.retryButton = MakeButton(panel, "RetryButton", "Try Again", 0.66f, 0.17f, 400, 84);
            DecorateDefeat(panel);
        }

        /// <summary>
        /// A defeat screen: spider webs in the top-right and bottom-left corners, a grinning Byte Spider hanging
        /// on its thread from the top web, one sitting in the bottom web and one peeking in at the bottom right.
        /// </summary>
        private static void DecorateDefeat(RectTransform panel)
        {
            var webSprite = LoadCharacter("web");
            var evil = LoadCharacter("bug_evil");

            // the web picture spreads from its top-left corner: turned over for the other corners
            var topRight = Child(panel, "WebTopRight", 1f - 210f / 1920f, 1f - 210f / 1080f, 420, 420);
            topRight.localScale = new Vector3(-1f, 1f, 1f);
            AddPicture(topRight, webSprite);
            var bottomLeft = Child(panel, "WebBottomLeft", 210f / 1920f, 210f / 1080f, 420, 420);
            bottomLeft.localScale = new Vector3(1f, -1f, 1f);
            AddPicture(bottomLeft, webSprite);

            // a Byte Spider hanging from the top web
            var hanging = NewRect(panel, "HangingSpider");
            hanging.anchorMin = hanging.anchorMax = new Vector2(0.84f, 1f);
            hanging.pivot = new Vector2(0.5f, 1f);
            hanging.sizeDelta = new Vector2(170, 420);
            hanging.anchoredPosition = Vector2.zero;
            var thread = NewRect(hanging, "Thread");
            thread.anchorMin = thread.anchorMax = new Vector2(0.5f, 1f);
            thread.pivot = new Vector2(0.5f, 1f);
            thread.sizeDelta = new Vector2(3, 280);
            thread.anchoredPosition = Vector2.zero;
            var threadImage = thread.gameObject.AddComponent<Image>();
            threadImage.color = new Color(Paper.r, Paper.g, Paper.b, 0.55f);
            threadImage.raycastTarget = false;
            var spider = NewRect(hanging, "Spider");
            spider.anchorMin = spider.anchorMax = new Vector2(0.5f, 1f);
            spider.pivot = new Vector2(0.5f, 1f);
            spider.sizeDelta = new Vector2(170, 170);
            spider.anchoredPosition = new Vector2(0, -220);   // the top of its body meets the end of the thread
            AddPicture(spider, evil);
            var swing = hanging.gameObject.AddComponent<IdleMotion>();
            swing.bob = 0f;
            swing.sway = 5f;
            swing.speed = 1.2f;

            // one sitting in the bottom web, one peeking in at the bottom right
            PeekingSpider(panel, "WebSpider", 0.08f, 0.15f, 12f, 0.7f, evil);
            PeekingSpider(panel, "PeekingSpider", 0.93f, 0.12f, -18f, 2.2f, evil);
        }

        // ================================================================ final challenge and endings

        private static void BuildBoss(FinalUI final, Transform root)
        {
            var panel = Panel(root, "BossPanel");
            final.bossPanel = panel.gameObject;

            Label(panel, "Heading", "The Boss Bug", 64, Red, 0.5f, 0.875f, 1500, 110, FontStyle.Bold);
            Rule(panel, 0.805f);
            final.bossSubtitle = Label(panel, "Subtitle", "The Last Cipher", 40, Gold, 0.5f, 0.725f, 1500, 70, FontStyle.Bold);
            var body = Label(panel, "Body", GameText.BossBriefing, 32, Paper, 0.5f, 0.445f, 1400, 420);
            body.lineSpacing = 1.2f;
            final.bossButton = MakeButton(panel, "FaceButton", "Face the Boss Bug", 0.5f, 0.12f, 460, 84);
        }

        private static void BuildFinal(FinalUI final, Transform root)
        {
            const int MaxLines = 16;
            var panel = Panel(root, "FinalChallengePanel");
            final.finalPanel = panel.gameObject;

            // ---- top bar
            Label(panel, "Title", "Final Challenge", 28, Paper, 0.255f, 0.915f, 560, 50).alignment = TextAnchor.MiddleLeft;
            final.mistakesText = Label(panel, "Mistakes", "Wrong fixes   0 / 3", 34, Gold, 0.5f, 0.915f, 620, 60, FontStyle.Bold);
            Label(panel, "BugsLabel", "Bugs", 28, Paper, 0.765f, 0.915f, 120, 50).alignment = TextAnchor.MiddleRight;
            var finalBugIcon = LoadCharacter("bug_icon");
            final.bugDots = new Image[GameRules.MaxBugs];
            for (int i = 0; i < final.bugDots.Length; i++)
                final.bugDots[i] = SpiderIcon(panel, "Bug" + (i + 1), 0.825f + i * 0.03f, 0.915f, finalBugIcon);
            final.spiderIcons = finalBugIcon != null;

            // ---- left: the program, one clickable row per line
            Label(panel, "Instruction", "Click a line that you think is wrong.", 28, Color.white,
                  0.29f, 0.805f, 880, 50).alignment = TextAnchor.MiddleLeft;
            var box = Box(panel, "ProgramBox", 0.29f, 0.445f, 880, 630, new Color32(0x0C, 0x0F, 0x1D, 0xFF));
            final.lineButtons = new Button[MaxLines];
            final.lineNumbers = new Text[MaxLines];
            final.lineTexts = new Text[MaxLines];
            for (int i = 0; i < MaxLines; i++)
            {
                var row = NewRect(box, "Line" + (i + 1));
                row.anchorMin = new Vector2(0, 1);
                row.anchorMax = new Vector2(1, 1);
                row.pivot = new Vector2(0.5f, 1);
                row.anchoredPosition = new Vector2(0, -24 - i * 36);
                row.sizeDelta = new Vector2(-36, 34);

                var image = row.gameObject.AddComponent<Image>();
                image.sprite = roundFill;
                image.type = Image.Type.Sliced;
                image.color = FinalUI.LineColor;
                var button = row.gameObject.AddComponent<Button>();
                button.targetGraphic = image;
                ApplyButtonColors(button);

                var number = CodeLabel(row, "Number", 22, UIManager.Muted);
                number.rectTransform.anchorMin = new Vector2(0, 0);
                number.rectTransform.anchorMax = new Vector2(0, 1);
                number.rectTransform.pivot = new Vector2(0, 0.5f);
                number.rectTransform.anchoredPosition = new Vector2(8, 0);
                number.rectTransform.sizeDelta = new Vector2(40, 0);
                number.alignment = TextAnchor.MiddleRight;

                var code = CodeLabel(row, "Code", 23, FinalUI.CodeColor);
                code.rectTransform.anchorMin = new Vector2(0, 0);
                code.rectTransform.anchorMax = new Vector2(1, 1);
                code.rectTransform.offsetMin = new Vector2(68, 0);
                code.rectTransform.offsetMax = new Vector2(-10, 0);
                code.alignment = TextAnchor.MiddleLeft;

                final.lineButtons[i] = button;
                final.lineNumbers[i] = number;
                final.lineTexts[i] = code;
            }

            // ---- right: progress, the fixes for the selected line, feedback
            final.fixedText = Label(panel, "Fixed", "Errors fixed   0 / 4", 30, Paper, 0.75f, 0.805f, 730, 50);
            final.sideHint = Label(panel, "SideHint",
                "Select a line in the program.\nIts possible fixes will appear here.", 28, UIManager.Muted,
                0.75f, 0.52f, 700, 160);
            final.sideHint.lineSpacing = 1.25f;

            var group = NewRect(panel, "Fixes");
            group.anchorMin = Vector2.zero;
            group.anchorMax = Vector2.one;
            group.offsetMin = Vector2.zero;
            group.offsetMax = Vector2.zero;
            final.fixGroup = group.gameObject;
            final.fixTitle = Label(group, "Title", "Choose the fix for line 1", 30, Gold, 0.75f, 0.735f, 730, 50);
            float[] rows = { 0.645f, 0.540f, 0.435f, 0.330f };
            final.fixButtons = new Button[rows.Length];
            final.fixLabels = new Text[rows.Length];
            for (int i = 0; i < rows.Length; i++)
            {
                var button = MakeButton(group, "Fix" + (i + 1), "", 0.75f, rows[i], 730, 94);
                var label = button.GetComponentInChildren<Text>();
                label.font = codeFont;
                label.color = Color.white;
                label.alignment = TextAnchor.MiddleLeft;
                label.supportRichText = false;
                // code fixes stay on one line: best fit shrinks the text until the whole line fits
                label.horizontalOverflow = HorizontalWrapMode.Wrap;
                label.verticalOverflow = VerticalWrapMode.Truncate;
                label.resizeTextForBestFit = true;
                label.resizeTextMinSize = 14;
                label.resizeTextMaxSize = 24;
                Place(label.rectTransform, 0.5f, 0.5f, 680, 40);   // one line high
                final.fixButtons[i] = button;
                final.fixLabels[i] = label;
            }
            final.fixGroup.SetActive(false);

            final.feedbackText = Label(panel, "Feedback", "", 25, Paper, 0.75f, 0.195f, 730, 110);
            final.feedbackText.supportRichText = false;
            final.feedbackText.resizeTextForBestFit = true;
            final.feedbackText.resizeTextMinSize = 16;
            final.feedbackText.resizeTextMaxSize = 25;
            // the one free hint, under the program: the same place as the end button, which only appears when the
            // challenge is over (the bottom right belongs to the Overlord and his speech bubble)
            final.hintButton = MakeButton(panel, "HintButton", "Show Hint", 0.29f, 0.075f, 300, 66);
            final.hintLabel = final.hintButton.GetComponentInChildren<Text>();
            final.endButton = MakeButton(panel, "EndButton", "Continue", 0.29f, 0.075f, 340, 68);
            final.endLabel = final.endButton.GetComponentInChildren<Text>();
            final.endLabel.fontSize = 28;
            final.endButton.gameObject.SetActive(false);

            // the Overlord peeking in from the bottom-right corner (away from the Pause button), warning after each
            // mistake; his speech bubble is just to his left, pointing at him
            var watcher = panel.gameObject.AddComponent<BossWatcher>();
            var peeking = Child(panel, "Overlord", 0.94f, 0.045f, 240, 240);
            peeking.localRotation = Quaternion.Euler(0, 0, -12f);
            AddPicture(peeking, LoadCharacter("boss_evil"));
            watcher.overlord = peeking;
            watcher.bubble = SpeechBubble(panel, "OverlordBubble", 0.719f, 0.085f, 600, 110, 1f, 0.5f, Red, 24, out watcher.bubbleText);
            final.watcher = watcher;
        }

        /// <summary>
        /// The story screen (StoryUI): the Coder on the left, the Overlord on the right, a speech bubble above each,
        /// a black cover for the dark moments with the words spoken in the dark, and the Next button on top.
        /// </summary>
        private static StoryUI BuildStory(UIManager ui, Transform root)
        {
            var panel = Panel(root, "StoryPanel", false);   // no corner logo: the Coder's bubble uses that corner
            var story = panel.gameObject.AddComponent<StoryUI>();
            story.ui = ui;
            story.panel = panel.gameObject;
            story.coderNormal = LoadCharacter("boy");
            story.coderHappy = LoadCharacter("boy_happy");
            story.coderSerious = LoadCharacter("boy_serious");
            story.coderPanic = LoadCharacter("boy_panic");
            story.coderConfident = LoadCharacter("boy_confident");
            story.coderCry = LoadCharacter("boy_cry");
            story.overlordEvil = LoadCharacter("boss_evil");
            story.overlordHurt = LoadCharacter("boss_hurt");
            story.cellClosed = LoadCharacter("cell_gate");        // the cage drawn to fill the dungeon's gate
            story.cellOpen = LoadCharacter("cell_gate_open");

            // ---- the castle for the rescue: the Firewall Dungeon over the whole screen, behind the gold frame.
            // Her cell is a child of it, stretched over the gate (x 600 to 1320, y 120 to 880 of the 1920 x 1080
            // picture), so it stays in the gate on any screen shape.
            var castle = NewRect(panel, "Castle");
            castle.anchorMin = Vector2.zero;
            castle.anchorMax = Vector2.one;
            castle.offsetMin = Vector2.zero;
            castle.offsetMax = Vector2.zero;
            castle.SetSiblingIndex(0);
            story.castle = AddPicture(castle, LoadCharacter("castle_dungeon"));
            story.castle.preserveAspect = false;   // stretched with the screen, like the cell inside it
            var cell = NewRect(castle, "Cell");
            cell.anchorMin = new Vector2(600f / 1920f, 200f / 1080f);
            cell.anchorMax = new Vector2(1320f / 1920f, 960f / 1080f);
            cell.offsetMin = Vector2.zero;
            cell.offsetMax = Vector2.zero;
            story.cellPicture = AddPicture(cell, story.cellClosed);
            story.cellPicture.preserveAspect = false;
            castle.gameObject.SetActive(false);

            // ---- the Coder, standing on the left (pivot at his feet)
            var coder = Child(panel, "Coder", 0.2f, 0f, 470, 658);
            coder.pivot = new Vector2(0.5f, 0f);
            coder.anchoredPosition = new Vector2(0, 108);
            story.coder = coder;
            story.coderImage = AddPicture(coder, story.coderNormal);

            // ---- the Overlord, on the right
            var overlord = Child(panel, "Overlord", 0.74f, 0.42f, 600, 600);
            story.overlord = overlord;
            story.overlordImage = AddPicture(overlord, story.overlordEvil);

            // ---- the hug in the middle, the power ball, the heart, the passcode (at the side of the gate)
            story.hugPicture = AddPicture(Child(panel, "Hug", 0.5f, 0.42f, 680, 680), LoadCharacter("hug"));
            var ball = Child(panel, "PowerBall", 0.3f, 0.3f, 220, 220);
            AddPicture(ball, LoadCharacter("power_ball"));
            story.ball = ball;
            var heart = Child(panel, "Heart", 0.5f, 0.8f, 130, 130);
            AddPicture(heart, LoadCharacter("heart"));
            story.heart = heart;
            story.passcodeText = Label(panel, "Passcode", "", 64, Gold, 0.84f, 0.42f, 520, 100, FontStyle.Bold);
            story.passcodeText.font = codeFont;
            story.cellPicture.gameObject.SetActive(false);
            story.hugPicture.gameObject.SetActive(false);
            ball.gameObject.SetActive(false);
            heart.gameObject.SetActive(false);
            story.passcodeText.gameObject.SetActive(false);

            // ---- a speech bubble above each of them, pointing down at the speaker
            story.coderBubble = SpeechBubble(panel, "CoderBubble", 0.30f, 0.83f, 900, 170, 0.3f, 0f, Gold, 30, out story.coderText);
            story.overlordBubble = SpeechBubble(panel, "OverlordBubble", 0.70f, 0.83f, 900, 170, 0.65f, 0f, Red, 30, out story.overlordText);
            // the right-hand bubble is also used by the girl: its edges turn gold when she speaks
            story.overlordBubbleEdges = new[]
            {
                story.overlordBubble.transform.Find("Pointer/Border").GetComponent<Image>(),
                story.overlordBubble.transform.Find("Box/Border").GetComponent<Image>(),
            };
            // in the castle the bubbles sit in the top corners, beside her cage (the girl's is gold)
            story.castleCoderBubble = SpeechBubble(panel, "CastleCoderBubble", 0.17f, 0.80f, 540, 230, 0.5f, 0f, Gold, 30,
                                                   out story.castleCoderText);
            story.castleGirlBubble = SpeechBubble(panel, "CastleGirlBubble", 0.83f, 0.80f, 540, 230, 0.1f, 0f, Gold, 30,
                                                  out story.castleGirlText);
            story.castleCoderBubble.gameObject.SetActive(false);
            story.castleGirlBubble.gameObject.SetActive(false);

            // ---- a white flash over the screen when the power ball hits
            var flash = NewRect(panel, "Flash");
            flash.anchorMin = Vector2.zero;
            flash.anchorMax = Vector2.one;
            flash.offsetMin = Vector2.zero;
            flash.offsetMax = Vector2.zero;
            story.flash = flash.gameObject.AddComponent<Image>();
            story.flash.color = new Color(1, 1, 1, 0);
            story.flash.raycastTarget = false;

            // ---- the black cover, the words in the dark, and the button (in front of the cover)
            var cover = NewRect(panel, "Blackout");
            cover.anchorMin = Vector2.zero;
            cover.anchorMax = Vector2.one;
            cover.offsetMin = Vector2.zero;
            cover.offsetMax = Vector2.zero;
            story.blackout = cover.gameObject.AddComponent<Image>();
            story.blackout.color = new Color(0, 0, 0, 0);
            story.blackout.raycastTarget = false;
            story.darkText = Label(panel, "DarkText", "", 46, new Color32(0xE0, 0x6A, 0x78, 0xFF), 0.5f, 0.52f, 1400, 420);
            story.darkText.lineSpacing = 1.2f;
            story.darkText.supportRichText = false;
            story.nextButton = MakeButton(panel, "NextButton", "Next", 0.86f, 0.08f, 360, 84);
            story.nextLabel = story.nextButton.GetComponentInChildren<Text>();

            story.coder.gameObject.SetActive(false);
            story.overlord.gameObject.SetActive(false);
            story.coderBubble.gameObject.SetActive(false);
            story.overlordBubble.gameObject.SetActive(false);
            return story;
        }

        private static void BuildVictory(FinalUI final, Transform root)
        {
            var panel = Panel(root, "VictoryPanel");
            final.victoryPanel = panel.gameObject;

            Label(panel, "Title", "She Is Free", 88, Gold, 0.5f, 0.80f, 1700, 140, FontStyle.Bold);
            Rule(panel, 0.71f);
            Label(panel, "PasscodeLabel", "The passcode of the cell", 28, UIManager.Muted, 0.5f, 0.635f, 1000, 44);
            final.passcodeText = Label(panel, "Passcode", "HOPE-5040", 72, QuestionUI.Green, 0.5f, 0.555f, 1500, 110, FontStyle.Bold);
            Label(panel, "Story", GameText.VictoryStory, 32, Paper, 0.5f, 0.405f, 1500, 130).lineSpacing = 1.25f;
            final.victoryStats = Label(panel, "Stats", "", 28, Paper, 0.5f, 0.275f, 1600, 50);
            final.victoryMenuButton = MakeButton(panel, "MenuButton", "Main Menu", 0.34f, 0.13f, 400, 84);
            final.victoryRetryButton = MakeButton(panel, "RetryButton", "Try Again", 0.66f, 0.13f, 400, 84);
            panel.gameObject.AddComponent<CanvasGroup>();
            panel.gameObject.AddComponent<PopIn>();   // the victory screen pops out
        }

        private static void BuildBadEnding(FinalUI final, Transform root)
        {
            var panel = Panel(root, "BadEndingPanel");
            final.badPanel = panel.gameObject;

            Label(panel, "Title", "The Cipher Is Sealed", 80, Red, 0.5f, 0.66f, 1700, 130, FontStyle.Bold);
            Rule(panel, 0.575f);
            Label(panel, "Body", GameText.BadEndingStory, 36, Paper, 0.5f, 0.45f, 1500, 160).lineSpacing = 1.25f;
            final.badMenuButton = MakeButton(panel, "MenuButton", "Main Menu", 0.34f, 0.17f, 400, 84);
            final.badRetryButton = MakeButton(panel, "RetryButton", "Try Again", 0.66f, 0.17f, 400, 84);
            DecorateDefeat(panel);
        }

        private static void BuildPause(PauseUI pause, Transform root)
        {
            // ---- the Pause button, bottom-left, shown during an adventure
            pause.pauseButton = MakeButton(root, "PauseButton", "Pause", 0.075f, 0.065f, 190, 60);
            var buttonLabel = pause.pauseButton.GetComponentInChildren<Text>();
            buttonLabel.fontSize = 26;
            pause.pauseButton.gameObject.SetActive(false);

            // ---- the pop-up: a dark cover over the whole screen, with a box in the middle
            var cover = NewRect(root, "PausePopup");
            cover.anchorMin = Vector2.zero;
            cover.anchorMax = Vector2.one;
            cover.offsetMin = Vector2.zero;
            cover.offsetMax = Vector2.zero;
            var coverImage = cover.gameObject.AddComponent<Image>();
            coverImage.color = new Color(Night.r, Night.g, Night.b, 0.97f);   // hides the question behind it
            coverImage.raycastTarget = true;                                      // and blocks clicks on it
            pause.popup = cover.gameObject;

            var box = Box(cover, "Box", 0.5f, 0.5f, 980, 520, new Color32(0x16, 0x1B, 0x30, 0xFF));
            pause.popupTitle = Label(box, "Title", "Paused", 64, Gold, 0.5f, 0.80f, 900, 100, FontStyle.Bold);
            pause.popupBody = Label(box, "Body", "", 30, Paper, 0.5f, 0.50f, 860, 170);
            pause.popupBody.lineSpacing = 1.2f;
            pause.popupBody.supportRichText = false;
            pause.leftButton = MakeButton(box, "LeftButton", "Back to Menu", 0.28f, 0.17f, 380, 84);
            pause.leftLabel = pause.leftButton.GetComponentInChildren<Text>();
            pause.rightButton = MakeButton(box, "RightButton", "Resume", 0.72f, 0.17f, 380, 84);
            pause.rightLabel = pause.rightButton.GetComponentInChildren<Text>();

            // under the box: turn the sound on or off without leaving the pause screen
            pause.soundToggle = MakeSoundToggle(cover, 0.5f, 0.17f).gameObject;
            pause.popup.SetActive(false);
        }

        /// <summary>A "Sound: On / Off" button (see SoundToggle).</summary>
        private static SoundToggle MakeSoundToggle(Transform parent, float x, float y)
        {
            var button = MakeButton(parent, "SoundButton", "Sound: On", x, y, 250, 60);
            var toggle = button.gameObject.AddComponent<SoundToggle>();
            toggle.label = button.GetComponentInChildren<Text>();
            toggle.label.fontSize = 26;
            return toggle;
        }

        /// <summary>A line of code text that fills its parent.</summary>
        private static Text CodeLabel(Transform parent, string name, int size, Color color)
        {
            var rt = NewRect(parent, name);
            var text = rt.gameObject.AddComponent<Text>();
            text.font = codeFont;
            text.fontSize = size;
            text.color = color;
            text.horizontalOverflow = HorizontalWrapMode.Overflow;
            text.verticalOverflow = VerticalWrapMode.Overflow;
            text.supportRichText = false;
            text.raycastTarget = false;
            return text;
        }

        private static void ApplyButtonColors(Button button)
        {
            var colors = button.colors;
            colors.normalColor = new Color(0.82f, 0.82f, 0.82f, 1f);
            colors.highlightedColor = Color.white;
            colors.pressedColor = new Color(0.6f, 0.6f, 0.6f, 1f);
            colors.selectedColor = new Color(0.82f, 0.82f, 0.82f, 1f);
            colors.disabledColor = new Color(0.7f, 0.7f, 0.7f, 1f);
            colors.colorMultiplier = 1f;
            button.colors = colors;
        }

        /// <summary>A round dot (bug counter, map waypoint).</summary>
        private static Image Dot(Transform parent, string name, float x, float y, float size, Color color)
        {
            var image = Child(parent, name, x, y, size, size).gameObject.AddComponent<Image>();
            image.sprite = roundFill;
            image.type = Image.Type.Sliced;
            image.pixelsPerUnitMultiplier = 0.5f;   // bigger corners, so the square becomes a circle
            image.color = color;
            image.raycastTarget = false;
            return image;
        }

        /// <summary>A round-cornered box with a gold outline (used for the code).</summary>
        private static RectTransform Box(Transform parent, string name, float x, float y, float width, float height, Color color)
        {
            var rt = Child(parent, name, x, y, width, height);
            var image = rt.gameObject.AddComponent<Image>();
            image.sprite = roundFill;
            image.type = Image.Type.Sliced;
            image.color = color;
            image.raycastTarget = false;

            var border = NewRect(rt, "Border");
            border.anchorMin = Vector2.zero;
            border.anchorMax = Vector2.one;
            border.offsetMin = Vector2.zero;
            border.offsetMax = Vector2.zero;
            var borderImage = border.gameObject.AddComponent<Image>();
            borderImage.sprite = roundBorder;
            borderImage.type = Image.Type.Sliced;
            borderImage.color = new Color(Gold.r, Gold.g, Gold.b, 0.55f);
            borderImage.raycastTarget = false;
            return rt;
        }

        // ================================================================ building blocks

        /// <summary>A font from Assets/Fonts, or Unity's built-in font when the file is missing.</summary>
        private static Font LoadFont(string name)
        {
            var loaded = AssetDatabase.LoadAssetAtPath<Font>("Assets/Fonts/" + name + ".ttf");
            if (loaded != null) return loaded;
            Debug.LogWarning("[Eden] Font not found: Assets/Fonts/" + name + ".ttf. Using the built-in font.");
            return Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        }

        /// <summary>
        /// A round-cornered box image. It is "sliced" so the corners keep their shape
        /// when the box is stretched to any size.
        /// </summary>
        private static Sprite LoadRound(string path)
        {
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            if (importer == null)
            {
                Debug.LogWarning("[Eden] Image not found: " + path);
                return null;
            }
            var corners = new Vector4(30, 30, 30, 30);
            if (importer.textureType != TextureImporterType.Sprite || importer.spriteBorder != corners
                || importer.textureCompression != TextureImporterCompression.Uncompressed)
            {
                importer.textureType = TextureImporterType.Sprite;
                importer.spriteImportMode = SpriteImportMode.Single;
                importer.spriteBorder = corners;
                importer.alphaIsTransparency = true;
                importer.mipmapEnabled = false;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        /// <summary>
        /// A speech bubble: a rounded box with a small pointer on one side (tailX 0 = left edge, 1 = right edge;
        /// tailY 0 = bottom, 1 = top) and a text that fills it. It fades and grows in through its CanvasGroup.
        /// </summary>
        private static CanvasGroup SpeechBubble(Transform parent, string name, float x, float y, float width, float height,
                                                float tailX, float tailY, Color edge, int fontSize, out Text text)
        {
            var bubble = Child(parent, name, x, y, width, height);
            var group = bubble.gameObject.AddComponent<CanvasGroup>();
            group.blocksRaycasts = false;
            var bubbleColor = new Color32(0x1B, 0x20, 0x38, 0xFF);

            // the pointer: a turned square behind the box, so only its outer half shows
            var tail = Box(bubble, "Pointer", tailX, tailY, 56, 56, bubbleColor);
            tail.localRotation = Quaternion.Euler(0, 0, 45);
            var body = Box(bubble, "Box", 0.5f, 0.5f, width, height, bubbleColor);
            foreach (var border in new[] { tail, body })
                border.Find("Border").GetComponent<Image>().color = new Color(edge.r, edge.g, edge.b, 0.75f);

            text = Label(body, "Text", "", fontSize, Paper, 0.5f, 0.5f, width - 100, height - 60);
            text.alignment = TextAnchor.MiddleLeft;
            text.lineSpacing = 1.12f;
            text.supportRichText = false;
            text.resizeTextForBestFit = true;
            text.verticalOverflow = VerticalWrapMode.Truncate;   // best fit only shrinks text when it may not overflow
            text.resizeTextMinSize = 20;
            text.resizeTextMaxSize = fontSize;
            return group;
        }

        /// <summary>A character picture from Assets/Art/Characters (made by Characters/export_png.py).</summary>
        private static Sprite LoadCharacter(string name)
        {
            string path = "Assets/Art/Characters/" + name + ".png";
            AssetDatabase.ImportAsset(path);
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            if (importer == null)
            {
                Debug.LogWarning("[Eden] Character picture not found at " + path);
                return null;
            }
            if (importer.textureType != TextureImporterType.Sprite || importer.spriteImportMode != SpriteImportMode.Single
                || importer.textureCompression != TextureImporterCompression.Uncompressed)
            {
                importer.textureType = TextureImporterType.Sprite;
                importer.spriteImportMode = SpriteImportMode.Single;
                importer.alphaIsTransparency = true;
                importer.mipmapEnabled = false;
                importer.textureCompression = TextureImporterCompression.Uncompressed;   // keeps the clean flat colours
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        private static Sprite LoadLogo()
        {
            var importer = AssetImporter.GetAtPath(LogoPath) as TextureImporter;
            if (importer == null)
            {
                Debug.LogWarning("[Eden] Logo not found at " + LogoPath);
                return null;
            }
            if (importer.textureType != TextureImporterType.Sprite || importer.spriteImportMode != SpriteImportMode.Single
                || importer.textureCompression != TextureImporterCompression.Uncompressed)
            {
                importer.textureCompression = TextureImporterCompression.Uncompressed;   // keeps the thin gold lines clean
                importer.mipmapEnabled = false;
                importer.textureType = TextureImporterType.Sprite;
                importer.spriteImportMode = SpriteImportMode.Single;
                importer.alphaIsTransparency = true;
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Sprite>(LogoPath);
        }

        /// <summary>A full-screen panel with the night background and a thin gold frame.</summary>
        private static RectTransform Panel(Transform parent, string name, bool withCornerLogo = true)
        {
            var rt = NewRect(parent, name);
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;
            rt.gameObject.AddComponent<Image>().color = Night;

            var frame = NewRect(rt, "Frame");
            frame.anchorMin = Vector2.zero;
            frame.anchorMax = Vector2.one;
            frame.offsetMin = new Vector2(28, 28);
            frame.offsetMax = new Vector2(-28, -28);
            var frameImage = frame.gameObject.AddComponent<Image>();
            frameImage.sprite = roundBorder;
            frameImage.type = Image.Type.Sliced;
            frameImage.color = Gold;
            frameImage.raycastTarget = false;

            if (withCornerLogo && cornerLogo != null)
            {
                // small logo in the top-left corner of every screen except the main menu
                var corner = NewRect(rt, "CornerLogo");
                corner.anchorMin = corner.anchorMax = new Vector2(0, 1);
                corner.pivot = new Vector2(0, 1);
                corner.anchoredPosition = new Vector2(52, -52);
                corner.sizeDelta = new Vector2(120, 120);
                var image = corner.gameObject.AddComponent<Image>();
                image.sprite = cornerLogo;
                image.preserveAspect = true;
                image.raycastTarget = false;
            }
            return rt;
        }

        /// <summary>A thin gold line under a heading.</summary>
        private static void Rule(Transform parent, float y)
        {
            var image = Child(parent, "Rule", 0.5f, y, 900, 3).gameObject.AddComponent<Image>();
            image.color = Gold;
            image.raycastTarget = false;
        }

        private static Text Label(Transform parent, string name, string content, int size, Color color,
                                  float x, float y, float width, float height, FontStyle style = FontStyle.Normal)
        {
            var text = Child(parent, name, x, y, width, height).gameObject.AddComponent<Text>();
            // "Bold" means a title: it uses the title font, which is already bold
            text.font = style == FontStyle.Bold ? titleFont : font;
            text.text = content;
            text.fontSize = size;
            text.fontStyle = FontStyle.Normal;
            text.color = color;
            text.alignment = TextAnchor.MiddleCenter;
            text.horizontalOverflow = HorizontalWrapMode.Wrap;
            text.verticalOverflow = VerticalWrapMode.Overflow;
            text.raycastTarget = false;
            return text;
        }

        private static Button MakeButton(Transform parent, string name, string label, float x, float y, float width, float height)
        {
            var rt = Child(parent, name, x, y, width, height);
            var image = rt.gameObject.AddComponent<Image>();
            image.sprite = roundFill;
            image.type = Image.Type.Sliced;
            image.color = UIManager.ButtonColor;

            var border = NewRect(rt, "Border");
            border.anchorMin = Vector2.zero;
            border.anchorMax = Vector2.one;
            border.offsetMin = Vector2.zero;
            border.offsetMax = Vector2.zero;
            var borderImage = border.gameObject.AddComponent<Image>();
            borderImage.sprite = roundBorder;
            borderImage.type = Image.Type.Sliced;
            borderImage.color = Gold;
            borderImage.raycastTarget = false;

            var button = rt.gameObject.AddComponent<Button>();
            button.targetGraphic = image;
            var colors = button.colors;
            colors.normalColor = new Color(0.82f, 0.82f, 0.82f, 1f);
            colors.highlightedColor = Color.white;
            colors.pressedColor = new Color(0.6f, 0.6f, 0.6f, 1f);
            colors.selectedColor = new Color(0.82f, 0.82f, 0.82f, 1f);
            colors.disabledColor = new Color(0.7f, 0.7f, 0.7f, 1f);
            colors.colorMultiplier = 1f;
            button.colors = colors;

            Label(rt, "Label", label, 36, Gold, 0.5f, 0.5f, width - 20, height - 10).font = buttonFont;
            return button;
        }

        /// <summary>A child placed by its centre: x and y run from 0 (left / bottom) to 1 (right / top).</summary>
        private static RectTransform Child(Transform parent, string name, float x, float y, float width, float height)
        {
            var rt = NewRect(parent, name);
            Place(rt, x, y, width, height);
            return rt;
        }

        private static void Place(RectTransform rt, float x, float y, float width, float height)
        {
            rt.anchorMin = rt.anchorMax = new Vector2(x, y);
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.anchoredPosition = Vector2.zero;
            rt.sizeDelta = new Vector2(width, height);
        }

        private static RectTransform NewRect(Transform parent, string name)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = LayerMask.NameToLayer("UI");
            go.transform.SetParent(parent, false);
            return (RectTransform)go.transform;
        }

        // ================================================================ screenshots

        /// <summary>Builds the scene, then saves a picture of every screen (used to check the layout).</summary>
        public static void BuildAndCapture()
        {
            Build();

            string dir = "Screenshots";
            var args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == "-edenShots") dir = args[i + 1];
            Directory.CreateDirectory(dir);

            var ui = GameObject.Find("Canvas").GetComponent<UIManager>();
            var cam = Camera.main;
            var rt = new RenderTexture(1920, 1080, 24);
            var picture = new Texture2D(1920, 1080, TextureFormat.RGB24, false);
            cam.targetTexture = rt;

            Action<string> shot = name =>
            {
                Canvas.ForceUpdateCanvases();
                cam.Render();
                RenderTexture.active = rt;
                picture.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0);
                picture.Apply();
                File.WriteAllBytes(Path.Combine(dir, name + ".png"), picture.EncodeToPNG());
            };

            ui.Show(ui.mainMenuPanel); shot("01_MainMenu");
            ui.Show(ui.howToPlayPanel); shot("02_HowToPlay");
            string[] pages = { "03_Briefing_Story", "04_Briefing_Instructions", "05_Briefing_Warning" };
            for (int n = 0; n < pages.Length; n++)
            {
                ui.ShowBriefingPage(n);
                ui.Show(ui.briefingPanel);
                shot(pages[n]);
            }
            ui.Show(ui.languagePanel); shot("06_LanguageChoice");
            ui.Show(ui.levelIntroPanel); shot("07_LevelIntro");

            // the play screens, filled with real Python questions
            var play = ui.GetComponent<QuestionUI>();
            var session = new GameSession(QuestionLoader.Load(Language.Python));
            session.Start();
            while (!session.CurrentQuestion.HasCode) session.SubmitAnswer(session.CurrentQuestion.correctIndex);
            play.ShowWarning(session); shot("08_QuestionWarning");
            session.BeginQuestion();
            play.ShowQuestion(session); shot("09_Question_WithCode");
            var asked = session.CurrentQuestion;
            int wrong = (asked.correctIndex + 1) % asked.choices.Length;
            play.ShowResult(session.SubmitAnswer(wrong), wrong, session.Cell); shot("10_Result_Wrong");
            while (session.CurrentQuestion.HasCode) session.SubmitAnswer(session.CurrentQuestion.correctIndex);
            play.ShowQuestion(session); shot("11_Question_NoCode");
            asked = session.CurrentQuestion;
            play.ShowResult(session.SubmitAnswer(asked.correctIndex), asked.correctIndex, session.Cell); shot("12_Result_Correct");
            while (session.State == GameState.Playing) session.SubmitAnswer(session.CurrentQuestion.correctIndex);
            play.ShowMap(session); shot("13_Map");

            // the longest code in the file, with its hint open (Legend level)
            while (session.Level != Difficulty.Legend)
            {
                session.NextLevel();
                while (session.State == GameState.Playing && session.Level != Difficulty.Legend)
                    session.SubmitAnswer(session.CurrentQuestion.correctIndex);
            }
            while (session.QuestionNumber < session.QuestionsInLevel && session.CurrentQuestion.code.Length < 200)
                session.SubmitAnswer(session.CurrentQuestion.correctIndex);
            play.ShowWarning(session); shot("14_Warning_Legend");
            play.ShowQuestion(session);
            play.hintText.text = "Hint: " + session.UseHint();
            play.hintButton.interactable = false;
            shot("15_Question_Legend_Hint");

            play.ShowGameOver(); shot("16_GameOver");

            // the final challenge, played through with one of each kind of mistake
            while (session.State == GameState.Playing) session.SubmitAnswer(session.CurrentQuestion.correctIndex);
            session.StartFinalChallenge();
            var final = ui.GetComponent<FinalUI>();
            final.ShowBoss(session.Final); shot("17_BossBug");
            final.ShowFinal(session); shot("18_Final_Start");

            var data = QuestionLoader.Load(Language.Python).FinalChallengeData;
            int fineLine = 1;
            while (session.Final.GetError(fineLine) != null || string.IsNullOrWhiteSpace(session.Final.Lines[fineLine - 1])) fineLine++;
            final.ClickLine(fineLine); shot("19_Final_CorrectLineAccused");
            var first = data.errors[0];
            final.ClickLine(first.line); shot("20_Final_ChooseFix");
            final.ClickFix((first.correctFixIndex + 1) % first.fixChoices.Length); shot("21_Final_WrongFix");
            final.ClickFix(first.correctFixIndex); shot("22_Final_LineFixed");
            for (int n = 1; n < data.errors.Length; n++)
            {
                final.ClickLine(data.errors[n].line);
                final.ClickFix(data.errors[n].correctFixIndex);
            }
            shot("23_Final_Passcode");
            final.ShowVictory(session); shot("24_Victory");
            ui.Show(final.badPanel); shot("25_BadEnding");

            RenderTexture.active = null;
            cam.targetTexture = null;
            Debug.Log("[Eden] Screenshots saved to " + dir);
        }
    }
}
