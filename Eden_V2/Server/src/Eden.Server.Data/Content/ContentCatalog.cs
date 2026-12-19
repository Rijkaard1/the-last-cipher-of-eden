namespace Eden.Server.Data.Content;

/// <summary>
/// The fixed names of the content: languages, topics with the region where each is first taught, regions and question types.
/// The same lists are in seed_postgres.sql; a test compares them (so the importer can check a file without a database).
/// </summary>
public static class ContentCatalog
{
    public static readonly IReadOnlyDictionary<string, string> LanguageNames = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
    {
        ["python"] = "python", ["java"] = "java", ["c#"] = "csharp", ["csharp"] = "csharp", ["javascript"] = "javascript", ["typescript"] = "typescript",
        ["php"] = "php", ["c++"] = "cpp", ["cplusplus"] = "cpp", ["cpp"] = "cpp", ["rust"] = "rust", ["sql"] = "sql",
    };

    public static readonly IReadOnlyList<string> LanguageCodes = ["python", "java", "csharp", "javascript", "typescript", "php", "cpp", "rust", "sql"];

    /// <summary>topic code, the region where it is first taught.</summary>
    public static readonly IReadOnlyDictionary<string, int> TopicHomeRegion = new Dictionary<string, int>
    {
        ["printing"] = 0, ["variables"] = 1, ["data_types"] = 1, ["arithmetic"] = 1, ["conditions"] = 2, ["loops"] = 2,
        ["functions"] = 3, ["strings"] = 3, ["collections"] = 3, ["classes"] = 4, ["inheritance"] = 4, ["encapsulation"] = 4,
        ["sorting"] = 5, ["searching"] = 5, ["errors"] = 5, ["data_handling"] = 5, ["debugging"] = 6, ["security"] = 6, ["advanced"] = 6,
        ["sql_select"] = 1, ["sql_order"] = 2, ["sql_functions"] = 3, ["sql_joins"] = 4, ["sql_aggregates"] = 5, ["sql_subqueries"] = 5,
        ["sql_modify"] = 6, ["sql_security"] = 6, ["order_lines"] = 3, ["fixing_code"] = 6,
    };

    /// <summary>The type names of the files, and the names of the database type question_type.</summary>
    public static readonly IReadOnlyDictionary<string, string> TypeToDatabase = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
    {
        ["MultipleChoice"] = "multiple_choice", ["FindError"] = "find_error", ["CorrectModule"] = "correct_module", ["CorrectLoop"] = "correct_loop",
        ["CorrectDataStructure"] = "correct_data_structure", ["QuickQuestion"] = "quick", ["OrderLines"] = "order_lines",
        ["FillBlank"] = "fill_blank", ["PredictOutput"] = "predict_output",
    };

    /// <summary>The marks a question may carry in its "tags" list. close_choices: the answers differ by one letter or symbol (the Typo Moth).</summary>
    public static readonly IReadOnlySet<string> KnownTags = new HashSet<string>(StringComparer.Ordinal) { "close_choices" };

    public static readonly IReadOnlyDictionary<string, string> DatabaseToType = TypeToDatabase.ToDictionary(p => p.Value, p => p.Key);

    public static readonly IReadOnlyDictionary<string, int> DifficultyNumbers = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase)
    {
        ["Beginner"] = 1, ["Amateur"] = 2, ["Professional"] = 3, ["Legend"] = 4,
    };

    public static readonly IReadOnlyDictionary<int, string> DifficultyNames = DifficultyNumbers.ToDictionary(p => p.Value, p => p.Key);
}
