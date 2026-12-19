using Eden.Core;

namespace Eden.Core.Tests;

public class ScorpionTests
{
    private static ProgramFacts Puzzle(int id = 1) => new()
    {
        Kind = "scorpion", Id = id, LineCount = 6,
        Errors = Enumerable.Range(1, 3).Select(i => new ProgramErrorFacts { Line = i, FixCount = 4, CorrectFix = i }).ToList(),
    };

    private static LiveRun Fortress(int count = 18)
    {
        var run = new LiveRun(GameRules.Story, 6);
        for (var id = 1; id <= count; id++)
            Assert.Null(run.Answer(new QuestionFacts { Id = id, RegionId = 6, ChoiceCount = 4 }, 0, 22000).Refused);
        return run;
    }

    [Fact]
    public void Only_the_last_repair_of_each_distinct_program_damages_the_boss()
    {
        var run = Fortress();
        foreach (var id in new[] { 3, 1, 2 })
        {
            var program = Puzzle(id);
            var before = run.Snapshot.ScorpionProgramsCompleted;
            Assert.Null(run.Repair(program, 2, 2, 15000).Refused);
            Assert.Null(run.Repair(program, 1, 1, 15000).Refused);
            Assert.False(run.Snapshot.Ended);
            Assert.Equal(before, run.Snapshot.ScorpionProgramsCompleted);
            Assert.Equal(before + 1, run.Repair(program, 3, 3, 15000).ScorpionProgramsCompleted);
        }
        Assert.True(run.Snapshot.Ended);
        Assert.Equal("won", run.Snapshot.Result);
        Assert.Equal(RejectReasons.TooManyAnswers, run.Repair(Puzzle(4), 1, 1, 3000).Refused);
        var input = run.ToInput(531000);
        var result = RunReplay.Run(input);
        Assert.True(result.Accepted && result.RegionCleared && result.GeneralDefeated);
        Assert.Equal((3, 0, false), (result.ScorpionProgramsCompleted, result.FixerProgramsCompleted, result.FinalProgramFixed));
        Assert.Equal((7450, 880, 237), (result.Score, result.Xp, result.Coins));
        input.ClaimedBugs = 1;
        Assert.Equal(RejectReasons.ReplayMismatch, RunReplay.Run(input).RejectReason);
    }

    [Fact]
    public void The_fight_cannot_start_early_or_switch_programs_mid_repair()
    {
        Assert.Equal(RejectReasons.BadAnswer, Fortress(17).Repair(Puzzle(), 1, 1, 1000).Refused);
        var run = Fortress();
        var shortProgram = Puzzle();
        shortProgram.Errors.RemoveAt(2);
        Assert.Equal(RejectReasons.BadAnswer, run.Repair(shortProgram, 1, 1, 1000).Refused);
        Assert.Null(run.Repair(Puzzle(), 1, 1, 1000).Refused);
        Assert.Equal(RejectReasons.BadAnswer, run.Repair(Puzzle(2), 2, 2, 1000).Refused);
        Assert.Equal(RejectReasons.BadAnswer, run.TimeoutProgram(Puzzle(2), 44000).Refused);
        Assert.Equal(19, run.Count);
        Assert.True(RunReplay.Run(run.ToInput(400000)).Accepted);
    }

    [Theory]
    [InlineData(0, 1)]
    [InlineData(7, -1)]
    [InlineData(4, 0)]
    [InlineData(2, -1)]
    [InlineData(1, 4)]
    public void Invalid_attempts_are_refused(int line, int choice)
    {
        Assert.Equal(RejectReasons.BadAnswer, Fortress().Repair(Puzzle(), line, choice, 3000).Refused);
    }

    [Fact]
    public void A_timeout_restarts_only_the_clock_and_mistakes_use_the_story_cage()
    {
        var run = Fortress();
        var p = Puzzle();
        Assert.Null(run.Repair(p, 1, 1, 15000, usedHint: true).Refused);
        Assert.Equal(1, run.Repair(p, 2, 0, 10000).Bugs);
        Assert.Equal(RejectReasons.BadAnswer, run.TimeoutProgram(p, 18999).Refused);
        Assert.Equal(2, run.TimeoutProgram(p, 20000).Bugs);
        Assert.Equal(RejectReasons.BadAnswer, run.Repair(p, 1, 1, 3000).Refused);
        Assert.Null(run.Repair(p, 2, 2, 20000).Refused);
        Assert.Equal(1, run.Repair(p, 3, 3, 25000).ScorpionProgramsCompleted);
        Assert.Equal(1, run.Repair(Puzzle(2), 1, 1, 5000).Bugs);
        var result = RunReplay.Run(run.ToInput(500000));
        Assert.True(result.Accepted);
        Assert.Equal(1, result.HintsUsed);
        Assert.True(result.Answers[20].TimedOut);
        Assert.Equal(2, result.WrongAnswers);
    }

    [Fact]
    public void A_late_repair_cannot_open_another_attempt_without_a_timeout()
    {
        var run = Fortress();
        var p = Puzzle();
        Assert.Equal(RejectReasons.TooFast, run.Repair(p, 1, 1, 299).Refused);
        Assert.Null(run.Repair(p, 1, 1, 20000).Refused);
        Assert.Equal(RejectReasons.TooSlow, run.Repair(p, 2, 2, 28001).Refused);
        Assert.Null(run.Repair(p, 2, 2, 28000).Refused);
        Assert.Equal(RejectReasons.TooSlow, run.Repair(p, 3, 3, 300).Refused);
        Assert.Equal(1, run.TimeoutProgram(p, 0).Bugs);
        Assert.Equal(1, run.Repair(p, 3, 3, 1000).ScorpionProgramsCompleted);
    }

    [Fact]
    public void Freeze_extends_one_clock_once_and_shield_blocks_one_bug()
    {
        var run = Fortress();
        var p = Puzzle();
        Assert.Null(run.Repair(p, 1, 1, 25000, powerUp: "freeze").Refused);
        Assert.Equal(RejectReasons.PowerUpNotAllowed, run.Repair(p, 2, 2, 10000, powerUp: "freeze").Refused);
        Assert.Equal(0, run.Repair(p, 4, -1, 5000, powerUp: "shield").Bugs);
        Assert.Null(run.Repair(p, 2, 2, 20000).Refused);
        Assert.Equal(1, run.Repair(p, 3, 3, 5000).ScorpionProgramsCompleted);
        var result = RunReplay.Run(run.ToInput(451000));
        Assert.True(result.Accepted);
        Assert.Equal(1, result.PowerUpsUsed["freeze"]);
        Assert.Equal(1, result.PowerUpsUsed["shield"]);
        Assert.Equal(316, result.Answers[18].Points);
    }

    [Fact]
    public void The_fifth_mistake_ends_the_run()
    {
        var run = Fortress();
        for (var i = 1; i <= 5; i++) Assert.Equal(i, run.Repair(Puzzle(), 5, -1, 1000).Bugs);
        Assert.Equal("lost", run.Snapshot.Result);
        Assert.Equal(RejectReasons.TooManyAnswers, run.Repair(Puzzle(), 1, 1, 1000).Refused);
        Assert.True(RunReplay.Run(run.ToInput(401000)).Accepted);
    }
}
