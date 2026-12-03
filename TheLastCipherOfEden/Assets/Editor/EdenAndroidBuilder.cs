using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Eden.EditorTools
{
    /// <summary>
    /// Builds the Android version of the game as an APK file for testing on phones.
    /// Menu:  Eden > Build Android Game (APK).
    /// Output: Build/Android/TheLastCipherOfEden.apk (send this one file to a phone and install it).
    /// Needs the "Android Build Support" module (with OpenJDK and the Android SDK and NDK) in Unity Hub.
    /// </summary>
    public static class EdenAndroidBuilder
    {
        private const string IconPath = "Assets/Art/UI/eden_icon.png";
        private const string OutputFolder = "Build/Android";
        private const string ApkName = "TheLastCipherOfEden.apk";

        // The app's ID on Android. It must never change once the game is on Google Play.
        private const string PackageName = "com.dti413.thelastcipherofeden";

        [MenuItem("Eden/Build Android Game (APK)")]
        public static void Build()
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android))
            {
                EditorUtility.DisplayDialog("Build Android Game",
                    "Android Build Support is not installed.\n\nIn Unity Hub: Installs > 6000.6.9f1 > Manage > " +
                    "Add modules > Android Build Support (with OpenJDK and Android SDK & NDK Tools). " +
                    "Then restart Unity and choose this menu again.", "OK");
                return;
            }

            string[] scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
            if (scenes.Length == 0)
            {
                EditorUtility.DisplayDialog("Build Android Game",
                    "No scene is listed in File > Build Profiles. Run Eden > Build Main Scene first.", "OK");
                return;
            }

            ApplyPlayerSettings();

            Directory.CreateDirectory(OutputFolder);
            string apkPath = Path.Combine(OutputFolder, ApkName);
            if (File.Exists(apkPath)) File.Delete(apkPath);

            EditorUserBuildSettings.buildAppBundle = false;   // an APK can be installed directly on a phone
            var options = new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = apkPath,
                target = BuildTarget.Android,
                targetGroup = BuildTargetGroup.Android,
                options = BuildOptions.None
            };

            BuildReport report = BuildPipeline.BuildPlayer(options);
            BuildSummary summary = report.summary;

            if (summary.result == BuildResult.Succeeded)
            {
                string full = Path.GetFullPath(apkPath);
                Debug.Log($"[Eden] Android build succeeded: {full} ({summary.totalSize / (1024 * 1024)} MB, " +
                          $"{summary.totalTime.TotalSeconds:0} s)");
                EditorUtility.RevealInFinder(full);
            }
            else
            {
                Debug.LogError($"[Eden] Android build {summary.result}: {summary.totalErrors} error(s). " +
                               "See the Console for details.");
                EditorUtility.DisplayDialog("Build Android Game",
                    $"The build did not finish ({summary.result}). See the Console for the errors.", "OK");
            }
        }

        private static void ApplyPlayerSettings()
        {
            PlayerSettings.companyName = "Kasem Bundit University";
            PlayerSettings.productName = "The Last Cipher of Eden";
            PlayerSettings.bundleVersion = "1.0";
            PlayerSettings.Android.bundleVersionCode = 1;
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, PackageName);

            // The screens are made for a wide screen: landscape only, turning with the phone.
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation;
            PlayerSettings.allowedAutorotateToPortrait = false;
            PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.allowedAutorotateToLandscapeLeft = true;
            PlayerSettings.allowedAutorotateToLandscapeRight = true;

            // Keep the game away from the camera cut-out, so the Pause button and the logo are never hidden.
            PlayerSettings.Android.renderOutsideSafeArea = false;

            // 64-bit phones (needed for Google Play) and older 32-bit phones.
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64 | AndroidArchitecture.ARMv7;

            // App icon = the Eden logo.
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
