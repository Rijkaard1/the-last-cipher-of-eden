using UnityEngine;
using UnityEngine.InputSystem;

namespace Eden.Game
{
    /// <summary>A camera behind and above the player. Holding the right mouse button and moving the mouse turns it round the player.</summary>
    public sealed class FollowCamera : MonoBehaviour
    {
        public Transform? Target;
        public float Distance = 9f;
        public float Height = 4.5f;
        public float Yaw;
        public float Smooth = 8f;

        private void LateUpdate()
        {
            if (Target == null) return;
            var mouse = Mouse.current;
            if (mouse != null && mouse.rightButton.isPressed) Yaw += mouse.delta.ReadValue().x * 0.15f;
            var offset = Quaternion.Euler(0, Yaw, 0) * new Vector3(0, Height, -Distance);
            var focus = Target.position + Vector3.up * 1.4f;
            transform.position = Vector3.Lerp(transform.position, focus + offset, 1f - Mathf.Exp(-Smooth * Time.deltaTime));
            transform.rotation = Quaternion.LookRotation(focus - transform.position, Vector3.up);
        }
    }
}
