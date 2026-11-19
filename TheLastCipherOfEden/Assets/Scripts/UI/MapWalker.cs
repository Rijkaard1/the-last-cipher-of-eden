using Eden.Game;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// The Coder on the Treasure Map after each level. He appears at the stop he has just finished, says
    /// "You have done it! ..." in a speech bubble (GameText.MapCoderLine), then walks along the red route
    /// to the next stop, bobbing with each step, and gives a small hop when he arrives.
    /// A soft footstep sounds each time his foot comes down, and a small hop sound when he arrives.
    ///
    /// He is a child of the map picture, so his position is worked out in the map's own coordinates.
    /// The stops and the route are the same as in Characters/map_options/make_maps.py (a 1400 x 460 map).
    /// The fields are filled in by  Eden > Build Main Scene.
    /// </summary>
    public class MapWalker : MonoBehaviour
    {
        public RectTransform map;            // the map picture
        public RectTransform coder;          // pivot at his feet
        public Image coderImage;
        public CanvasGroup bubble;           // a child of the Coder, above his head
        public Text bubbleText;

        // the five stops of the map (Beginner, Amateur, Professional, Legend, Boss Bug) in map pixels
        private static readonly Vector2[] Stops =
        {
            new Vector2(150, 318), new Vector2(440, 176), new Vector2(730, 318), new Vector2(1010, 172), new Vector2(1262, 262)
        };
        private const float MapWidth = 1400f;
        private const float MapHeight = 460f;
        private static readonly Vector2 StandOffset = new Vector2(44f, 24f);   // he stands just beside each stop

        private const float AppearAt = 0.35f;   // after the map has popped in
        private const float TalkFor = 1.3f;     // he speaks before he starts walking
        private const float WalkFor = 2.2f;

        private int from;
        private float start = -100f;
        private bool playing;
        private int stepsHeard;      // footsteps already played on this walk
        private bool hopHeard;

        /// <summary>The Coder has just finished stop `finished` (0 = Beginner) and walks to the next one.</summary>
        public void Play(int finished, string line)
        {
            from = Mathf.Clamp(finished, 0, Stops.Length - 2);
            bubbleText.text = line;
            start = Time.unscaledTime;
            playing = true;
            stepsHeard = 0;
            hopHeard = false;
            coder.gameObject.SetActive(true);
            Animate(start);
        }

        private void OnDisable()
        {
            playing = false;
        }

        private void Update()
        {
            if (playing) Animate(Time.unscaledTime);
        }

        private void Animate(float now)
        {
            float t = now - start;

            // ---- he appears at the stop he has finished
            float appear = Mathf.Clamp01((t - AppearAt) / 0.35f);
            coderImage.color = new Color(1f, 1f, 1f, appear);

            // ---- then walks along the route to the next stop
            float walk = Mathf.Clamp01((t - AppearAt - TalkFor) / WalkFor);
            float eased = walk * walk * (3f - 2f * walk);   // starts and stops gently
            Vector2 p = RoutePoint(from, eased) + StandOffset;
            Vector2 local = ToLocal(p);

            float step = 0f, tilt = 0f;
            if (walk > 0f && walk < 1f)
            {
                float phase = (t - AppearAt - TalkFor) * 11f;
                step = Mathf.Abs(Mathf.Sin(phase)) * 7f;     // a bob on every step
                tilt = Mathf.Sin(phase) * 4f;

                // his foot comes down each time the bob is back at zero (every half turn of the phase)
                int footDown = Mathf.FloorToInt(phase / Mathf.PI) + 1;
                if (footDown > stepsHeard)
                {
                    stepsHeard = footDown;
                    AudioManager.Play(Sfx.Step);
                }
            }
            else if (walk >= 1f)
            {
                if (!hopHeard)
                {
                    hopHeard = true;
                    AudioManager.Play(Sfx.Hop);
                }
                float hop = t - AppearAt - TalkFor - WalkFor;   // a small hop on arrival
                if (hop < 0.35f) step = Mathf.Sin(hop / 0.35f * Mathf.PI) * 16f;
            }
            coder.anchoredPosition = local + new Vector2(0f, step);
            coder.localRotation = Quaternion.Euler(0f, 0f, -tilt);

            // ---- his speech bubble pops open after he appears, and goes with him
            float pop = Mathf.Clamp01((t - AppearAt - 0.3f) / 0.25f);
            bubble.alpha = pop;
            float s = 0.85f + 0.15f * pop;
            bubble.transform.localScale = new Vector3(s, s, 1f);
            bubble.transform.localRotation = Quaternion.Euler(0f, 0f, tilt);   // the bubble stays upright
        }

        /// <summary>A point on the route from stop i to stop i + 1 (the same curve as the map picture).</summary>
        private static Vector2 RoutePoint(int i, float u)
        {
            Vector2 a = Stops[i], b = Stops[i + 1];
            float dx = (b.x - a.x) / 2f;
            Vector2 c1 = new Vector2(a.x + dx, a.y), c2 = new Vector2(b.x - dx, b.y);
            float v = 1f - u;
            return v * v * v * a + 3f * v * v * u * c1 + 3f * v * u * u * c2 + u * u * u * b;
        }

        /// <summary>Map pixels (0,0 at the top-left) to the map picture's local position (0,0 in its centre).</summary>
        private Vector2 ToLocal(Vector2 p)
        {
            var size = map.rect.size;
            return new Vector2((p.x / MapWidth - 0.5f) * size.x, (0.5f - p.y / MapHeight) * size.y);
        }
    }
}
