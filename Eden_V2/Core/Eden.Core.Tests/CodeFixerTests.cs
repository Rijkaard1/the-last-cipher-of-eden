using Eden.Core;

namespace Eden.Core.Tests;

public class CodeFixerTests
{
    private static ProgramFacts Program(int id = 1, int difficulty = 2) => new()
    {
        Kind = "fixer", Id = id, Difficulty = difficulty, LineCount = 5,
        Errors =
        {
            new ProgramErrorFacts { Line = 2, FixCount = 4, CorrectFix = 3 },
            new ProgramErrorFacts { Line = 5, FixCount = 4, CorrectFix = 1 },
        },
    };

    private static ReplayAnswer Fix(int line = 2, int fix = 3, int id = 1, int ms = 4000) =>
        new() { Program = Program(id), ProgramLine = line, ProgramFix = fix, TimeMs = ms };

    private static ReplayInput Run(params ReplayAnswer[] answers)
    {
        for (int i = 0; i < answers.Length; i++) answers[i].Seq = i + 1;
        return new ReplayInput { Answers = answers.ToList(), Mode = GameRules.CodeFixer, DurationMs = 90000, ClaimedResult = "abandoned" };
    }

    private static void Refused(ReplayInput input, string reason, int seq = 1)
    {
        var result = RunReplay.Run(input);
        Assert.False(result.Accepted);
        Assert.Equal((reason, seq), (result.RejectReason, result.RejectSeq));
    }

    [Theory]
    [InlineData(1, 110, 10)]
    [InlineData(2, 130, 12)]
    [InlineData(3, 150, 14)]
    [InlineData(4, 170, 16)]
    public void A_correct_line_earns_points_and_xp_without_a_timer_or_partial_coins(int difficulty, int points, int xp)
    {
        foreach (var ms in new[] { 300, 60000 })
        {
            var attempt = Fix(ms: ms);
            attempt.Program!.Difficulty = difficulty;
            var result = RunReplay.Run(Run(attempt));
            Assert.True(result.Accepted);
            Assert.Equal((points, xp, 0, 0), (result.Score, result.Xp, result.Coins, result.FixerProgramsCompleted));
            Assert.Equal(points, Assert.Single(result.Answers).Points);
            Assert.Equal(ms < 3000 ? 1 : 0, result.FastCorrect);
        }
    }

    [Fact]
    public void Wrong_fixes_and_sound_lines_reset_the_streak_without_adding_bugs()
    {
        var result = RunReplay.Run(Run(Fix(5, 1), Fix(2, 0), Fix(), Fix(1, -1, 2), Fix(id: 2)));
        Assert.True(result.Accepted);
        Assert.Equal(new[] { 130, 0, 130, 0, 130 }, result.Answers.Select(a => a.Points));
        Assert.Equal((3, 2, 1), (result.CorrectAnswers, result.WrongAnswers, result.LongestStreak));
        Assert.Equal((1, 25, 0), (result.FixerProgramsCompleted, result.Coins, result.BugsAtEnd));
        Assert.All(result.Answers, a => Assert.False(a.BugAdded));
        Assert.False(result.FinalProgramFixed);
    }

    [Fact]
    public void Each_program_must_be_completed_once_without_reusing_a_repaired_line()
    {
        Refused(Run(Fix(), Fix(id: 2)), "bad_answer", 2);
        Refused(Run(Fix(), Fix()), "bad_answer", 2);
        Refused(Run(Fix(), Fix(5, 1), Fix(id: 2), Fix(5, 1, 2), Fix()), "duplicate_question", 5);
    }

    [Theory]
    [InlineData(0, 1)]
    [InlineData(6, -1)]
    [InlineData(1, 0)]
    [InlineData(2, -1)]
    [InlineData(2, 4)]
    public void Invalid_lines_or_choices_are_rejected(int line, int fix) => Refused(Run(Fix(line, fix)), "bad_answer");

    [Fact]
    public void Program_kinds_and_question_modes_are_separate()
    {
        foreach (var kind in new[] { "final", "scorpion" })
        {
            var attempt = Fix();
            attempt.Program!.Kind = kind;
            Refused(Run(attempt), "bad_answer");
        }
        Refused(Run(new ReplayAnswer { Question = new QuestionFacts(), TimeMs = 5000 }), "bad_answer");
        var finale = Run(Fix());
        finale.Mode = "story";
        finale.RegionId = 7;
        Refused(finale, "bad_answer");
    }

    [Fact]
    public void Hints_power_ups_and_impossible_times_are_refused()
    {
        var hint = Fix();
        hint.UsedHint = true;
        Refused(Run(hint), "hint_not_allowed");
        var shield = Fix();
        shield.PowerUp = "shield";
        Refused(Run(shield), "power_up_not_allowed");
        Refused(Run(Fix(ms: 299)), "too_fast");
        Refused(Run(Fix(ms: 95001)), "timeline_impossible");
    }

    [Fact]
    public void The_limit_and_both_end_conditions_are_enforced()
    {
        Refused(Run(Enumerable.Range(1, 81).Select(_ => Fix()).ToArray()), "too_many_answers", 81);
        var mistakes = Run(Fix(2, 0), Fix(2, 0), Fix(2, 0));
        Refused(mistakes, "replay_mismatch", 3);
        Refused(Run(Fix(2, 0), Fix(2, 0), Fix(2, 0), Fix()), "too_many_answers", 4);
        var ten = Enumerable.Range(1, 10).SelectMany(id => new[] { Fix(id: id), Fix(5, 1, id) });
        Refused(Run(ten.Append(Fix(id: 11)).ToArray()), "too_many_answers", 21);
        var early = Run(Fix());
        early.ClaimedResult = "finished";
        Refused(early, "replay_mismatch");
    }

    [Fact]
    public void Live_repairs_match_replay_and_stop_at_ten_programs()
    {
        var live = new LiveRun("code_fixer", 0);
        for (int i = 1; i <= 10; i++)
        {
            var program = Program(i);
            Assert.Null(live.Repair(program, 5, 1, 3000).Refused);
            Assert.Equal("bad_answer", live.Repair(program, 5, 1, 3000).Refused);
            Assert.Null(live.Repair(program, 2, 3, 3000).Refused);
        }
        Assert.True(live.Snapshot.Ended);
        Assert.Equal(("finished", 10, 250), (live.Snapshot.Result, live.Snapshot.FixerProgramsCompleted, live.Snapshot.Coins));
        Assert.Equal("too_many_answers", live.Repair(Program(11), 2, 3, 3000).Refused);
        var result = RunReplay.Run(live.ToInput(60000));
        Assert.True(result.Accepted);
        Assert.Equal(20, result.Answers.Count);
        Assert.Equal((live.Snapshot.Score, live.Snapshot.Xp, live.Snapshot.Coins), (result.Score, result.Xp, result.Coins));
    }
}
