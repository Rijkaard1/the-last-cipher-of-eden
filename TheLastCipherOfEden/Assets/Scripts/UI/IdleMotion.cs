using UnityEngine;

namespace Eden.UI
{
    /// <summary>
    /// A gentle, endless movement for a picture on screen: it bobs up and down and sways around its pivot.
    /// Used for the grinning Byte Spiders on the language screen (one hangs on a thread and sways, the others
    /// peek in and bob). Each one gets a different phase, so they do not move together.
    /// </summary>
    public class IdleMotion : MonoBehaviour
    {
        [Tooltip("How far it moves up and down, in pixels.")]
        public float bob = 6f;
        [Tooltip("How far it turns each way, in degrees.")]
        public float sway = 3f;
        [Tooltip("The resting angle, in degrees (for spiders that peek in at a tilt).")]
        public float baseAngle;
        [Tooltip("Movements per second (roughly).")]
        public float speed = 1.2f;
        [Tooltip("Where in the movement it starts, so several pictures do not move together.")]
        public float phase;

        private RectTransform rect;
        private Vector2 home;

        private void Awake()
        {
            rect = (RectTransform)transform;
            home = rect.anchoredPosition;
        }

        private void Update()
        {
            float t = Time.unscaledTime * speed + phase;
            rect.anchoredPosition = home + new Vector2(0f, bob * Mathf.Sin(t));
            rect.localRotation = Quaternion.Euler(0f, 0f, baseAngle + sway * Mathf.Sin(t * 0.8f + 0.6f));
        }
    }
}
