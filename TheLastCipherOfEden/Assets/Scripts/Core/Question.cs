using System;

namespace Eden.Core
{
    /// <summary>
    /// One question. The public fields match the names used in the JSON question files
    /// (Assets/Resources/Questions/*.json).
    /// </summary>
    [Serializable]
    public class Question
    {
        public int id;
        public string difficulty;     // "Beginner", "Amateur", "Professional" or "Legend"
        public string type;           // one of the QuestionType names
        public string text;           // the question itself
        public string code;           // optional code snippet shown under the question
        public string[] choices;      // the answers the player can pick
        public int correctIndex;      // position of the right answer in choices (0 = first)
        public string hint;           // used only in Professional and Legend
        public string explanation;    // shown after the player answers

        public Difficulty Difficulty
        {
            get { return (Difficulty)Enum.Parse(typeof(Difficulty), difficulty, true); }
        }

        public QuestionType Type
        {
            get { return (QuestionType)Enum.Parse(typeof(QuestionType), type, true); }
        }

        public bool HasCode
        {
            get { return !string.IsNullOrEmpty(code); }
        }

        public bool CheckAnswer(int choiceIndex)
        {
            return choiceIndex == correctIndex;
        }
    }

    /// <summary>The whole content of one language file: its questions and its final program.</summary>
    [Serializable]
    public class QuestionSet
    {
        public string language;
        public Question[] questions;
        public FinalChallengeData finalChallenge;
    }
}
