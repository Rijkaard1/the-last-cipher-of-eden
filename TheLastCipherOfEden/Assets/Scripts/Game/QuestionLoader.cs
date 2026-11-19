using Eden.Core;
using UnityEngine;

namespace Eden.Game
{
    /// <summary>
    /// Reads a language's question file from Assets/Resources/Questions.
    /// The file name is the language name in lower case, for example python.json.
    /// </summary>
    public static class QuestionLoader
    {
        public static bool Exists(Language language)
        {
            return Resources.Load<TextAsset>(PathOf(language)) != null;
        }

        public static QuestionBank Load(Language language)
        {
            var file = Resources.Load<TextAsset>(PathOf(language));
            if (file == null)
            {
                Debug.LogError("No question file found at Resources/" + PathOf(language) + ".json");
                return null;
            }
            var set = JsonUtility.FromJson<QuestionSet>(file.text);
            return new QuestionBank(set);
        }

        private static string PathOf(Language language)
        {
            return "Questions/" + language.ToString().ToLowerInvariant();
        }
    }
}
