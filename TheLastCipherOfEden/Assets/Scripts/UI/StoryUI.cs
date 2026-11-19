using System;
using Eden.Game;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// Plays a short story scene, one beat at a time; the Next button moves on, and the last beat's button
    /// ends the scene. The scenes (words in GameText) are at the bottom of this file:
    ///
    ///   Before the Professional level  The Coder, serious, explains the last two levels, then smiles about hints.
    ///   After the Legend level          The happy Coder, the darkness, the Overlord's conversation with the
    ///                                   panicking Coder, the shivering Coder asking for help, READY TO GO.
    ///   Victory (the battle)            The confident Coder holds a white power ball and throws it; the Overlord
    ///                                   is injured and gives up the passcode.
    ///   Victory (the rescue)            In the Firewall Dungeon, her cell in its gate; the Coder types the passcode;
    ///                                   the cell opens; they talk; they hug under a small red heart.
    ///   Defeat                          The Coder panics, then cries; the Overlord says she can never be saved.
    ///
    /// Sounds: the Overlord laughs as he talks to the Coder and in the defeat scene, and growls when the ball hits;
    /// the keypad beeps for each letter of the passcode; the cell opens with the Eden saved fanfare; the two laugh
    /// while they hug; a deep bell tolls when the defeat scene begins.
    ///
    /// Animations: blackouts, the Coder sliding in, breathing, shaking and shivering, the Overlord rising into
    /// view and hovering, the power ball glowing and flying with a white flash, the injured Overlord shaking,
    /// pictures fading in, the passcode typed letter by letter, the heart beating, speech bubbles popping open.
    /// It sits on the story panel. The fields are filled in by  Eden > Build Main Scene.
    /// </summary>
    public class StoryUI : MonoBehaviour
    {
        public enum Face { Hidden, Normal, Happy, Serious, Panic, Confident, Cry }
        public enum Speaker { Coder, Overlord, Girl }
        public enum Picture { None, Cell, CellOpen, Hug }
        public enum Ball { None, Hold, Throw }

        /// <summary>One moment of a scene.</summary>
        public class Beat
        {
            public string text = "";                 // empty: nobody speaks (no bubble)
            public Speaker speaker = Speaker.Coder;
            public Face coder = Face.Normal;         // Hidden: the Coder is not on screen
            public bool overlord;                    // the Overlord is on screen
            public bool overlordHurt;                // ... injured (dizzy eyes, broken crown)
            public bool dark;                        // the screen is black; the Overlord's voice speaks in the dark
            public bool shiver;                      // the Coder shakes hard (he is terrified)
            public Picture picture = Picture.None;   // her cell (closed or open) on the right, or the hug in the middle
            public Ball ball = Ball.None;            // the white power ball: in his hand, or thrown at the Overlord
            public bool typePasscode;                // the passcode appears letter by letter
            public bool heart;                       // a small red heart beats above the hug
            public bool castle;                      // the Firewall Dungeon behind them (the rescue), her cell in its gate
            public Cue[] sounds;                     // sounds played during this beat (each after its delay)
        }

        /// <summary>A sound played a number of seconds after its beat begins.</summary>
        public struct Cue
        {
            public Sfx sfx;
            public float at;
            public Cue(Sfx sfx, float at = 0f) { this.sfx = sfx; this.at = at; }
        }

        public UIManager ui;

        [Header("Screen")]
        public GameObject panel;
        public Image blackout;                       // a black cover over everything except the dark text and the button
        public Text darkText;                        // what the Overlord says in the dark
        public Button nextButton;
        public Text nextLabel;

        [Header("The Coder")]
        public RectTransform coder;
        public Image coderImage;
        public Sprite coderNormal;
        public Sprite coderHappy;
        public Sprite coderSerious;
        public Sprite coderPanic;
        public Sprite coderConfident;
        public Sprite coderCry;
        public CanvasGroup coderBubble;
        public Text coderText;

        [Header("The Overlord (his bubble is also used by the girl)")]
        public RectTransform overlord;
        public Image overlordImage;
        public Sprite overlordEvil;
        public Sprite overlordHurt;
        public CanvasGroup overlordBubble;
        public Text overlordText;
        public Image[] overlordBubbleEdges;          // red for the Overlord, gold for the girl

        [Header("Pictures, the power ball, the passcode and the heart")]
        public Image cellPicture;                    // on the right, where the Overlord stands
        public Sprite cellClosed;
        public Sprite cellOpen;
        public Image hugPicture;                     // in the middle
        public RectTransform ball;
        public Image flash;                          // a white flash over the screen when the ball hits
        public Text passcodeText;
        public RectTransform heart;

        [Header("The castle (the rescue): the Firewall Dungeon; her cell is a child of it, in its gate")]
        public Image castle;                         // null in an older scene: then there is no background
        public CanvasGroup castleCoderBubble;        // in the castle the bubbles sit in the top corners,
        public Text castleCoderText;                 // so they do not cover the top of her cage
        public CanvasGroup castleGirlBubble;
        public Text castleGirlText;

        // where the power ball sits in the Coder's hand (from his feet, in his own size: 470 x 658)
        private static readonly Vector3 HandPoint = new Vector3(78f, 242f, 0f);
        private const float ThrowTime = 0.55f;

        private static readonly Color RedEdge = new Color32(0xD1, 0x49, 0x5B, 0xBF);
        private static readonly Color GoldEdge = new Color32(0xC9, 0xA2, 0x4B, 0xBF);

        private Beat[] beats;
        private int index;
        private string lastButton;
        private Action onDone;
        private string passcode = "";
        private float beatStart;
        private float coderShown = -10f;
        private float overlordShown = -10f;
        private float pictureShown = -10f;
        private bool coderVisible;
        private bool overlordVisible;
        private Picture pictureVisible = Picture.None;
        private Vector2 coderHome;
        private Vector2 overlordHome;
        private bool homesSaved;
        private float castleShown = -10f;
        private bool castleVisible;
        private CanvasGroup activeCoderBubble;       // the Coder's bubble in use (the normal one or the castle one)
        private CanvasGroup activeRightBubble;       // the Overlord's or the girl's bubble in use
        private int soundsPlayed;                    // how many of this beat's sounds have played
        private int lettersTyped;                    // the passcode letters already beeped
        private bool passcodeDone;

        private void Awake()
        {
            nextButton.onClick.AddListener(Next);
            SaveHomes();
        }

        private void SaveHomes()
        {
            if (homesSaved) return;
            coderHome = coder.anchoredPosition;
            overlordHome = overlord.anchoredPosition;
            homesSaved = true;
        }

        /// <summary>
        /// Plays a scene. lastButtonText is the text of the button on the last beat; done runs after it.
        /// passcodeToType is what a typePasscode beat shows.
        /// </summary>
        public void Play(Beat[] scene, string lastButtonText, Action done, string passcodeToType = "")
        {
            SaveHomes();
            beats = scene;
            lastButton = lastButtonText;
            onDone = done;
            passcode = passcodeToType ?? "";
            index = -1;
            coderVisible = false;
            overlordVisible = false;
            pictureVisible = Picture.None;
            castleVisible = false;
            blackout.color = new Color(0f, 0f, 0f, scene.Length > 0 && scene[0].dark ? 1f : 0f);
            flash.color = new Color(1f, 1f, 1f, 0f);
            ui.Show(panel);
            Next();
        }

        private void Next()
        {
            if (beats == null) return;
            index++;
            if (index >= beats.Length)
            {
                var done = onDone;
                beats = null;
                onDone = null;
                if (done != null) done();
                return;
            }

            var beat = beats[index];
            float now = Time.unscaledTime;
            beatStart = now;

            bool showCoder = beat.coder != Face.Hidden && !beat.dark;
            if (showCoder && !coderVisible) coderShown = now;
            coderVisible = showCoder;
            if (showCoder) coderImage.sprite = FaceSprite(beat.coder);

            bool showOverlord = beat.overlord && !beat.dark;
            if (showOverlord && !overlordVisible) overlordShown = now;
            overlordVisible = showOverlord;
            // a thrown ball hurts him only when it arrives; otherwise his face is set at once
            overlordImage.sprite = beat.overlordHurt && beat.ball != Ball.Throw ? overlordHurt : overlordEvil;

            // the castle fades in behind them; her cell is a child of it, standing in its gate
            bool inCastle = beat.castle && !beat.dark && castle != null;
            if (castle != null)
            {
                if (inCastle && !castleVisible) castleShown = now;
                castleVisible = inCastle;
                castle.gameObject.SetActive(inCastle);
            }

            Picture picture = beat.dark ? Picture.None : beat.picture;
            if (picture != pictureVisible) pictureShown = now;
            pictureVisible = picture;
            cellPicture.gameObject.SetActive(picture == Picture.Cell || picture == Picture.CellOpen);
            if (picture == Picture.Cell) cellPicture.sprite = cellClosed;
            if (picture == Picture.CellOpen) cellPicture.sprite = cellOpen;
            hugPicture.gameObject.SetActive(picture == Picture.Hug);

            darkText.text = beat.dark ? beat.text : "";
            bool speaks = !beat.dark && !string.IsNullOrEmpty(beat.text);
            bool coderSpeaks = speaks && beat.speaker == Speaker.Coder;
            bool rightSpeaks = speaks && beat.speaker != Speaker.Coder;
            bool cornerBubbles = inCastle && castleCoderBubble != null && castleGirlBubble != null;
            activeCoderBubble = cornerBubbles ? castleCoderBubble : coderBubble;
            activeRightBubble = cornerBubbles ? castleGirlBubble : overlordBubble;
            foreach (var b in new[] { coderBubble, overlordBubble, castleCoderBubble, castleGirlBubble })
                if (b != null) b.gameObject.SetActive(false);
            activeCoderBubble.gameObject.SetActive(coderSpeaks);
            activeRightBubble.gameObject.SetActive(rightSpeaks);
            if (coderSpeaks) (cornerBubbles ? castleCoderText : coderText).text = beat.text;
            if (rightSpeaks && cornerBubbles) castleGirlText.text = beat.text;   // only the girl speaks in the castle (gold)
            else if (rightSpeaks)
            {
                overlordText.text = beat.text;
                foreach (var edge in overlordBubbleEdges)
                    if (edge != null) edge.color = beat.speaker == Speaker.Girl ? GoldEdge : RedEdge;
            }

            ball.gameObject.SetActive(beat.ball != Ball.None);
            passcodeText.gameObject.SetActive(beat.typePasscode);
            heart.gameObject.SetActive(beat.heart);

            nextLabel.text = index == beats.Length - 1 ? lastButton : "Next";
            soundsPlayed = 0;      // a sound still waiting from the last beat is dropped
            lettersTyped = 0;
            passcodeDone = false;
            Animate(now);
        }

        private Sprite FaceSprite(Face face)
        {
            switch (face)
            {
                case Face.Happy: return coderHappy;
                case Face.Serious: return coderSerious;
                case Face.Panic: return coderPanic;
                case Face.Confident: return coderConfident;
                case Face.Cry: return coderCry;
                default: return coderNormal;
            }
        }

        private void Update()
        {
            if (beats != null) Animate(Time.unscaledTime);
        }

        private void Animate(float now)
        {
            var beat = beats[Mathf.Clamp(index, 0, beats.Length - 1)];
            float t = now - beatStart;

            // ---- this beat's sounds, each at its time (listed in time order)
            while (beat.sounds != null && soundsPlayed < beat.sounds.Length && t >= beat.sounds[soundsPlayed].at)
                AudioManager.Play(beat.sounds[soundsPlayed++].sfx);

            // ---- the black screen fades in and out; the words in the dark appear once it is black
            float a = Mathf.MoveTowards(blackout.color.a, beat.dark ? 1f : 0f, Time.unscaledDeltaTime * 1.6f);
            blackout.color = new Color(0f, 0f, 0f, a);
            darkText.color = new Color(darkText.color.r, darkText.color.g, darkText.color.b,
                                       beat.dark ? Mathf.Clamp01((a - 0.85f) * 6f) * Mathf.Clamp01(t / 0.6f) : 0f);

            // ---- the Coder: slides in, breathes, shakes when he panics, shivers when he is terrified
            coder.gameObject.SetActive(coderVisible);
            if (coderVisible)
            {
                float slide = Ease(Mathf.Clamp01((now - coderShown) / 0.45f));
                Vector2 shake = Vector2.zero;
                if (beat.shiver) shake = new Vector2(UnityEngine.Random.Range(-7f, 7f), UnityEngine.Random.Range(-3f, 3f));
                else if (beat.coder == Face.Panic) shake = new Vector2(UnityEngine.Random.Range(-2.5f, 2.5f), 0f);
                else if (beat.coder == Face.Cry) shake = new Vector2(0f, 2.5f * Mathf.Sin(now * 9f));   // sobbing
                coder.anchoredPosition = coderHome + new Vector2(-380f * (1f - slide), 0f) + shake;
                coderImage.color = new Color(1f, 1f, 1f, slide);
                coder.localScale = new Vector3(1f, 1f + 0.012f * Mathf.Sin(now * 2.2f), 1f);
            }

            // ---- the power ball: glowing in his hand, or flying at the Overlord with a white flash
            float hit = -1f;   // seconds since the ball hit (when it was thrown)
            if (beat.ball != Ball.None && coderVisible)
            {
                Vector3 hand = coder.TransformPoint(HandPoint);
                if (beat.ball == Ball.Hold)
                {
                    ball.position = hand;
                    float glow = 1f + 0.08f * Mathf.Sin(now * 6f);
                    ball.localScale = new Vector3(glow, glow, 1f);
                    ball.localRotation = Quaternion.Euler(0f, 0f, now * 40f);
                }
                else
                {
                    float u = Mathf.Clamp01(t / ThrowTime);
                    Vector3 target = overlord.position;
                    Vector3 arc = (target - hand).magnitude * 0.22f * Mathf.Sin(u * Mathf.PI) * Vector3.up;
                    ball.position = Vector3.Lerp(hand, target, u) + arc;
                    float grow = 1f + 0.6f * u;
                    ball.localScale = new Vector3(grow, grow, 1f);
                    ball.gameObject.SetActive(u < 1f);
                    if (u >= 1f) hit = t - ThrowTime;
                }
            }
            flash.color = new Color(1f, 1f, 1f, hit < 0f ? 0f : Mathf.Clamp01(0.85f - hit * 1.8f));

            // ---- the Overlord: rises into view and hovers; injured, he shakes when the ball hits
            overlord.gameObject.SetActive(overlordVisible);
            if (overlordVisible)
            {
                if (beat.ball == Ball.Throw && hit >= 0f) overlordImage.sprite = overlordHurt;
                float rise = Ease(Mathf.Clamp01((now - overlordShown) / 0.8f));
                Vector2 pos = overlordHome + new Vector2(0f, -260f * (1f - rise) + 10f * Mathf.Sin(now * 1.4f));
                if (hit >= 0f && hit < 0.8f) pos += new Vector2(UnityEngine.Random.Range(-14f, 14f), UnityEngine.Random.Range(-6f, 6f));
                overlord.anchoredPosition = pos;
                float s = 0.8f + 0.2f * rise;
                overlord.localScale = new Vector3(s, s, 1f);
                overlord.localRotation = Quaternion.Euler(0f, 0f, beat.overlordHurt && (beat.ball != Ball.Throw || hit >= 0f) ? -8f : 0f);
                overlordImage.color = new Color(1f, 1f, 1f, rise);
            }

            // ---- pictures fade and grow in
            float show = Ease(Mathf.Clamp01((now - pictureShown) / 0.5f));
            if (castleVisible)
            {
                // the castle fades in; her cell, fitted to its gate, fades in with it and never changes size
                float c = Ease(Mathf.Clamp01((now - castleShown) / 0.6f));
                castle.color = new Color(1f, 1f, 1f, c);
                cellPicture.color = new Color(1f, 1f, 1f, c);
                cellPicture.transform.localScale = Vector3.one;
            }
            else if (cellPicture.gameObject.activeSelf)
            {
                cellPicture.color = new Color(1f, 1f, 1f, show);
                float cs = 0.92f + 0.08f * show;
                cellPicture.transform.localScale = new Vector3(cs, cs, 1f);
            }
            if (hugPicture.gameObject.activeSelf)
            {
                hugPicture.color = new Color(1f, 1f, 1f, show);
                float hs = 0.9f + 0.1f * show;
                hugPicture.transform.localScale = new Vector3(hs, hs, 1f);
            }

            // ---- the passcode, typed letter by letter
            if (passcodeText.gameObject.activeSelf)
            {
                int letters = Mathf.Clamp(Mathf.FloorToInt((t - 0.4f) / 0.16f), 0, passcode.Length);
                passcodeText.text = passcode.Substring(0, letters) + (letters < passcode.Length && Mathf.Sin(now * 12f) > 0f ? "_" : "");

                // a keypad beep for each letter, then the lock accepts the passcode
                if (letters > lettersTyped)
                {
                    lettersTyped = letters;
                    AudioManager.Play(Sfx.KeyBeep);
                }
                if (!passcodeDone && passcode.Length > 0 && letters == passcode.Length && t >= 0.4f + 0.16f * (passcode.Length + 1.5f))
                {
                    passcodeDone = true;
                    AudioManager.Play(Sfx.AccessGranted);
                }
            }

            // ---- the heart pops up, then beats
            if (heart.gameObject.activeSelf)
            {
                float popIn = Mathf.Clamp01((t - 0.6f) / 0.35f);
                float beatScale = popIn * (1f + 0.12f * Mathf.Max(0f, Mathf.Sin(now * 7f)));
                heart.localScale = new Vector3(beatScale, beatScale, 1f);
            }

            // ---- the speech bubble of whoever speaks pops open
            CanvasGroup bubble = activeCoderBubble != null && activeCoderBubble.gameObject.activeSelf ? activeCoderBubble
                               : (activeRightBubble != null && activeRightBubble.gameObject.activeSelf ? activeRightBubble : null);
            if (bubble != null)
            {
                float arrived = bubble == activeCoderBubble ? coderShown : Mathf.Max(overlordShown, pictureShown);
                float popStart = Mathf.Max(beatStart + (beat.ball == Ball.Throw ? ThrowTime + 0.3f : 0f), arrived + 0.35f);
                float pop = Mathf.Clamp01((now - popStart) / 0.25f);
                bubble.alpha = pop;
                float bs = 0.85f + 0.15f * pop;
                bubble.transform.localScale = new Vector3(bs, bs, 1f);
            }
        }

        private static float Ease(float t)
        {
            return 1f - Mathf.Pow(1f - t, 3f);
        }

        // ================================================================ the scenes

        /// <summary>The Overlord's laugh, a moment after the beat begins.</summary>
        private static Cue[] OverlordLaugh(float at) { return new[] { new Cue(Sfx.OverlordLaugh, at) }; }

        /// <summary>Before the Professional level.</summary>
        public static Beat[] ProfessionalScene()
        {
            string[] lines = GameText.ProfessionalScene();
            return new[]
            {
                // "the hardest part of the adventure begins now": a low, uneasy sting
                new Beat { text = lines[0], coder = Face.Serious, sounds = new[] { new Cue(Sfx.Tension, 0.2f) } },
                new Beat { text = lines[1], coder = Face.Serious },
                // he smiles: hints from now on, with a bright chime of good news
                new Beat { text = lines[2], coder = Face.Normal, sounds = new[] { new Cue(Sfx.HintUnlock, 0.3f) } },
            };
        }

        /// <summary>After the Legend level, before the final program.</summary>
        public static Beat[] BossScene()
        {
            string[] t = GameText.BossScene;
            return new[]
            {
                new Beat { text = t[0], coder = Face.Happy },
                new Beat { text = t[1], dark = true, speaker = Speaker.Overlord },
                new Beat { text = t[2], dark = true, speaker = Speaker.Overlord, sounds = OverlordLaugh(0.9f) },   // "How very naive."
                new Beat { text = t[3], coder = Face.Panic, overlord = true, speaker = Speaker.Overlord },
                new Beat { text = t[4], coder = Face.Panic, overlord = true },
                new Beat { text = t[5], coder = Face.Panic, overlord = true, speaker = Speaker.Overlord, sounds = OverlordLaugh(0.6f) },
                new Beat { text = t[6], coder = Face.Panic, overlord = true },
                new Beat { text = t[7], coder = Face.Panic, overlord = true, speaker = Speaker.Overlord, sounds = OverlordLaugh(0.6f) },
                new Beat { text = t[8], coder = Face.Panic, overlord = true, shiver = true },
                new Beat { text = t[9], dark = true, speaker = Speaker.Overlord },
                new Beat { text = t[10], dark = true, speaker = Speaker.Overlord },
                new Beat { text = t[11], dark = true, speaker = Speaker.Overlord },
            };
        }

        /// <summary>Victory, part 1: the power ball, the injured Overlord, the passcode.</summary>
        public static Beat[] VictoryBattle(string passcode)
        {
            string[] t = GameText.VictoryBattle(passcode);
            return new[]
            {
                new Beat { text = t[0], coder = Face.Confident, overlord = true, ball = Ball.Hold,
                           sounds = new[] { new Cue(Sfx.PowerBall, 0.2f) } },   // the ball charges in his hand
                new Beat { text = t[1], coder = Face.Confident, overlord = true, overlordHurt = true, ball = Ball.Throw,
                           speaker = Speaker.Overlord,
                           // the ball flies (whoosh), hits him with the white flash, and he growls
                           sounds = new[] { new Cue(Sfx.BallThrow), new Cue(Sfx.BallHit, ThrowTime),
                                            new Cue(Sfx.OverlordGrowl, ThrowTime + 0.15f) } },
                // beaten, the Overlord gives up the passcode: the lone horn of the battle's end begins
                new Beat { text = t[2], coder = Face.Confident, overlord = true, overlordHurt = true, speaker = Speaker.Overlord,
                           sounds = new[] { new Cue(Sfx.BattleWon, 0.3f) } },
                new Beat { text = t[3], coder = Face.Happy, overlord = true, overlordHurt = true },
            };
        }

        /// <summary>Victory, part 2 (after the walk on the map): her cell, the passcode, the hug.</summary>
        public static Beat[] VictoryRescue(string passcode)
        {
            string[] t = GameText.VictoryRescue(passcode);
            return new[]
            {
                new Beat { castle = true, text = t[0], coder = Face.Happy, picture = Picture.Cell },
                new Beat { castle = true, text = t[1], coder = Face.Confident, picture = Picture.Cell, typePasscode = true },
                new Beat { castle = true, text = t[2], coder = Face.Happy, picture = Picture.CellOpen, speaker = Speaker.Girl,
                           sounds = new[] { new Cue(Sfx.CellOpen), new Cue(Sfx.EdenSaved, 0.5f) } },   // she is free
                new Beat { castle = true, text = t[3], coder = Face.Happy, picture = Picture.CellOpen },
                new Beat { castle = true, coder = Face.Hidden, picture = Picture.Hug, heart = true, sounds = new[] { new Cue(Sfx.Laugh, 0.5f) } },
            };
        }

        /// <summary>Defeat: the Coder panics and cries; the Overlord says she can never be saved.</summary>
        public static Beat[] DefeatScene(bool cipherSealed)
        {
            string[] t = GameText.DefeatScene(cipherSealed);
            return new[]
            {
                new Beat { text = t[0], coder = Face.Panic, shiver = true, sounds = new[] { new Cue(Sfx.DefeatScene) } },
                new Beat { text = t[1], coder = Face.Cry },
                new Beat { text = t[2], coder = Face.Cry, overlord = true, speaker = Speaker.Overlord, sounds = OverlordLaugh(0.9f) },
            };
        }
    }
}
