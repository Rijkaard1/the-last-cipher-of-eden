using System.Text.Json;
using Eden.Core;

namespace Eden.Core.Tests;

/// <summary>
/// Runs every file of Core/fixtures: a run goes in, and the points, XP, coins, Bugs and the reason of a rejection come out. The numbers of the files were
/// worked out by hand (the working is in the "note" of each file). The game's tests run the very same files, so the game and the server cannot disagree.
/// </summary>
public class FixtureTests
{
    private static readonly string Folder = Path.Combine(AppContext.BaseDirectory, "fixtures");

    public static IEnumerable<object[]> Names() => Directory.GetFiles(Folder, "*.json").Select(p => new object[] { Path.GetFileNameWithoutExtension(p) }).OrderBy(x => (string)x[0]);

    public static ReplayInput Load(JsonElement f)
    {
        var questions = new Dictionary<int, QuestionFacts>();
        if (f.TryGetProperty("questions", out var qs))
            foreach (var q in qs.EnumerateArray())
            {
                var facts = new QuestionFacts { Id = q.GetProperty("id").GetInt32(), RegionId = q.GetProperty("region").GetInt32(), ChoiceCount = q.GetProperty("choices").GetInt32(), CorrectIndex = q.GetProperty("correct").GetInt32() };
                questions[facts.Id] = facts;
            }
        var programs = new Dictionary<int, ProgramFacts>();
        if (f.TryGetProperty("programs", out var ps))
            foreach (var p in ps.EnumerateArray())
                programs[p.GetProperty("id").GetInt32()] = new ProgramFacts
                {
                    Kind = p.TryGetProperty("kind", out var kind) ? kind.GetString()! : "final",
                    Difficulty = p.TryGetProperty("difficulty", out var difficulty) ? difficulty.GetInt32() : 1,
                    Id = p.GetProperty("id").GetInt32(), LineCount = p.GetProperty("lines").GetInt32(),
                    Errors = p.GetProperty("errors").EnumerateArray().Select(e => new ProgramErrorFacts { Line = e.GetProperty("line").GetInt32(), FixCount = e.GetProperty("fixes").GetInt32(), CorrectFix = e.GetProperty("correct").GetInt32() }).ToList(),
                };

        var input = new ReplayInput
        {
            Mode = f.GetProperty("mode").GetString()!, RegionId = f.GetProperty("region").GetInt32(), Band = f.GetProperty("band").GetInt32(),
            ClaimedResult = f.GetProperty("claimedResult").GetString()!, DurationMs = f.GetProperty("durationMs").GetInt64(), ClaimedFlies = f.GetProperty("claimedFlies").GetInt32(),
            ClaimedBugs = f.TryGetProperty("claimedBugs", out var cb) ? cb.GetInt32() : null,
            PoolSize = f.TryGetProperty("poolSize", out var pool) ? pool.GetInt32() : int.MaxValue,
            ExpectedQuestions = f.TryGetProperty("expectedQuestions", out var expected) ? expected.GetInt32() : 0,
        };
        var seq = 0;
        foreach (var a in f.GetProperty("answers").EnumerateArray())
        {
            var answer = new ReplayAnswer { Seq = a.TryGetProperty("seq", out var s) ? s.GetInt32() : ++seq, TimeMs = a.GetProperty("timeMs").GetInt32() };
            if (a.TryGetProperty("seq", out _)) seq = answer.Seq;
            if (a.TryGetProperty("q", out var q)) { answer.Question = questions[q.GetInt32()]; answer.GivenIndex = a.GetProperty("given").GetInt32(); }
            if (a.TryGetProperty("p", out var p)) { answer.Program = programs[p.GetInt32()]; answer.ProgramLine = a.GetProperty("line").GetInt32(); answer.ProgramFix = a.GetProperty("fix").GetInt32(); }
            answer.UsedHint = a.TryGetProperty("hint", out var h) && h.GetBoolean();
            answer.PowerUp = a.TryGetProperty("powerUp", out var pu) ? pu.GetString() : null;
            input.Answers.Add(answer);
        }
        return input;
    }

    [Fact]
    public void There_are_fixtures() => Assert.True(Names().Count() >= 45);

    [Theory]
    [MemberData(nameof(Names))]
    public void The_replay_gives_the_numbers_of_the_file(string name)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(Path.Combine(Folder, name + ".json")));
        var expect = doc.RootElement.GetProperty("expect");
        var result = RunReplay.Run(Load(doc.RootElement));

        Assert.Equal(expect.GetProperty("accepted").GetBoolean(), result.Accepted);
        if (!result.Accepted)
        {
            Assert.Equal(expect.GetProperty("rejectReason").GetString(), result.RejectReason);
            Assert.Equal(expect.GetProperty("rejectSeq").GetInt32(), result.RejectSeq);
            return;
        }
        Assert.Equal(expect.GetProperty("result").GetString(), result.Result);
        Assert.Equal(expect.GetProperty("score").GetInt32(), result.Score);
        Assert.Equal(expect.GetProperty("xp").GetInt32(), result.Xp);
        Assert.Equal(expect.GetProperty("coins").GetInt32(), result.Coins);
        Assert.Equal(expect.GetProperty("bugs").GetInt32(), result.BugsAtEnd);
    }
}
