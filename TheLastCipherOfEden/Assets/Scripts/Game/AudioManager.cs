using System;
using System.Collections.Generic;
using Eden.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.Game
{
    /// <summary>The sound effects. Each one is a WAV file in Assets/Resources/Sounds with this name.</summary>
    public enum Sfx
    {
        Click, Correct, Wrong, BugOut, Tick, ClockTick, ClockTock, TimeUp, LevelComplete, Boss, Victory, Defeat,
        // the story scenes and endings (played by StoryUI, QuestionUI and FinalUI)
        OverlordLaugh,   // the Overlord laughs while he talks to the Coder, and in the defeat scene
        OverlordGrowl,   // the power ball hits him: he is injured
        Laugh,           // the Coder and the girl laugh while they hug
        GirlCry,         // the girl cries on the defeat screens
        KeyBeep,         // one letter of the passcode typed on the cell's keypad
        AccessGranted,   // the whole passcode is in
        CellOpen,        // the cell opens
        EdenSaved,       // the victory fanfare when she is free
        DefeatScene,     // the start of the defeat scene: a deep bell tolls
        PowerBall,       // the Coder holds the white power ball: it charges up
        BallThrow,       // the power ball flies at the Overlord (a rising whoosh)
        BallHit,         // it hits him: the white flash (a crack, a boom and a ring)
        Step,            // one footstep of the Coder walking on the map
        Hop,             // his small hop when he reaches the next stop
        Tension,         // the Professional scene: the hardest part begins now
        HintUnlock,      // the Professional scene: from now on there is a hint for every question
        BattleWon,       // the Overlord is beaten: a lone horn at the end of a hard battle fought alone
        SpiderScurry     // a Byte Spider on the language screen is tapped: its little legs skitter away
    }

    /// <summary>
    /// Plays the sound effects and the music.
    ///
    /// It creates itself when the game starts (no object in the scene is needed) and loads the
    /// sounds from Assets/Resources/Sounds, which Tools/SoundMaker/make_sounds.py makes.
    ///
    ///   Effects  every button click, correct, wrong, a Bug driven out, level complete, the Boss Bug,
    ///            victory and defeat.
    ///   Story    the Overlord's laugh and growl, the hug's laughter, the girl crying, the passcode keypad,
    ///            the cell opening, the Eden saved fanfare, the defeat bell, the power ball charging, flying and hitting,
    ///            the Coder's footsteps and hop on the map, and the Professional scene (see the Sfx list).
    ///   Timer    a soft clock tick-tock every second while a question's timer runs, a louder tick
    ///            in the last 5 seconds, and an alarm when the time runs out.
    ///   Music    grows with the difficulty: music_main (menus, Beginner, Amateur), music_professional,
    ///            music_legend, then music_boss in the final challenge, and silence on the ending
    ///            screens. The music is quieter while the game is paused.
    ///   Sound    On or Off with the M key or a Sound button (SoundToggle). The choice is saved.
    /// </summary>
    public class AudioManager : MonoBehaviour
    {
        public static AudioManager Instance { get; private set; }

        private const string SoundPref = "Eden.SoundOn";
        private const float MusicVolume = 0.45f;
        private const float BossMusicVolume = 0.56f;   // the final Boss Bug is a little louder than the levels
        private const float PausedMusic = 0.3f;    // part of the music volume left while paused
        private const float FadeSpeed = 0.7f;      // volume per second when the music changes
        private const int UrgentSeconds = 5;       // the timer's last seconds get the louder tick

        private static bool soundOn = true;

        /// <summary>True when sound is on. Saved between plays.</summary>
        public static bool SoundOn { get { return soundOn; } }

        /// <summary>Raised when sound is turned on or off, so the Sound buttons can change their text.</summary>
        public static event Action SoundChanged;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void CreateOnStart()
        {
            if (Instance != null) return;
            var go = new GameObject("Audio");
            DontDestroyOnLoad(go);
            go.AddComponent<AudioManager>();
        }

        private readonly Dictionary<Sfx, AudioClip> effects = new Dictionary<Sfx, AudioClip>();
        private AudioSource effectSource;
        private AudioSource musicSource;
        private AudioClip mainMusic;
        private AudioClip professionalMusic;
        private AudioClip legendMusic;
        private AudioClip bossMusic;
        private int lastTickSecond = -1;

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }
            Instance = this;

            effectSource = gameObject.AddComponent<AudioSource>();
            effectSource.playOnAwake = false;
            musicSource = gameObject.AddComponent<AudioSource>();
            musicSource.playOnAwake = false;
            musicSource.loop = true;
            musicSource.volume = 0f;

            foreach (Sfx sfx in Enum.GetValues(typeof(Sfx)))
            {
                var clip = Load(FileName(sfx));
                if (clip != null) effects[sfx] = clip;
            }
            mainMusic = Load("music_main");
            professionalMusic = Load("music_professional");
            legendMusic = Load("music_legend");
            bossMusic = Load("music_boss");

            SetSound(PlayerPrefs.GetInt(SoundPref, 1) == 1, false);
        }

        private static AudioClip Load(string name)
        {
            var clip = Resources.Load<AudioClip>("Sounds/" + name);
            if (clip == null) Debug.LogWarning("[Eden] Sound not found: Resources/Sounds/" + name + ".wav");
            return clip;
        }

        /// <summary>Click -> click, BugOut -> bug_out, LevelComplete -> level_complete ...</summary>
        private static string FileName(Sfx sfx)
        {
            string name = sfx.ToString();
            var result = new System.Text.StringBuilder();
            for (int i = 0; i < name.Length; i++)
            {
                if (i > 0 && char.IsUpper(name[i])) result.Append('_');
                result.Append(char.ToLowerInvariant(name[i]));
            }
            return result.ToString();
        }

        private void Start()
        {
            // every button in the scene clicks, including the ones on hidden screens
            foreach (var button in FindObjectsByType<Button>(FindObjectsInactive.Include))
                button.onClick.AddListener(() => Play(Sfx.Click));

            var game = GameManager.Instance;
            if (game == null) return;
            game.QuestionReady += question => lastTickSecond = -1;
            game.TimerChanged += OnTimerChanged;
            game.AnswerResolved += OnAnswer;
            game.LevelCompleted += level => Play(Sfx.LevelComplete);
            game.FinalStarted += final => Play(Sfx.Boss);
        }

        private void OnTimerChanged(float secondsLeft)
        {
            // TimerChanged comes only while the timer runs, so there is no ticking while paused,
            // on a warning card or on a result
            int second = Mathf.CeilToInt(secondsLeft);
            if (second == lastTickSecond) return;
            if (lastTickSecond != -1 && second >= 1)
            {
                if (second <= UrgentSeconds) Play(Sfx.Tick);                    // the last seconds: louder and higher
                else Play(second % 2 == 0 ? Sfx.ClockTick : Sfx.ClockTock);     // a calm clock
            }
            lastTickSecond = second;
        }

        private static void OnAnswer(AnswerResult result)
        {
            if (result.GameOver) Play(Sfx.Defeat);
            else if (result.TimedOut) Play(Sfx.TimeUp);
            else if (result.BugRemoved) Play(Sfx.BugOut);
            else Play(result.IsCorrect ? Sfx.Correct : Sfx.Wrong);
        }

        // ------------------------------------------------------------ effects

        public static void Play(Sfx sfx)
        {
            if (Instance == null) return;
            AudioClip clip;
            if (!Instance.effects.TryGetValue(sfx, out clip)) return;
            Instance.effectSource.PlayOneShot(clip, Volume(sfx));
        }

        /// <summary>How loud each effect is. The clock is quiet so players can still think.</summary>
        private static float Volume(Sfx sfx)
        {
            switch (sfx)
            {
                case Sfx.Click: return 0.6f;
                case Sfx.ClockTick:
                case Sfx.ClockTock: return 0.45f;
                case Sfx.Tick: return 0.9f;
                case Sfx.KeyBeep: return 0.55f;
                case Sfx.Step: return 0.5f;
                case Sfx.Hop: return 0.7f;
                default: return 1.0f;
            }
        }

        // ------------------------------------------------------------ sound on / off

        public static void ToggleSound()
        {
            SetSound(!soundOn, true);
        }

        private static void SetSound(bool on, bool save)
        {
            soundOn = on;
            AudioListener.volume = on ? 1f : 0f;
            if (save)
            {
                PlayerPrefs.SetInt(SoundPref, on ? 1 : 0);
                PlayerPrefs.Save();
            }
            if (SoundChanged != null) SoundChanged();
        }

        // ------------------------------------------------------------ music

        private void Update()
        {
            if (Input.GetKeyDown(KeyCode.M)) ToggleSound();

            AudioClip wanted = WantedMusic();
            float target = 0f;
            if (wanted != null && musicSource.clip == wanted)
            {
                var game = GameManager.Instance;
                float full = wanted == bossMusic ? BossMusicVolume : MusicVolume;
                target = full * (game != null && game.IsPaused ? PausedMusic : 1f);
            }

            // a different piece is wanted: fade the old one out first, then start the new one
            if (musicSource.clip != wanted && musicSource.volume <= 0.001f)
            {
                musicSource.Stop();
                musicSource.clip = wanted;
                if (wanted != null) musicSource.Play();
            }
            musicSource.volume = Mathf.MoveTowards(musicSource.volume, target, FadeSpeed * Time.unscaledDeltaTime);
        }

        /// <summary>
        /// The music grows with the difficulty:
        ///   menus, Beginner, Amateur  music_main (calm)
        ///   Professional              music_professional (steadier, more serious)
        ///   Legend                    music_legend (faster, darker)
        ///   final Boss Bug            music_boss (drums, the most intense)
        ///   ending screens            none, so the ending sound stands out
        /// A level's music starts at its introduction; its map after the level still plays it.
        /// </summary>
        private AudioClip WantedMusic()
        {
            var game = GameManager.Instance;
            if (game == null || game.Session == null) return mainMusic;
            switch (game.Session.State)
            {
                case GameState.FinalChallenge: return bossMusic;
                case GameState.Victory:
                case GameState.BadEnding:
                case GameState.GameOver: return null;
                default: return LevelMusic(game.Session.Level);
            }
        }

        private AudioClip LevelMusic(Difficulty level)
        {
            switch (level)
            {
                case Difficulty.Professional: return professionalMusic != null ? professionalMusic : mainMusic;
                case Difficulty.Legend: return legendMusic != null ? legendMusic : mainMusic;
                default: return mainMusic;
            }
        }
    }
}
