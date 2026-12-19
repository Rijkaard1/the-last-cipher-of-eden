using System.IO;
using UnityEditor;
using UnityEngine;

namespace Eden.GameEditor
{
    /// <summary>
    /// Copies the files that the game shares with the rest of the project (the question files of Eden_V2/Content) into StreamingAssets, so that the built game carries them.
    /// The copies are not kept in git: the files in Content stay the only source.
    /// </summary>
    public static class SharedFiles
    {
        public static string ProjectRoot => Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        public static string ContentFolder => Path.GetFullPath(Path.Combine(ProjectRoot, "..", "Content", "questions"));

        [MenuItem("Eden/Sync shared files")]
        public static void Sync()
        {
            var target = Path.Combine(Application.dataPath, "StreamingAssets", "questions");
            Directory.CreateDirectory(target);
            foreach (var file in new[] { "python.json" })   // the slice plays Python; the other languages are added with the language choice
                File.Copy(Path.Combine(ContentFolder, file), Path.Combine(target, file), overwrite: true);
            AssetDatabase.Refresh();
            Debug.Log("Eden: the shared files were copied to StreamingAssets.");
        }
    }
}
