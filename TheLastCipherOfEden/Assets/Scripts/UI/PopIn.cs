using UnityEngine;

namespace Eden.UI
{
    /// <summary>
    /// Every time its screen opens, the picture fades in and grows to its full size with a soft bounce.
    /// Used for the Treasure Map after each level.
    /// </summary>
    [RequireComponent(typeof(CanvasGroup))]
    public class PopIn : MonoBehaviour
    {
        [Tooltip("Seconds the pop takes.")]
        public float duration = 0.45f;
        [Tooltip("The size it starts from (1 = full size).")]
        public float startScale = 0.85f;

        private CanvasGroup group;
        private float start;

        private void Awake()
        {
            group = GetComponent<CanvasGroup>();
        }

        private void OnEnable()
        {
            start = Time.unscaledTime;
            Apply(0f);
        }

        private void Update()
        {
            Apply(Mathf.Clamp01((Time.unscaledTime - start) / duration));
        }

        private void Apply(float t)
        {
            group.alpha = Mathf.Clamp01(t * 1.6f);
            float scale = Mathf.LerpUnclamped(startScale, 1f, EaseOutBack(t));
            transform.localScale = new Vector3(scale, scale, 1f);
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
