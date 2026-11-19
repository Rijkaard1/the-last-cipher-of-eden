using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Eden.EditorTools
{
    /// <summary>
    /// Builds the Windows version of the game.
    /// Menu:  Eden > Build Windows Game.
    /// Output: Build/Windows/The Last Cipher of Eden.exe (copy the whole Windows folder to another computer).
    /// </summary>
    public static class EdenWindowsBuilder
    {
        private const string IconPath = "Assets/Art/UI/eden_icon.png";
        private const string OutputFolder = "Build/Windows";
        private const string ExeName = "The Last Cipher of Eden.exe";

        [MenuItem("Eden/Build Windows Game")]
        public static void Build()
        {
            ApplyPlayerSettings();

            string[] scenes = EditorBuildSettings.scenes
                .Where(s => s.enabled)
                .Select(s => s.path)
                .ToArray();
            if (scenes.Length == 0)
            {
                EditorUtility.DisplayDialog("Build Windows Game",
                    "No scene is listed in File > Build Profiles. Run Eden > Build Main Scene first.", "OK");
                return;
            }

            if (Directory.Exists(OutputFolder)) Directory.Delete(OutputFolder, true);
            Directory.CreateDirectory(OutputFolder);

            var options = new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = Path.Combine(OutputFolder, ExeName),
                target = BuildTarget.StandaloneWindows64,
                targetGroup = BuildTargetGroup.Standalone,
                options = BuildOptions.None
            };

            BuildReport report = BuildPipeline.BuildPlayer(options);
            BuildSummary summary = report.summary;

            if (summary.result == BuildResult.Succeeded)
            {
                // Unity's debug files are not part of the game and must not be shared.
                foreach (string dir in Directory.GetDirectories(OutputFolder, "*DoNotShip*"))
                    Directory.Delete(dir, true);

                string full = Path.GetFullPath(OutputFolder);
                Debug.Log($"[Eden] Windows build succeeded: {full} ({summary.totalSize / (1024 * 1024)} MB, " +
                          $"{summary.totalTime.TotalSeconds:0} s)");
                EditorUtility.RevealInFinder(Path.Combine(full, ExeName));
            }
            else
            {
                Debug.LogError($"[Eden] Windows build {summary.result}: {summary.totalErrors} error(s). " +
                               "See the Console for details.");
                EditorUtility.DisplayDialog("Build Windows Game",
                    $"The build did not finish ({summary.result}). See the Console for the errors.", "OK");
            }
        }

        private static void ApplyPlayerSettings()
        {
            PlayerSettings.companyName = "Kasem Bundit University";
            PlayerSettings.productName = "The Last Cipher of Eden";
            PlayerSettings.bundleVersion = "1.0";

            // Window: starts full screen; Alt+Enter switches to a window that can be resized.
            PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow;
            PlayerSettings.defaultScreenWidth = 1920;
            PlayerSettings.defaultScreenHeight = 1080;
            PlayerSettings.resizableWindow = true;
            PlayerSettings.allowFullscreenSwitch = true;
            PlayerSettings.runInBackground = false;

            // Game icon (the .exe, the window and the task bar) = the Eden logo.
            AssetDatabase.ImportAsset(IconPath);
            var icon = AssetDatabase.LoadAssetAtPath<Texture2D>(IconPath);
            if (icon != null)
                PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { icon }, IconKind.Any);
            else
                Debug.LogWarning("[Eden] Icon not found at " + IconPath);

            AssetDatabase.SaveAssets();
        }
    }
}
