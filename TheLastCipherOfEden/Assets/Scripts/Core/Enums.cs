namespace Eden.Core
{
    /// <summary>The 9 programming languages the player can choose from.</summary>
    public enum Language
    {
        Python,
        Java,
        CSharp,
        JavaScript,
        TypeScript,
        CPlusPlus,
        Rust,
        SQL,
        PHP
    }

    /// <summary>The 4 levels, played in this order.</summary>
    public enum Difficulty
    {
        Beginner,
        Amateur,
        Professional,
        Legend
    }

    /// <summary>The 6 kinds of question.</summary>
    public enum QuestionType
    {
        MultipleChoice,
        FindError,
        CorrectModule,
        CorrectLoop,
        CorrectDataStructure,
        QuickQuestion
    }

    /// <summary>Where the player is in the adventure.</summary>
    public enum GameState
    {
        NotStarted,
        Playing,          // answering the questions of a level
        LevelComplete,    // level finished, map reward is shown
        FinalChallenge,   // fixing the Boss Bug's program
        Victory,          // girlfriend saved
        GameOver,         // 5 bugs in the cell, all progress lost
        BadEnding         // too many mistakes in the final challenge
    }
}
