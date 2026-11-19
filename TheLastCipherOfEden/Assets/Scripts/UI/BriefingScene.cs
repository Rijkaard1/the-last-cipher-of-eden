using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// The characters on the three briefing pages (story, how it works, warning).
    ///
    ///   Page 1  The Coder, sad, tells the story in a speech bubble.
    ///   Page 2  The Coder, with his normal face, explains how the adventure works.
    ///   Page 3  The Coder, worried, gives the warning, and the Byte Spider drops down on its thread
    ///           to explain how mistakes bring Bugs into her cell and lead to game over.
    ///
    /// Animations: the Coder slides in when the briefing opens, every speech bubble pops open,
    /// the Byte Spider drops in with a little bounce and then sways on its thread, and both characters
    /// breathe gently while you read.
    ///
    /// It sits on the briefing panel. The fields are filled in by  Eden > Build Main Scene.
    /// UIManager calls ShowPage() when the page changes.
    /// </summary>
    public class BriefingScene : MonoBehaviour
    {
        [Header("The Coder")]
        public RectTransform coder;
        public Image coderImage;
        public Sprite coderNormal;
        public Sprite coderSad;
        public Sprite coderWorried;

        [Header("Speech bubbles")]
        public CanvasGroup storyBubble;      // pages 1 and 2: the big bubble (holds UIManager.briefingBody)
        public CanvasGroup warningBubble;    // page 3: the Coder's smaller bubble
        public Text warningText;
        public CanvasGroup spiderBubble;     // page 3: the Byte Spider's bubble
        public Text spiderText;

        [Header("The Byte Spider (page 3)")]
        public RectTransform spider;         // the spider and its thread, pivot at the top of the thread

        private const float SlideTime = 0.45f;
        private const float PopTime = 0.25f;
        private const float DropTime = 0.75f;

        private Vector2 coderHome;
        private Vector2 spiderHome;
        private bool homesSaved;
        private float coderStart = -10f;     // time the Coder's slide started
        private float spiderStart = -10f;    // time the spider's drop started
        private CanvasGroup popping;         // the bubble that is popping open
        private CanvasGroup poppingSecond;
        private float popStart = -10f;

        private void SaveHomes()
        {
            if (homesSaved) return;
            coderHome = coder.anchoredPosition;
            spiderHome = spider.anchoredPosition;
            homesSaved = true;
        }

        /// <summary>The briefing has just opened: the Coder slides in, then his bubble pops open.</summary>
        private void OnEnable()
        {
            SaveHomes();
            float now = Time.unscaledTime;
            coderStart = now;
            popStart = now + SlideTime * 0.6f;
            spiderStart = now + 0.2f;
            Apply(now);
        }

        /// <summary>Called by UIManager with the page index: 0 story, 1 how it works, 2 warning.</summary>
        public void ShowPage(int page)
        {
            SaveHomes();
            coderImage.sprite = page == 0 ? coderSad : (page == 1 ? coderNormal : coderWorried);

            bool warning = page == 2;
            storyBubble.gameObject.SetActive(!warning);
            warningBubble.gameObject.SetActive(warning);
            spiderBubble.gameObject.SetActive(warning);
            spider.gameObject.SetActive(warning);
            if (warning)
            {
                warningText.text = GameText.WarningCoder;
                spiderText.text = GameText.WarningSpider;
            }

            popping = warning ? warningBubble : storyBubble;
            poppingSecond = warning ? spiderBubble : null;

            // While the briefing is still hidden, OnEnable starts the animations when it appears.
            if (!isActiveAndEnabled) return;
            float now = Time.unscaledTime;
            popStart = now;
            if (warning) spiderStart = now;
            Apply(now);   // the first frame already shows the start of each animation
        }

        private void Update()
        {
            Apply(Time.unscaledTime);
        }

        private void Apply(float now)
        {
            // ---- the Coder: slide in from the left, then breathe
            float slide = Mathf.Clamp01((now - coderStart) / SlideTime);
            float eased = 1f - Mathf.Pow(1f - slide, 3f);
            coder.anchoredPosition = coderHome + new Vector2(-420f * (1f - eased), 0f);
            coderImage.color = new Color(1f, 1f, 1f, eased);
            float breath = 1f + 0.012f * Mathf.Sin(now * 2.2f);
            coder.localScale = new Vector3(1f, breath, 1f);

            // ---- the speech bubbles: pop open (grow a little and fade in)
            Pop(popping, now - popStart);
            Pop(poppingSecond, now - popStart - 0.35f);   // the spider speaks just after the Coder

            // ---- the Byte Spider: drop down the thread with a small bounce, then sway
            if (spider.gameObject.activeSelf)
            {
                float t = Mathf.Clamp01((now - spiderStart) / DropTime);
                float drop = EaseOutBack(t);
                spider.anchoredPosition = spiderHome + new Vector2(0f, 520f * (1f - drop));
                float sway = t < 1f ? 0f : 3f * Mathf.Sin((now - spiderStart - DropTime) * 1.6f);
                spider.localRotation = Quaternion.Euler(0f, 0f, sway);
            }
        }

        private static void Pop(CanvasGroup bubble, float elapsed)
        {
            if (bubble == null) return;
            float t = Mathf.Clamp01(elapsed / PopTime);
            bubble.alpha = t;
            float scale = 0.85f + 0.15f * EaseOutBack(t);
            bubble.transform.localScale = new Vector3(scale, scale, 1f);
        }

        /// <summary>Goes a little past the end and settles back: a soft bounce.</summary>
        private static float EaseOutBack(float t)
        {
            const float c1 = 1.70158f;
            const float c3 = c1 + 1f;
            float u = t - 1f;
            return 1f + c3 * u * u * u + c1 * u * u;
        }
    }
}
