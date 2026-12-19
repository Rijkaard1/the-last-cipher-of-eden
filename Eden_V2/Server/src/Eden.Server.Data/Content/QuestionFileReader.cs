using System.Text.Json;
using System.Text.RegularExpressions;

namespace Eden.Server.Data.Content;

/// <summary>
/// Reads and checks the question files. It collects every problem (it does not stop at the first), so one run shows all that must be fixed.
/// A file of version 2 must have a region and a topic for every question; with <c>legacy</c> they may be missing (the files of version 1).
/// </summary>
public static partial class QuestionFileReader
{
    /// <summary>The longest Code Fixer program that fits the screen of the game.</summary>
    public const int MaxFixerLines = 14;

    [GeneratedRegex(@"\b(?:don't|doesn't|didn't|can't|won't|isn't|aren't|wasn't|weren't|haven't|hasn't|shouldn't|couldn't|wouldn't|you're|we're|they're|you've|we've|they've|you'll|we'll|it's|let's|that's)\b", RegexOptions.IgnoreCase)]
    private static partial Regex Contraction();

    public static ContentPackage ReadFolder(string folder, bool legacy = false)
    {
        var package = new ContentPackage();
        if (!Directory.Exists(folder))
        {
            package.Issues.Add(new(true, folder, "The folder does not exist."));
            return package;
        }
        foreach (var path in Directory.GetFiles(folder, "*.json").OrderBy(p => p, StringComparer.Ordinal))
        {
            if (Path.GetFileName(path).Equals("manifest.json", StringComparison.OrdinalIgnoreCase)) continue;
            ReadJson(File.ReadAllText(path), Path.GetFileName(path), package, legacy);
        }
        if (package.Languages.Count == 0 && !package.HasErrors) package.Issues.Add(new(true, folder, "The folder has no question files."));
        var duplicates = package.Languages.GroupBy(l => l.Language).Where(g => g.Count() > 1).Select(g => g.Key);
        foreach (var d in duplicates) package.Issues.Add(new(true, d, "Two files hold the language " + d + "."));
        return package;
    }

    public static ContentPackage ReadFile(string path, bool legacy = false)
    {
        var package = new ContentPackage();
        ReadJson(File.ReadAllText(path), Path.GetFileName(path), package, legacy);
        return package;
    }

    public static void ReadJson(string json, string fileName, ContentPackage package, bool legacy)
    {
        JsonDocument document;
        try { document = JsonDocument.Parse(json); }
        catch (JsonException e) { package.Issues.Add(new(true, fileName, "The file is not valid JSON: " + e.Message)); return; }

        using (document)
        {
            var root = document.RootElement;
            if (root.ValueKind != JsonValueKind.Object) { package.Issues.Add(new(true, fileName, "The file must hold one JSON object.")); return; }

            var name = Str(root, "language");
            // the field "language" decides; the name of the file is used only when the field is missing
            var code = name is not null ? (ContentCatalog.LanguageNames.TryGetValue(name, out var c) ? c : null)
                     : ContentCatalog.LanguageNames.TryGetValue(Path.GetFileNameWithoutExtension(fileName), out var c2) ? c2 : null;
            if (code is null) { package.Issues.Add(new(true, fileName, $"The language '{name}' is not known.")); return; }

            var file = new LanguageContent { Language = code, FileName = fileName };
            if (!root.TryGetProperty("questions", out var questions) || questions.ValueKind != JsonValueKind.Array)
            {
                package.Issues.Add(new(true, fileName, "The array \"questions\" is missing."));
                return;
            }
            var seen = new HashSet<int>();
            foreach (var element in questions.EnumerateArray())
            {
                var q = ReadQuestion(element, code, fileName, legacy, package);
                if (q is null) continue;
                if (!seen.Add(q.Id)) { package.Issues.Add(new(true, $"{fileName} #{q.Id}", "This id is used twice.")); continue; }
                file.Questions.Add(q);
            }
            if (root.TryGetProperty("finalChallenge", out var fc) && fc.ValueKind == JsonValueKind.Object)
                file.FinalChallenge = ReadProgram(fc, code, fileName, package, "final");
            ReadPrograms("fixer", file.FixerPrograms);
            ReadPrograms("scorpion", file.ScorpionPrograms);

            void ReadPrograms(string kind, List<ProgramDef> destination)
            {
                if (!root.TryGetProperty(kind + "Programs", out var programs)) return;
                if (programs.ValueKind != JsonValueKind.Array)
                {
                    package.Issues.Add(new(true, fileName, $"{kind}Programs must be an array."));
                    return;
                }
                var titles = new HashSet<string>();
                foreach (var element in programs.EnumerateArray())
                {
                    if (element.ValueKind != JsonValueKind.Object)
                    {
                        package.Issues.Add(new(true, fileName, $"Each {kind} program must be an object."));
                        continue;
                    }
                    var program = ReadProgram(element, code, fileName, package, kind);
                    if (program is null) continue;
                    if (!titles.Add(program.Title)) { package.Issues.Add(new(true, $"{fileName} {kind} program '{program.Title}'", "This title is used twice.")); continue; }
                    destination.Add(program);
                }
            }
            package.Languages.Add(file);
        }
    }

