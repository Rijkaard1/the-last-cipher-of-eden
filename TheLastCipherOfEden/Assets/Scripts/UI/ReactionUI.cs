using Eden.Core;
using Eden.Game;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// The characters react to answers on the question screen:
    ///
    ///   Wrong answer (or time up)  The grinning Byte Spider drops down on its web between the two columns,
    ///                               says "Boy... be careful." with one more formal line, sways, and climbs back up.
    ///   Three correct in a row      The Coder rises from the bottom-left corner with a happy face, praises the
    ///   (a Bug is driven out)       player in a speech bubble, and slides back down.
    ///
    /// Each reaction stays about three seconds; the next question, the map or game over hides it at once.
    /// The words are in GameText (SpiderWrong, SpiderTimeUp, SpiderLastWarning, SpiderGameOver, CoderPraise).
    /// It sits on the question panel, so it is shown and hidden with it. The fields are filled in by
    /// Eden > Build Main Scene.
    /// </summary>
    public class ReactionUI : MonoBehaviour
    {
        [Header("The Byte Spider (wrong answers)")]
        public RectTransform spider;         // the spider and its web thread, pivot at the top of the thread
        public CanvasGroup spiderBubble;
        public Text spiderText;

        [Header("The Coder (a Bug driven out)")]
        public RectTransform coder;          // pivot at his feet; he rises from below the screen
        public CanvasGroup coderBubble;
        public Text coderText;

        private const float EnterTime = 0.6f;
        private const float StayTime = 2.8f;
        private const float LeaveTime = 0.5f;
        private const float SpiderDrop = 700f;   // how far above its resting place the spider starts
        private const float CoderRise = 420f;    // how far below his resting place the Coder starts

        private enum Who { None, Spider, Coder }

        private Who who = Who.None;
        private float start;
        private Vector2 spiderHome;
        private Vector2 coderHome;

        private void Awake()
        {
            spiderHome = spider.anchoredPosition;
            coderHome = coder.anchoredPosition;
            HideAll();
        }

        private void Start()
        {
            var game = GameManager.Instance;
            if (game == null) return;
            game.AnswerResolved += OnAnswer;
            game.QuestionReady += question => HideAll();
            game.LevelCompleted += level => HideAll();
            game.GameEnded += state => HideAll();
        }

        private void OnAnswer(AnswerResult result)
        {
            if (result.BugAdded)
                Play(Who.Spider, SpiderLine(result));
            else if (result.BugRemoved)
                Play(Who.Coder, GameText.CoderPraise[Random.Range(0, GameText.CoderPraise.Length)]);
        }

        private static string SpiderLine(AnswerResult result)
        {
            if (result.GameOver) return GameText.SpiderGameOver;
            if (result.BugCount == GameRules.MaxBugs - 1) return GameText.SpiderLastWarning;
            if (result.TimedOut) return GameText.SpiderTimeUp;
            return GameText.SpiderWrong[Random.Range(0, GameText.SpiderWrong.Length)];
        }

        private void Play(Who next, string line)
        {
            HideAll();
            who = next;
            start = Time.unscaledTime;
            if (who == Who.Spider)
            {
                spiderText.text = line;
                spider.gameObject.SetActive(true);
                spiderBubble.gameObject.SetActive(true);
            }
            else
            {
                coderText.text = line;
                coder.gameObject.SetActive(true);
                coderBubble.gameObject.SetActive(true);
            }
            Animate(start);
        }

        public void HideAll()
        {
            who = Who.None;
            spider.gameObject.SetActive(false);
            spiderBubble.gameObject.SetActive(false);
            coder.gameObject.SetActive(false);
            coderBubble.gameObject.SetActive(false);
        }

        private void Update()
        {
            if (who != Who.None) Animate(Time.unscaledTime);
        }

        /// <summary>
        /// 0 to 1 while entering, 1 while staying, 1 to 0 while leaving; -1 when the reaction is over.
        /// </summary>
        private float Presence(float elapsed)
        {
            if (elapsed < EnterTime) return EaseOutBack(elapsed / EnterTime);
            if (elapsed < EnterTime + StayTime) return 1f;
            float leaving = (elapsed - EnterTime - StayTime) / LeaveTime;
            return leaving >= 1f ? -1f : 1f - leaving * leaving;
        }

        private void Animate(float now)
        {
            float elapsed = now - start;
            float presence = Presence(elapsed);
            if (presence < 0f)
            {
                HideAll();
                return;
            }

            // the speech bubble pops open once the character has arrived, and fades as it leaves
            float bubble = elapsed < EnterTime ? 0f
                         : Mathf.Clamp01((elapsed - EnterTime) / 0.25f) * Mathf.Clamp01(presence * 3f - 2f);
            float scale = 0.85f + 0.15f * Mathf.Clamp01(bubble);

            if (who == Who.Spider)
            {
                spider.anchoredPosition = spiderHome + new Vector2(0f, SpiderDrop * (1f - presence));
                float sway = elapsed < EnterTime ? 0f : 4f * Mathf.Sin((elapsed - EnterTime) * 2.2f);
                spider.localRotation = Quaternion.Euler(0f, 0f, sway);
                spiderBubble.alpha = bubble;
                spiderBubble.transform.localScale = new Vector3(scale, scale, 1f);
            }
            else
            {
                coder.anchoredPosition = coderHome - new Vector2(0f, CoderRise * (1f - presence));
                coder.localScale = new Vector3(1f, 1f + 0.012f * Mathf.Sin(now * 2.2f), 1f);   // breathing
                coderBubble.alpha = bubble;
                coderBubble.transform.localScale = new Vector3(scale, scale, 1f);
            }
        }

        /// <summary>Goes a little past the end and settles back: a soft bounce.</summary>
        private static float EaseOutBack(float t)
        {
            const float c1 = 1.70158f;
            const float c3 = c1 + 1f;
            float u = Mathf.Clamp01(t) - 1f;
            return 1f + c3 * u * u * u + c1 * u * u;
        }
    }
}
