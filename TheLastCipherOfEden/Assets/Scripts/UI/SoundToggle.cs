using Eden.Game;
using UnityEngine;
using UnityEngine.UI;

namespace Eden.UI
{
    /// <summary>
    /// A "Sound: On / Sound: Off" button. Clicking it (or pressing M anywhere) turns all sound on or off.
    /// Eden > Build Main Scene puts one on the main menu and one on the pause screen.
    /// </summary>
    [RequireComponent(typeof(Button))]
    public class SoundToggle : MonoBehaviour
    {
        public Text label;

        private void Awake()
        {
            GetComponent<Button>().onClick.AddListener(AudioManager.ToggleSound);
        }

        private void OnEnable()
        {
            AudioManager.SoundChanged += Refresh;
            Refresh();
        }

        private void OnDisable()
        {
            AudioManager.SoundChanged -= Refresh;
        }

        private void Refresh()
        {
            if (label != null) label.text = AudioManager.SoundOn ? "Sound: On" : "Sound: Off";
        }
    }
}