    private static QuestionDef? ReadQuestion(JsonElement e, string language, string fileName, bool legacy, ContentPackage package)
    {
        var id = e.TryGetProperty("id", out var idEl) && idEl.TryGetInt32(out var i) ? i : 0;
        var where = $"{fileName} #{id}";
        var errors = 0;
        void Error(string message) { package.Issues.Add(new(true, where, message)); errors++; }
        void Warn(string message) => package.Issues.Add(new(false, where, message));

        if (id < 1) Error("The id must be a number of 1 or more.");

        var type = Str(e, "type") ?? "";
        if (!ContentCatalog.TypeToDatabase.ContainsKey(type)) Error($"The type '{type}' is not supported.");
        type = ContentCatalog.TypeToDatabase.Keys.FirstOrDefault(k => k.Equals(type, StringComparison.OrdinalIgnoreCase)) ?? type;

        var q = new QuestionDef
        {
            Id = id, Language = language, Type = type, Text = Str(e, "text")?.Trim() ?? "", Explanation = Str(e, "explanation")?.Trim() ?? "",
            Code = NullIfEmpty(Str(e, "code")), Hint = NullIfEmpty(Str(e, "hint")),
        };

        if (q.Text.Length == 0) Error("The text of the question is empty.");
        if (q.Text.Length > 600) Error("The text is longer than 600 characters.");
        if (q.Explanation.Length == 0) Error("Every question needs an explanation.");
        if (q.Code is { Length: > 3000 }) Error("The code is longer than 3000 characters.");

        // difficulty: a name of version 1 or a number
        if (e.TryGetProperty("difficulty", out var d))
        {
            if (d.ValueKind == JsonValueKind.Number && d.TryGetInt32(out var n) && n is >= 1 and <= 5) q.Difficulty = n;
            else if (d.ValueKind == JsonValueKind.String && ContentCatalog.DifficultyNumbers.TryGetValue(d.GetString()!, out var n2)) q.Difficulty = n2;
            else Error("The difficulty must be 1 to 5 or Beginner, Amateur, Professional or Legend.");
        }

        // region and topic
        if (e.TryGetProperty("region", out var r) && r.ValueKind == JsonValueKind.Number && r.TryGetInt32(out var region))
        {
            if (region is < 0 or > 6) Error("The region must be 0 to 6.");
            q.Region = region;
        }
        q.Topic = NullIfEmpty(Str(e, "topic"));
        if (!legacy)
        {
            if (q.Region is null) Error("The region is missing.");
            if (q.Topic is null) Error("The topic is missing.");
        }
        if (q.Topic is not null)
        {
            if (!ContentCatalog.TopicHomeRegion.ContainsKey(q.Topic)) Error($"The topic '{q.Topic}' is not known.");
            else if (q.Topic.StartsWith("sql_", StringComparison.Ordinal) != (language == "sql") && q.Topic.StartsWith("sql_", StringComparison.Ordinal))
                Error("A topic that begins with sql_ can be used only in the SQL file.");
        }

        // the answers
        if (q.Type == "OrderLines")
        {
            q.Choices = Strings(e, "lines");
            if (q.Choices.Count is < 3 or > 8) Error("OrderLines needs 3 to 8 lines.");
            var order = e.TryGetProperty("correctOrder", out var o) && o.ValueKind == JsonValueKind.Array ? o.EnumerateArray().Select(x => x.TryGetInt32(out var v) ? v : -1).ToList() : [];
            if (order.Count != q.Choices.Count || !order.OrderBy(x => x).SequenceEqual(Enumerable.Range(0, q.Choices.Count)))
                Error("correctOrder must hold every number from 0 to " + (q.Choices.Count - 1) + " once.");
            q.CorrectJson = "[" + string.Join(",", order) + "]";
        }
        else
        {
            q.Choices = Strings(e, "choices");
            if (q.Choices.Count is < 2 or > 6) Error("A question needs 2 to 6 choices.");
            if (q.Choices.Any(string.IsNullOrWhiteSpace)) Error("A choice is empty.");
            if (q.Choices.Select(x => x.Trim()).Distinct().Count() != q.Choices.Count) Error("Two choices are the same.");
            var index = e.TryGetProperty("correctIndex", out var ci) && ci.TryGetInt32(out var cv) ? cv : -1;
            if (index < 0 || index >= q.Choices.Count) Error("correctIndex does not point to a choice.");
            q.CorrectJson = index.ToString();
        }

        // marks on the question (the plan: close_choices for the Typo Moth)
        if (e.TryGetProperty("tags", out var tags))
        {
            if (tags.ValueKind != JsonValueKind.Array) Error("tags must be a list of text.");
            else
                foreach (var tag in tags.EnumerateArray())
                {
                    var name = tag.ValueKind == JsonValueKind.String ? tag.GetString()! : "";
                    if (!ContentCatalog.KnownTags.Contains(name)) Error($"The tag '{name}' is not known.");
                    else if (q.Tags.Contains(name)) Error($"The tag '{name}' is written twice.");
                    else q.Tags.Add(name);
                }
            if (q.Tags.Contains("close_choices") && q.Type == "OrderLines") Error("close_choices does not fit OrderLines (it has no choices).");
        }

        // formal English (a warning, because a quoted word of a program may be allowed)
        foreach (var field in new[] { q.Text, q.Explanation, q.Hint ?? "" }.Concat(q.Choices))
            if (Contraction().Match(field) is { Success: true } m) { Warn($"The text has a contraction ('{m.Value}'); the game text must be formal English."); break; }

        return errors > 0 ? null : q;
    }

