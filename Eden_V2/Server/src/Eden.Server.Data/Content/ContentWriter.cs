using System.Text.Encodings.Web;
using System.Text.Json;

namespace Eden.Server.Data.Content;

/// <summary>Writes question files of version 2, so that a person can read and correct them (code is written as it is, not as \u0027 escapes).</summary>
public static class ContentWriter
{
    private static readonly JsonWriterOptions Options = new() { Indented = true, Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping };

    public static string ToJson(LanguageContent file)
    {
        using var stream = new MemoryStream();
        using (var w = new Utf8JsonWriter(stream, Options))
        {
            w.WriteStartObject();
            w.WriteString("language", file.Language);
            w.WriteStartArray("questions");
            foreach (var q in file.Questions.OrderBy(x => x.Id)) WriteQuestion(w, q);
            w.WriteEndArray();
            if (file.FinalChallenge is { } p) { w.WritePropertyName("finalChallenge"); WriteProgram(w, p, fixer: false); }
            if (file.ScorpionPrograms.Count > 0)
            {
                w.WriteStartArray("scorpionPrograms");
                foreach (var program in file.ScorpionPrograms) WriteProgram(w, program, fixer: false);
                w.WriteEndArray();
            }
            if (file.FixerPrograms.Count > 0)
            {
                w.WriteStartArray("fixerPrograms");
                foreach (var f in file.FixerPrograms) WriteProgram(w, f, fixer: true);
                w.WriteEndArray();
            }
            w.WriteEndObject();
        }
        return System.Text.Encoding.UTF8.GetString(stream.ToArray()) + "\n";
    }

    private static void WriteQuestion(Utf8JsonWriter w, QuestionDef q)
    {
        w.WriteStartObject();
        w.WriteNumber("id", q.Id);
        if (q.Region is { } r) w.WriteNumber("region", r);
        if (q.Topic is { } t) w.WriteString("topic", t);
        w.WriteString("difficulty", ContentCatalog.DifficultyNames.TryGetValue(q.Difficulty, out var d) ? d : q.Difficulty.ToString());
        w.WriteString("type", q.Type);
        w.WriteString("text", q.Text);
        w.WriteString("code", q.Code ?? "");
        if (q.Type == "OrderLines")
        {
            w.WriteStartArray("lines"); foreach (var c in q.Choices) w.WriteStringValue(c); w.WriteEndArray();
            w.WritePropertyName("correctOrder"); w.WriteRawValue(q.CorrectJson);
        }
        else
        {
            w.WriteStartArray("choices"); foreach (var c in q.Choices) w.WriteStringValue(c); w.WriteEndArray();
            w.WritePropertyName("correctIndex"); w.WriteRawValue(q.CorrectJson);
        }
        w.WriteString("hint", q.Hint ?? "");
        w.WriteString("explanation", q.Explanation);
        if (q.Tags.Count > 0) { w.WriteStartArray("tags"); foreach (var tag in q.Tags) w.WriteStringValue(tag); w.WriteEndArray(); }
        w.WriteEndObject();
    }

    private static void WriteProgram(Utf8JsonWriter w, ProgramDef p, bool fixer)
    {
        w.WriteStartObject();
        w.WriteString("title", p.Title);
        w.WriteString("description", p.Description);
        if (fixer) w.WriteString("difficulty", ContentCatalog.DifficultyNames.GetValueOrDefault(p.Difficulty, "Professional"));
        w.WriteStartArray("lines"); foreach (var l in p.Lines) w.WriteStringValue(l); w.WriteEndArray();
        w.WriteStartArray("errors");
        foreach (var e in p.Errors)
        {
            w.WriteStartObject();
            w.WriteNumber("line", e.Line);
            w.WriteStartArray("fixChoices"); foreach (var f in e.FixChoices) w.WriteStringValue(f); w.WriteEndArray();
            w.WriteNumber("correctFixIndex", e.CorrectFixIndex);
            w.WriteString("explanation", e.Explanation);
            w.WriteString("hint", e.Hint);
            w.WriteEndObject();
        }
        w.WriteEndArray();
        if (!fixer) w.WriteString("passcode", p.Passcode);
        w.WriteEndObject();
    }

    /// <summary>Writes one file for each language (python.json, java.json ...).</summary>
    public static void WriteFolder(ContentPackage package, string folder)
    {
        Directory.CreateDirectory(folder);
        foreach (var file in package.Languages)
            File.WriteAllText(Path.Combine(folder, file.Language + ".json"), ToJson(file), new System.Text.UTF8Encoding(false));
    }
}
