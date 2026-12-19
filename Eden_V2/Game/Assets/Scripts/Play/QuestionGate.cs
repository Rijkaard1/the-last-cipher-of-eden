using UnityEngine;

namespace Eden.Game
{
    /// <summary>A gate of the stage. It stays shut until its three questions have been answered; then the door slides up.</summary>
    public sealed class QuestionGate : MonoBehaviour
    {
        public int Index;
        public Transform? Door;
        public float OpenHeight = 3.2f;
        public bool IsOpen { get; private set; }

        private Vector3 _closed;
        private float _t;

        private void Awake() { if (Door != null) _closed = Door.localPosition; }

        public void Open() { IsOpen = true; }
        public void Close() { IsOpen = false; _t = 0; if (Door != null) Door.localPosition = _closed; }

        private void Update()
        {
            if (Door == null || !IsOpen || _t >= 1f) return;
            _t = Mathf.Min(1f, _t + Time.deltaTime);
            Door.localPosition = _closed + Vector3.up * (OpenHeight * Mathf.SmoothStep(0, 1, _t));
        }

        /// <summary>The distance on the ground between the gate and a point.</summary>
        public float DistanceTo(Vector3 point)
        {
            var d = transform.position - point;
            d.y = 0;
            return d.magnitude;
        }
    }
}
