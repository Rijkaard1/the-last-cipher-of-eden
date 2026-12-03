using Eden.Game;
using UnityEngine;
using UnityEngine.EventSystems;

namespace Eden.UI
{
    /// <summary>
    /// A Byte Spider on the language screen that runs away when the player taps (or clicks) it:
    /// it scurries off the screen with a wiggle, hides for a few seconds, then creeps back to its place.
    /// Its IdleMotion is paused while it is away. The tap reaches this component from the spider's picture,
    /// which must have Raycast Target on.
    /// </summary>
    public class ShooSpider : MonoBehaviour, IPointerClickHandler
    {
        [Tooltip("Which way it runs: up the thread, or out of its corner.")]
        public Vector2 away = Vector2.up;
        [Tooltip("How far it runs, in pixels (far enough to leave the screen).")]
        public float distance = 650f;
        [Tooltip("Seconds to run away.")]
        public float runTime = 0.35f;
        [Tooltip("Seconds it stays hidden (a random time between these two).")]
        public Vector2 hideTime = new Vector2(2.5f, 4f);
        [Tooltip("Seconds to creep back.")]
        public float returnTime = 0.9f;

        private enum State { Home, Running, Hidden, Returning }

        private RectTransform rect;
        private IdleMotion idle;
        private Vector2 home;
        private Quaternion homeRotation;
        private State state = State.Home;
        private float timer;
        private float hideFor;

        private void Awake()
        {
            rect = (RectTransform)transform;
            idle = GetComponent<IdleMotion>();
            home = rect.anchoredPosition;
            homeRotation = rect.localRotation;
        }

        public void OnPointerClick(PointerEventData eventData)
        {
            if (state != State.Home) return;
            if (idle != null) idle.enabled = false;
            homeRotation = rect.localRotation;   // keep the tilt it had at the moment of the tap
            state = State.Running;
            timer = 0f;
            AudioManager.Play(Sfx.SpiderScurry);
        }

        private void Update()
        {
            if (state == State.Home) return;
            timer += Time.unscaledDeltaTime;
            Vector2 offset = away.normalized * distance;

            switch (state)
            {
                case State.Running:
                {
                    float t = Mathf.Clamp01(timer / runTime);
                    float eased = t * t;                                   // starts slow, darts away
                    rect.anchoredPosition = home + offset * eased;
                    rect.localRotation = homeRotation * Quaternion.Euler(0f, 0f, 14f * Mathf.Sin(timer * 60f));
                    if (t >= 1f)
                    {
                        state = State.Hidden;
                        timer = 0f;
                        hideFor = Random.Range(hideTime.x, hideTime.y);
                    }
                    break;
                }
                case State.Hidden:
                    if (timer >= hideFor)
                    {
                        state = State.Returning;
                        timer = 0f;
                    }
                    break;
                case State.Returning:
                {
                    float t = Mathf.Clamp01(timer / returnTime);
                    float eased = 1f - (1f - t) * (1f - t) * (1f - t);   // comes back fast, settles gently
                    rect.anchoredPosition = home + offset * (1f - eased);
                    rect.localRotation = homeRotation * Quaternion.Euler(0f, 0f, 6f * Mathf.Sin(timer * 25f) * (1f - t));
                    if (t >= 1f) GoHome();
                    break;
                }
            }
        }

        private void OnDisable()
        {
            // Leaving the screen mid-run: put it back, so it is in its place next time.
            if (rect != null && state != State.Home) GoHome();
        }

        private void GoHome()
        {
            state = State.Home;
            rect.anchoredPosition = home;
            rect.localRotation = homeRotation;
            if (idle != null) idle.enabled = true;
        }
    }
}
