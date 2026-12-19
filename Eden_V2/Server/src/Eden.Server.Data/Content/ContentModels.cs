namespace Eden.Server.Data.Content;

/// <summary>One question as it is written in a question file (Appendix A of the Game Design Document, and the format of version 1).</summary>
public sealed class QuestionDef
{
    public int Id { get; set; }                     // the number inside the file of the language (source_id in the database)
    public string Language { get; set; } = "";      // the code: python, java, csharp, ...
    public int? Region { get; set; }                // 0 to 6; empty in a file of version 1
    public string? Topic { get; set; }              // a topic code; empty in a file of version 1
    public int Difficulty { get; set; } = 1;        // 1 to 4 (version 1: Beginner, Amateur, Professional, Legend)
    public string Type { get; set; } = "";          // MultipleChoice, FindError, CorrectModule, CorrectLoop, CorrectDataStructure, QuickQuestion, OrderLines, FillBlank, PredictOutput
    public string Text { get; set; } = "";
    public string? Code { get; set; }
    /// <summary>The answers; for OrderLines the lines in the order that they are shown.</summary>
    public List<string> Choices { get; set; } = [];
    /// <summary>JSON: the index of the right answer (for example 1), or the right order of the lines (for example [2,1,0]).</summary>
    public string CorrectJson { get; set; } = "0";
    public string? Hint { get; set; }
    public string Explanation { get; set; } = "";
    /// <summary>Marks from <see cref="ContentCatalog.KnownTags"/>, for example close_choices. Empty for most questions.</summary>
    public List<string> Tags { get; set; } = [];
}

public sealed record ProgramError(int Line, List<string> FixChoices, int CorrectFixIndex, string Explanation, string Hint);

/// <summary>A repair program for the finale, Chapter 6 or Code Fixer.</summary>
public sealed class ProgramDef
{
    public string Language { get; set; } = "";
    public string Title { get; set; } = "";
    public string Description { get; set; } = "";
    public List<string> Lines { get; set; } = [];
    public List<ProgramError> Errors { get; set; } = [];
    public string Passcode { get; set; } = "";
    /// <summary>1 (Beginner) to 4 (Legend). Code Fixer programs only; final and Scorpion programs use 3 internally.</summary>
    public int Difficulty { get; set; } = 3;
}

public sealed class LanguageContent
{
    public string Language { get; set; } = "";
    public string FileName { get; set; } = "";
    public List<QuestionDef> Questions { get; set; } = [];
    public ProgramDef? FinalChallenge { get; set; }
    public List<ProgramDef> ScorpionPrograms { get; set; } = [];
    /// <summary>The Code Fixer programs ("fixerPrograms"): shorter programs with one to three wrong lines and no passcode.</summary>
    public List<ProgramDef> FixerPrograms { get; set; } = [];
}

public sealed record ContentIssue(bool IsError, string Where, string Message)
{
    public override string ToString() => (IsError ? "ERROR   " : "warning ") + Where + ": " + Message;
}

public sealed class ContentPackage
{
    public List<LanguageContent> Languages { get; } = [];
    public List<ContentIssue> Issues { get; } = [];
    public bool HasErrors => Issues.Any(i => i.IsError);
    public int QuestionCount => Languages.Sum(l => l.Questions.Count);
}

/// <summary>Content/manifest.json: the content version of the folder, and the languages that are released (open to players).</summary>
public sealed class ContentManifest
{
    public int ContentVersion { get; set; } = 1;
    public string Note { get; set; } = "";
    public List<string> ReleasedLanguages { get; set; } = [];
}
