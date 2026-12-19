using UnityEngine;
using UnityEngine.InputSystem;

namespace Eden.Game
{
    /// <summary>Walking with WASD or the arrow keys, relative to the camera. Frozen while a question is on the screen.</summary>
    [RequireComponent(typeof(CharacterController))]
    public sealed class PlayerController : MonoBehaviour
    {
        public float Speed = 5f;
        public float TurnSpeed = 14f;
        public bool Frozen;
        public Transform? CameraTransform;

        private CharacterController _body = null!;
        private float _fall;

        private void Awake() => _body = GetComponent<CharacterController>();

        private void Update()
        {
            var move = Vector3.zero;
            var keys = Keyboard.current;
            if (!Frozen && keys != null)
            {
                var x = (keys.dKey.isPressed || keys.rightArrowKey.isPressed ? 1f : 0f) - (keys.aKey.isPressed || keys.leftArrowKey.isPressed ? 1f : 0f);
                var z = (keys.wKey.isPressed || keys.upArrowKey.isPressed ? 1f : 0f) - (keys.sKey.isPressed || keys.downArrowKey.isPressed ? 1f : 0f);
                var forward = CameraTransform != null ? Vector3.ProjectOnPlane(CameraTransform.forward, Vector3.up).normalized : Vector3.forward;
                var right = Quaternion.Euler(0, 90, 0) * forward;
                move = Vector3.ClampMagnitude(forward * z + right * x, 1f);
            }
            if (move.sqrMagnitude > 0.01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(move), TurnSpeed * Time.deltaTime);
            _fall = _body.isGrounded ? -1f : _fall - 20f * Time.deltaTime;
            _body.Move((move * Speed + Vector3.up * _fall) * Time.deltaTime);
        }
    }
}
