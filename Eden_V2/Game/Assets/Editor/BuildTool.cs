using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Eden.GameEditor
{
    /// <summary>Builds the Windows version of the game: <c>Unity.exe -batchmode -quit -projectPath Game -executeMethod Eden.GameEditor.BuildTool.BuildWindows</c>.</summary>
    public static class BuildTool
    {
        public const string Output = "Build/Windows/EdenSlice.exe";

        [MenuItem("Eden/Build Windows")]
        public static void BuildWindows()
        {
            SharedFiles.Sync();
            var options = new BuildPlayerOptions
            {
                scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
                locationPathName = Output,
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None,
            };
            if (options.scenes.Length == 0) throw new InvalidOperationException("No scene is in the build settings. Run Eden/Build the slice scene first.");
            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log($"Eden: build {report.summary.result}, {report.summary.totalSize / (1024 * 1024)} MB, {report.summary.totalErrors} error(s), {report.summary.totalTime.TotalSeconds:0} s: {Path.GetFullPath(Output)}");
            if (report.summary.result != BuildResult.Succeeded) EditorApplication.Exit(1);
        }
    }
}
