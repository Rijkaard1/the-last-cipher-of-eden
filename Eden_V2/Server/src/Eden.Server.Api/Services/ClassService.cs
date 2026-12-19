using System.Security.Cryptography;
using System.Text;
using Eden.Core;
using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Runs;
using Eden.Server.Data.Social;
using Eden.Server.Domain;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Services;

/// <summary>Classes (section 12.3 of the server design): a teacher makes a class with a fixed set of questions, students join with a code.</summary>
public sealed class ClassService(DatabaseGate gate, LanguageAccess languages, BankProvider bank, TimeProvider clock, IOptions<RateLimitOptions> limits)
{
    // wrong class codes: a code has 6 characters, so guessing is limited like a wrong password
    private readonly FailureThrottle _wrongCodes = new(limits.Value.WrongClassCodesPer10Minutes, TimeSpan.FromMinutes(10), clock);

    private ClassStore Store => new(gate.Require());

    public async Task<ClassBody> CreateAsync(PlayerRow teacher, ClassCreateRequest r)
    {
        if (teacher.Role is not ("teacher" or "admin")) throw new ApiException(new(403, PlayerErrorCodes.Forbidden, "Only a teacher can make a class."));
        var f = new Dictionary<string, string>();
        var name = r.Name?.Trim() ?? "";
        if (name.Length is < 1 or > 60) f["name"] = "Use 1 to 60 characters.";
        if (string.IsNullOrWhiteSpace(r.Language)) f["language"] = "This field is required.";
        if (r.RegionFrom is not (>= 1 and <= 6)) f["regionFrom"] = "Use 1 to 6.";
        if (r.RegionTo is not (>= 1 and <= 6)) f["regionTo"] = "Use 1 to 6.";
        else if (r.RegionFrom is >= 1 and <= 6 && r.RegionFrom > r.RegionTo) f["regionTo"] = "The last chapter cannot be before the first.";
        var count = r.QuestionCount ?? GameRules.DefaultClassQuestions;
        if (count < GameRules.MinClassQuestions || count > GameRules.MaxClassQuestions) f["questionCount"] = $"Use {GameRules.MinClassQuestions} to {GameRules.MaxClassQuestions}.";
        if (r.Deadline is { } deadline && deadline <= clock.GetUtcNow()) f["deadline"] = "The deadline must be in the future.";
        if (f.Count > 0) throw ApiException.Validation("The request was refused.", f);

        var language = await languages.RequireAsync(r.Language);
        var theBank = await bank.GetAsync();
        var seed = BitConverter.ToInt64(RandomNumberGenerator.GetBytes(8));
        var picked = theBank.ActiveByRegion.TryGetValue(language, out var byRegion)
            ? QuestionSets.Spread(byRegion, QuestionSets.ClassRegions(r.RegionFrom!.Value, r.RegionTo!.Value), count, seed)
            : new List<int>();
        if (picked.Count < count)
            throw new ApiException(new(422, "not_enough_questions", "The chosen chapters do not have enough questions yet. Choose more chapters or fewer questions."));

        var id = await Store.CreateAsync(new NewClass
        {
            TeacherId = teacher.Id, Name = name, Language = language, RegionFrom = r.RegionFrom!.Value, RegionTo = r.RegionTo!.Value, QuestionCount = count,
            Deadline = r.Deadline, QuestionIds = picked.Select(src => theBank.Questions[(language, src)].DbId).ToArray(),
        }, ClassCodes.Generate);
        return await ToBodyAsync((await Store.FindAsync(id, teacher.Id))!, teacher.Id);
    }

    public async Task<IReadOnlyList<ClassBody>> ListAsync(PlayerRow me)
    {
        var rows = await Store.ListAsync(me.Id);
        var result = new List<ClassBody>();
        foreach (var row in rows) result.Add(await ToBodyAsync(row, me.Id));
        return result;
    }

    public async Task<ClassBody> GetAsync(PlayerRow me, Guid id)
    {
        var row = await Store.FindAsync(id, me.Id) ?? throw ApiException.NotFound("There is no class with this id.");
        if (row.TeacherId != me.Id && !row.IsMember) throw new ApiException(new(403, PlayerErrorCodes.Forbidden, "This class belongs to other players."));
        return await ToBodyAsync(row, me.Id);
    }

