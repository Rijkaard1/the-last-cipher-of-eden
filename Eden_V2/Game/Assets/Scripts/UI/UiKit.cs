using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace Eden.Game
{
    /// <summary>The small tools that the screens of the game use to build uGUI objects from code (there is no prefab to keep in step).</summary>
    internal static class UiKit
    {
        public static Font BuiltinFont() => Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");

        public static Font MonoFont(int size) => Font.CreateDynamicFontFromOSFont(new[] { "Consolas", "Courier New" }, size);

        /// <summary>Makes sure that the scene has an event system that reads the new Input System (clicks on buttons).</summary>
        public static void EnsureEventSystem()
        {
            if (Object.FindAnyObjectByType<EventSystem>() != null) return;
            var events = new GameObject("EventSystem");
            events.AddComponent<EventSystem>();
            events.AddComponent<InputSystemUIInputModule>();
        }

        public static Transform MakeCanvas(Transform parent, string name, int sortingOrder)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var canvas = go.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = sortingOrder;
            var scaler = go.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);
            scaler.matchWidthOrHeight = 0.5f;
            go.AddComponent<GraphicRaycaster>();
            return go.transform;
        }

        public static RectTransform Rect(Transform parent, string name, Vector2 anchorMin, Vector2 anchorMax, Vector2 position, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rect = (RectTransform)go.transform;
            rect.anchorMin = anchorMin; rect.anchorMax = anchorMax;
            rect.pivot = new Vector2(anchorMin.x == anchorMax.x ? anchorMin.x : 0.5f, anchorMin.y == anchorMax.y ? anchorMin.y : 0.5f);
            rect.anchoredPosition = position; rect.sizeDelta = size;
            return rect;
        }

        /// <summary>A rectangle that hangs from the top middle of its parent: <paramref name="top"/> is the distance from the top edge.</summary>
        public static RectTransform FromTop(Transform parent, string name, float top, Vector2 size) =>
            Rect(parent, name, new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -top), size);

        public static Text Label(Transform parent, string name, RectTransform rect, Font font, int fontSize, TextAnchor align, Color color, bool wrap = true)
        {
            var text = rect.gameObject.AddComponent<Text>();
            text.font = font; text.fontSize = fontSize; text.alignment = align; text.color = color;
            text.horizontalOverflow = wrap ? HorizontalWrapMode.Wrap : HorizontalWrapMode.Overflow;
            text.verticalOverflow = VerticalWrapMode.Overflow;
            text.raycastTarget = false;
            return text;
        }

        public static Image Fill(RectTransform rect, Color color)
        {
            var image = rect.gameObject.AddComponent<Image>();
            image.color = color;
            return image;
        }

        /// <summary>A text that fills its parent, with a space at the left edge.</summary>
        public static Text FillLabel(RectTransform parent, string name, Font font, int fontSize, TextAnchor align, Color color, float left = 0, bool wrap = true)
        {
            var rect = Rect(parent, name, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero);
            rect.offsetMin = new Vector2(left, 0);
            return Label(parent, name, rect, font, fontSize, align, color, wrap);
        }
    }
}
