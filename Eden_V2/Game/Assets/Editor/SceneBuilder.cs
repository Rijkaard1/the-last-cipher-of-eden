using System.IO;
using Eden.Game;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Eden.GameEditor
{
    /// <summary>
    /// Builds the scene of the slice from code, so that it can be made again at any time and its objects are reviewed as text: Eden Village in grey boxes (the final low-poly art
    /// comes in phase 5), the Coder and a Byte Spider as simple placeholder shapes, and two gates in a row.
    /// Run: <c>Unity.exe -batchmode -quit -projectPath Game -executeMethod Eden.GameEditor.SceneBuilder.BuildMainScene</c>
    /// </summary>
    public static class SceneBuilder
    {
        public const string ScenePath = "Assets/Scenes/Main.unity";
        private const string MaterialFolder = "Assets/Materials";

        private static Material Mat(string name, Color color, float smooth = 0.15f)
        {
            Directory.CreateDirectory(MaterialFolder);
            var path = $"{MaterialFolder}/{name}.mat";
            var existing = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (existing != null) return existing;
            var material = new Material(Shader.Find("Universal Render Pipeline/Lit")) { color = color };
            material.SetFloat("_Smoothness", smooth);
            AssetDatabase.CreateAsset(material, path);
            return material;
        }

        private static GameObject Shape(PrimitiveType type, string name, Transform parent, Vector3 position, Vector3 scale, Material material, bool collider = true)
        {
            var go = GameObject.CreatePrimitive(type);
            go.name = name;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = position;
            go.transform.localScale = scale;
            go.GetComponent<Renderer>().sharedMaterial = material;
            if (!collider) Object.DestroyImmediate(go.GetComponent<Collider>());
            return go;
        }

        [MenuItem("Eden/Build the slice scene")]
        public static void BuildMainScene()
        {
            SharedFiles.Sync();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            var grass = Mat("Grass", new Color(0.30f, 0.55f, 0.28f));
            var stone = Mat("Stone", new Color(0.62f, 0.62f, 0.66f));
            var path = Mat("Path", new Color(0.78f, 0.68f, 0.5f));
            var wood = Mat("Wood", new Color(0.45f, 0.3f, 0.18f));
            var leaf = Mat("Leaf", new Color(0.18f, 0.42f, 0.2f));
            var glow = Mat("GateGlow", new Color(0.25f, 0.75f, 1f), 0.6f);
            glow.EnableKeyword("_EMISSION");
            glow.SetColor("_EmissionColor", new Color(0.2f, 0.7f, 1f) * 1.6f);
            var coat = Mat("CoderCoat", new Color(0.22f, 0.4f, 0.85f));
            var skin = Mat("CoderSkin", new Color(0.95f, 0.78f, 0.62f));
            var dark = Mat("Dark", new Color(0.12f, 0.13f, 0.18f));
            var spiderBody = Mat("SpiderBody", new Color(0.35f, 0.12f, 0.5f));
            var spiderEye = Mat("SpiderEye", new Color(1f, 0.85f, 0.2f), 0.5f);

            var world = new GameObject("EdenVillage").transform;

            // the ground, the path, the walls round the village
            Shape(PrimitiveType.Cube, "Ground", world, new Vector3(0, -0.5f, 12), new Vector3(40, 1, 56), grass);
            Shape(PrimitiveType.Cube, "Path", world, new Vector3(0, 0.01f, 12), new Vector3(5, 0.04f, 50), path, collider: false);
            Shape(PrimitiveType.Cube, "WallWest", world, new Vector3(-20, 1, 12), new Vector3(1, 2, 56), stone);
            Shape(PrimitiveType.Cube, "WallEast", world, new Vector3(20, 1, 12), new Vector3(1, 2, 56), stone);
            Shape(PrimitiveType.Cube, "WallSouth", world, new Vector3(0, 1, -16), new Vector3(40, 2, 1), stone);
            Shape(PrimitiveType.Cube, "WallNorth", world, new Vector3(0, 1, 40), new Vector3(40, 2, 1), stone);

            // trees (simple shapes)
            var treePlaces = new[] { new Vector2(-9, -8), new Vector2(10, -6), new Vector2(-13, 4), new Vector2(14, 6), new Vector2(-11, 14), new Vector2(12, 16), new Vector2(-14, 26), new Vector2(13, 29), new Vector2(-8, 34), new Vector2(9, 35) };
            foreach (var p in treePlaces)
            {
                var tree = new GameObject("Tree").transform;
                tree.SetParent(world, false);
                tree.localPosition = new Vector3(p.x, 0, p.y);
                Shape(PrimitiveType.Cylinder, "Trunk", tree, new Vector3(0, 1.2f, 0), new Vector3(0.5f, 1.2f, 0.5f), wood);
                Shape(PrimitiveType.Sphere, "Crown", tree, new Vector3(0, 3.2f, 0), new Vector3(2.6f, 2.4f, 2.6f), leaf, collider: false);
            }

            // two gates in a row: the walls on both sides stop the player from walking round
            var gates = new QuestionGate[2];
            for (var i = 0; i < 2; i++)
            {
                var z = 8f + i * 14f;
                var gate = new GameObject("Gate" + (i + 1)).transform;
                gate.SetParent(world, false);
                gate.localPosition = new Vector3(0, 0, z);
                Shape(PrimitiveType.Cube, "WallLeft", gate, new Vector3(-11.5f, 1.75f, 0), new Vector3(17, 3.5f, 1), stone);
                Shape(PrimitiveType.Cube, "WallRight", gate, new Vector3(11.5f, 1.75f, 0), new Vector3(17, 3.5f, 1), stone);
                Shape(PrimitiveType.Cube, "Lintel", gate, new Vector3(0, 3.8f, 0), new Vector3(6.4f, 0.6f, 1.2f), stone);
                Shape(PrimitiveType.Cube, "PostLeft", gate, new Vector3(-3.1f, 1.75f, 0), new Vector3(0.5f, 3.5f, 1.2f), stone);
                Shape(PrimitiveType.Cube, "PostRight", gate, new Vector3(3.1f, 1.75f, 0), new Vector3(0.5f, 3.5f, 1.2f), stone);
                var door = Shape(PrimitiveType.Cube, "Door", gate, new Vector3(0, 1.6f, 0), new Vector3(5.7f, 3.2f, 0.4f), glow);
                var component = gate.gameObject.AddComponent<QuestionGate>();
                component.Index = i;
                component.Door = door.transform;
                gates[i] = component;
            }
            // what the player reaches after the second gate: the cipher stone
            Shape(PrimitiveType.Cube, "CipherStone", world, new Vector3(0, 1.2f, 33), new Vector3(2, 2.4f, 2), glow);

            // the Coder (a placeholder: the real model comes in phase 5)
            var player = new GameObject("Coder (placeholder)");
            player.transform.position = new Vector3(0, 0.1f, -8);
            var controller = player.AddComponent<CharacterController>();
            controller.height = 1.8f; controller.radius = 0.4f; controller.center = new Vector3(0, 0.9f, 0);
            var playerController = player.AddComponent<PlayerController>();
            Shape(PrimitiveType.Capsule, "Body", player.transform, new Vector3(0, 0.8f, 0), new Vector3(0.8f, 0.8f, 0.8f), coat, collider: false);
            Shape(PrimitiveType.Sphere, "Head", player.transform, new Vector3(0, 1.75f, 0), new Vector3(0.55f, 0.55f, 0.55f), skin, collider: false);
            Shape(PrimitiveType.Cube, "Laptop", player.transform, new Vector3(0, 1.0f, -0.42f), new Vector3(0.55f, 0.4f, 0.1f), dark, collider: false);
            Shape(PrimitiveType.Cube, "Nose", player.transform, new Vector3(0, 1.72f, 0.3f), new Vector3(0.08f, 0.08f, 0.1f), skin, collider: false);

            // a Byte Spider (a placeholder) that guards the first gate
            var spider = new GameObject("Byte Spider (placeholder)");
            spider.transform.position = new Vector3(-5f, 0.7f, 5f);
            Shape(PrimitiveType.Sphere, "Body", spider.transform, new Vector3(0, 0.3f, 0), new Vector3(1.1f, 0.8f, 1.4f), spiderBody, collider: false);
            Shape(PrimitiveType.Sphere, "Head", spider.transform, new Vector3(0, 0.45f, 0.85f), new Vector3(0.7f, 0.6f, 0.6f), spiderBody, collider: false);
            Shape(PrimitiveType.Sphere, "EyeLeft", spider.transform, new Vector3(-0.17f, 0.55f, 1.12f), Vector3.one * 0.16f, spiderEye, collider: false);
            Shape(PrimitiveType.Sphere, "EyeRight", spider.transform, new Vector3(0.17f, 0.55f, 1.12f), Vector3.one * 0.16f, spiderEye, collider: false);
            for (var leg = 0; leg < 8; leg++)
            {
                var side = leg < 4 ? -1 : 1;
                var along = (leg % 4 - 1.5f) * 0.4f;
                var l = Shape(PrimitiveType.Cylinder, "Leg" + leg, spider.transform, new Vector3(side * 0.75f, 0.0f, along), new Vector3(0.1f, 0.65f, 0.1f), dark, collider: false);
                l.transform.localRotation = Quaternion.Euler(0, 0, side * -55f);
            }
            var idle = spider.AddComponent<SpiderIdle>();
            idle.Watch = player.transform;

            // light and camera: the new scene has them already
            var sun = Object.FindFirstObjectByType<Light>();
            sun.transform.rotation = Quaternion.Euler(48, -35, 0);
            sun.intensity = 1.6f;
            var camera = Camera.main!;
            camera.transform.position = new Vector3(0, 5.5f, -17);
            camera.backgroundColor = new Color(0.55f, 0.75f, 0.95f);
            var follow = camera.gameObject.AddComponent<FollowCamera>();
            follow.Target = player.transform;
            playerController.CameraTransform = camera.transform;

            // the game
            var game = new GameObject("Game");
            var flow = game.AddComponent<GameFlow>();
            flow.Player = playerController;
            flow.Gates = gates;
            game.AddComponent<AutoPlay>();

            Directory.CreateDirectory("Assets/Scenes");
            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            ConfigureProject();
            AssetDatabase.SaveAssets();
            Debug.Log("Eden: the scene was built: " + ScenePath);
        }

        private static void ConfigureProject()
        {
            PlayerSettings.productName = "The Last Cipher of Eden - Vertical Slice";
            PlayerSettings.companyName = "DTI413";
            PlayerSettings.defaultScreenWidth = 1600;
            PlayerSettings.defaultScreenHeight = 900;
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            PlayerSettings.runInBackground = true;
        }
    }
}