    public async Task<ClassBody> JoinAsync(PlayerRow me, string? codeText)
    {
        if (_wrongCodes.RetryAfter(me.Id.ToString()) is { } wait) throw new ApiException(new(429, PlayerErrorCodes.RateLimited, "Too many wrong codes.", RetryAfterSeconds: wait));
        var code = ClassCodes.Normalize(codeText);
        var row = ClassCodes.IsValid(code) ? await Store.FindByCodeAsync(code, me.Id) : null;
        if (row is null)
        {
            _wrongCodes.Record(me.Id.ToString());
            throw ApiException.NotFound("There is no class with this code.");
        }
        if (row.Closed) throw new ApiException(new(410, "class_closed", "This class is closed."));
        if (row.TeacherId == me.Id) throw new ApiException(new(409, "own_class", "The teacher of a class cannot join it as a student."));

        var joined = await Store.JoinAsync(row.Id, me.Id);
        List<NewAchievementBody>? earned = null;
        if (joined)
        {
            // Teacher's Pet: the first class that a player joins
            var granted = await GrantClassJoinedAsync(me.Id);
            if (granted.Count > 0) earned = granted;
        }
        var fresh = (await Store.FindAsync(row.Id, me.Id))!;
        return (await ToBodyAsync(fresh, me.Id)) with { NewAchievements = earned };
    }

    private async Task<List<NewAchievementBody>> GrantClassJoinedAsync(Guid playerId)
    {
        await using var conn = await gate.Require().OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        await AchievementStore.AddCountersAsync(conn, tx, playerId, new Dictionary<string, long> { [Counters.ClassesJoined] = 1 });
        var granted = await AchievementStore.GrantAsync(conn, tx, playerId, null);
        await tx.CommitAsync();
        return granted.Select(a => new NewAchievementBody(a.Code, a.Name, a.CoinReward)).ToList();
    }

    public async Task LeaveAsync(PlayerRow me, Guid id)
    {
        if (await Store.FindAsync(id, me.Id) is null) throw ApiException.NotFound("There is no class with this id.");
        await Store.LeaveAsync(id, me.Id);
    }

    public async Task CloseAsync(PlayerRow me, Guid id)
    {
        await RequireTeacherAsync(me, id);
        await Store.CloseAsync(id);
    }

    public async Task<ClassResultsBody> ResultsAsync(PlayerRow me, Guid id)
    {
        await RequireTeacherAsync(me, id);
        var students = await Store.StudentsAsync(id);
        var hard = await Store.HardQuestionsAsync(id);
        return new ClassResultsBody(students.Select(s => new StudentBody(s.Name, s.Runs, s.BestScore, s.Answers, s.CorrectAnswers, s.AccuracyPercent)).ToList(),
            hard.Select(h => new HardQuestionBody(h.QuestionId, h.Text, h.Answers, h.CorrectPercent)).ToList());
    }

    /// <summary>The results as a CSV file (the names are letters, digits and underscores, but a cell is quoted and defused anyway).</summary>
    public async Task<(string Name, string Csv)> ExportAsync(PlayerRow me, Guid id)
    {
        var row = await RequireTeacherAsync(me, id);
        var students = await Store.StudentsAsync(id);
        var csv = new StringBuilder("name,runs,best_score,answers,correct_answers,accuracy_percent\r\n");
        foreach (var s in students)
            csv.Append(Cell(s.Name)).Append(',').Append(s.Runs).Append(',').Append(s.BestScore).Append(',').Append(s.Answers).Append(',').Append(s.CorrectAnswers).Append(',')
               .Append(s.AccuracyPercent?.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture) ?? "").Append("\r\n");
        return ("class-" + row.Code + ".csv", csv.ToString());
    }

    private static string Cell(string text)
    {
        // a spreadsheet runs a cell that starts with = + - @ as a formula
        if (text.Length > 0 && "=+-@\t\r".Contains(text[0])) text = "'" + text;
        return text.AsSpan().IndexOfAny(",\"\r\n") >= 0 ? "\"" + text.Replace("\"", "\"\"") + "\"" : text;
    }

    private async Task<ClassRow> RequireTeacherAsync(PlayerRow me, Guid id)
    {
        var row = await Store.FindAsync(id, me.Id) ?? throw ApiException.NotFound("There is no class with this id.");
        if (row.TeacherId != me.Id) throw new ApiException(new(403, PlayerErrorCodes.Forbidden, "Only the teacher of the class can do this."));
        return row;
    }

    private async Task<ClassBody> ToBodyAsync(ClassRow c, Guid me)
    {
        var theBank = await bank.GetAsync();
        var teacher = c.TeacherId == me;
        return new ClassBody(c.Id, c.Code, c.Name, c.Language, c.RegionFrom, c.RegionTo, c.QuestionCount, c.Deadline, c.Closed,
            c.QuestionIds.Select(id => theBank.SourceIdOf[id]).ToList(), c.Members, teacher ? "teacher" : "student", c.TeacherName,
            teacher ? null : c.MyRuns, teacher ? null : c.MyBestScore);
    }
}