    /// <summary>Scorpion shares the final passcode rule and the Code Fixer choice and feedback rules.</summary>
    private static ProgramDef? ReadProgram(JsonElement e, string language, string fileName, ContentPackage package, string kind)
    {
        var fixer = kind == "fixer";
        var where = kind == "final" ? fileName + " finalChallenge" : $"{fileName} {kind} program '{Str(e, "title")}'";
        var p = new ProgramDef
        {
            Language = language, Title = Str(e, "title")?.Trim() ?? "", Description = Str(e, "description")?.Trim() ?? "",
            Lines = Strings(e, "lines"), Passcode = Str(e, "passcode")?.Trim() ?? "",
        };
        if (fixer)
        {
            var name = Str(e, "difficulty") ?? "";
            p.Difficulty = ContentCatalog.DifficultyNumbers.TryGetValue(name, out var level) ? level : 0;
        }
        var before = package.Issues.Count(i => i.IsError);
        void Error(string m) => package.Issues.Add(new(true, where, m));
        if (p.Title.Length == 0) Error("The title is empty.");
        if (!fixer && p.Passcode.Length == 0) Error("The passcode is empty.");
        if (fixer && p.Passcode.Length > 0) Error("A Code Fixer program has no passcode.");
        if (fixer && p.Difficulty == 0) Error("The difficulty must be Beginner, Amateur, Professional or Legend.");
        if (kind == "scorpion" && e.TryGetProperty("difficulty", out _)) Error("A Scorpion program has no difficulty.");
        if (kind != "final" && p.Description.Length == 0) Error("The description is empty.");
        if (p.Lines.Count < 3) Error("The program needs at least 3 lines.");
        if (fixer && p.Lines.Count > MaxFixerLines) Error($"A Code Fixer program has at most {MaxFixerLines} lines.");
        if (e.TryGetProperty("errors", out var errs) && errs.ValueKind == JsonValueKind.Array)
        {
            var lines = new HashSet<int>();
            foreach (var x in errs.EnumerateArray())
            {
                if (x.ValueKind != JsonValueKind.Object) { Error("A line repair must be an object."); continue; }
                var line = x.TryGetProperty("line", out var l) && l.ValueKind == JsonValueKind.Number && l.TryGetInt32(out var lv) ? lv : 0;
                var fixes = Strings(x, "fixChoices");
                var correct = x.TryGetProperty("correctFixIndex", out var c) && c.ValueKind == JsonValueKind.Number && c.TryGetInt32(out var cv) ? cv : -1;
                if (line < 1 || line > p.Lines.Count) Error($"An error points to line {line}, which is not in the program.");
                else if (!lines.Add(line)) Error($"Line {line} has two errors.");
                if (fixes.Count < 2) Error($"Line {line} needs at least 2 fix choices.");
                if (correct < 0 || correct >= fixes.Count) Error($"Line {line}: correctFixIndex does not point to a fix.");
                p.Errors.Add(new ProgramError(line, fixes, correct, Str(x, "explanation") ?? "", Str(x, "hint") ?? ""));
            }
        }
        if (!fixer && p.Errors.Count < 3) Error("The program needs at least 3 wrong lines.");
        if (fixer && p.Errors.Count is < 1 or > 3) Error("A Code Fixer program needs 1 to 3 wrong lines.");
        if (kind != "final")
            foreach (var x in p.Errors)
            {
                if (kind == "scorpion" && x.FixChoices.Any(choice => string.IsNullOrWhiteSpace(choice) || choice.Contains('\n') || choice.Contains('\r')))
                    Error($"Line {x.Line} needs single-line fixes.");
                if (x.FixChoices.Count != 4) Error($"Line {x.Line} needs exactly 4 fix choices.");
                if (x.FixChoices.Distinct().Count() != x.FixChoices.Count) Error($"Line {x.Line} has two fix choices that are the same.");
                if (x.Line >= 1 && x.Line <= p.Lines.Count && x.FixChoices.Contains(p.Lines[x.Line - 1])) Error($"Line {x.Line}: a fix choice is the wrong line itself.");
                if (string.IsNullOrWhiteSpace(x.Hint) || string.IsNullOrWhiteSpace(x.Explanation)) Error($"Line {x.Line} needs a hint and an explanation.");
                foreach (var field in new[] { x.Explanation, x.Hint, p.Description })
                    if (Contraction().Match(field) is { Success: true } m) { package.Issues.Add(new(false, where, $"The text has a contraction ('{m.Value}'); the game text must be formal English.")); break; }
            }
        return package.Issues.Count(i => i.IsError) > before ? null : p;
    }

    private static string? Str(JsonElement e, string name) => e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : null;
    private static string? NullIfEmpty(string? s) => string.IsNullOrWhiteSpace(s) ? null : s;
    private static List<string> Strings(JsonElement e, string name) =>
        e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.Array ? v.EnumerateArray().Select(x => x.ValueKind == JsonValueKind.String ? x.GetString() ?? "" : "").ToList() : [];
}
