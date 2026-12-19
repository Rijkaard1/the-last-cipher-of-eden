using UnityEngine;

namespace Eden.Game
{
    /// <summary>The Byte Spider (a placeholder made of simple shapes) rocks on its legs and watches the player.</summary>
    public sealed class SpiderIdle : MonoBehaviour
    {
        public Transform? Watch;
        private Vector3 _home;

        private void Start() => _home = transform.position;

        private void Update()
        {
            var bob = Mathf.Sin(Time.time * 2.4f) * 0.06f;
            transform.position = _home + Vector3.up * bob;
            if (Watch == null) return;
            var look = Watch.position - transform.position;
            look.y = 0;
            if (look.sqrMagnitude > 0.1f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(look), 3f * Time.deltaTime);
        }
    }
}
