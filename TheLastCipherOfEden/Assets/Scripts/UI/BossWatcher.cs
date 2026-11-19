using UnityEngine;

namespace Eden.UI
{
    /// <summary>
    /// The Overlord on the final program screen. He peeks in from the bottom-right corner with his evil grin and
    /// hovers there. When the program opens he says that he is watching; after each mistake (a wrong fix or a
    /// line that had no error) his speech bubble warns the player for a few seconds (words in GameText).
    /// It sits on the final challenge panel. The fields are filled in by  Eden > Build Main Scene.
    /// </summary>
    public class BossWatcher : MonoBehaviour
    {
        public RectTransform overlord;       // peeking in from the corner
        public CanvasGroup bubble;
        public UnityEngine.UI.Text bubbleText;

        private const float RiseTime = 0.7f;
        private const float SayFor = 3.5f;

        private Vector2 home;
        private bool homeSaved;
        private float shown = -100f;
        private float said = -100f;

        private void SaveHome()
        {
            if (homeSaved) return;
            home = overlord.anchoredPosition;
            homeSaved = true;
        }

        /// <summary>The final program has opened: he rises into the corner and says he is watching.</summary>
        private void OnEnable()
        {
            SaveHome();
            shown = Time.unscaledTime;
            Say(GameText.BossWatching, RiseTime);
        }

        /// <summary>Shows a line in his speech bubble for a few seconds (after `delay` seconds).</summary>
        public void Say(string line, float delay = 0f)
        {
            bubbleText.text = line;
            said = Time.unscaledTime + delay;
            Animate(Time.unscaledTime);
        }

        private void Update()
        {
            Animate(Time.unscaledTime);
        }

        private void Animate(float now)
        {
            SaveHome();
            float rise = Mathf.Clamp01((now - shown) / RiseTime);
            rise = 1f - Mathf.Pow(1f - rise, 3f);
            overlord.anchoredPosition = home + new Vector2(0f, -240f * (1f - rise) + 6f * Mathf.Sin(now * 1.5f));

            float t = now - said;
            float alpha = t < 0f ? 0f : (t < 0.25f ? t / 0.25f : (t < SayFor ? 1f : Mathf.Clamp01(1f - (t - SayFor) / 0.4f)));
            bubble.alpha = alpha;
            float s = 0.85f + 0.15f * Mathf.Clamp01(t / 0.25f);
            bubble.transform.localScale = new Vector3(s, s, 1f);
        }
    }
}
