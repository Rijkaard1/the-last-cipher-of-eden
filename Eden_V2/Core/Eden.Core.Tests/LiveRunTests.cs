using Eden.Core;

namespace Eden.Core.Tests;

public class LiveRunTests
{
    private static QuestionFacts Q(int id, int region = 1) => new() { Id = id, RegionId = region, ChoiceCount = 4, CorrectIndex = 1 };

    [Fact]
    public void A_new_run_has_nothing_and_a_right_answer_scores_as_the_server_would_score_it()
    {
        var run = new LiveRun("story", 1);
        Assert.Equal((0, 0, 0, "abandoned", false), (run.Snapshot.Score, run.Snapshot.Bugs, run.Count, run.Snapshot.Result, run.Snapshot.Ended));
        var s = run.Answer(Q(1), 1, 40000);   // right, at the time limit of chapter 1 (40 s): 100 points and a streak bonus of 10
        Assert.Equal((110, 1, true), (s.Score, s.Streak, s.LastCorrect));
        Assert.Null(s.Refused);
    }

    [Fact]
    public void A_wrong_answer_puts_a_Bug_in_the_cage_and_three_right_answers_take_it_out()
    {
        var run = new LiveRun("story", 1);
        Assert.Equal((1, 0), (run.Answer(Q(1), 0, 10000).Bugs, run.Snapshot.Streak));
        run.Answer(Q(2), 1, 10000); run.Answer(Q(3), 1, 10000);
        Assert.Equal(1, run.Snapshot.Bugs);
        Assert.Equal(0, run.Answer(Q(4), 1, 10000).Bugs);
    }

    [Fact]
    public void The_fifth_Bug_ends_the_run_and_nothing_more_is_taken()
    {
        var run = new LiveRun("story", 1);
        for (var i = 1; i <= 5; i++) run.Answer(Q(i), 0, 10000);
        Assert.Equal(("lost", true, 5), (run.Snapshot.Result, run.Snapshot.Ended, run.Snapshot.Bugs));
        var after = run.Answer(Q(6), 1, 10000);
        Assert.Equal((5, RejectReasons.TooManyAnswers), (run.Count, after.Refused));
    }

    [Fact]
    public void An_answer_that_the_rules_refuse_is_not_added()
    {
        var run = new LiveRun("story", 1);
        Assert.Equal(RejectReasons.TooFast, run.Answer(Q(1), 1, 100).Refused);          // nobody reads a question in 0.1 s
        Assert.Equal(RejectReasons.TooSlow, run.Answer(Q(1), 1, 60000).Refused);        // after the limit and 3 seconds
        Assert.Equal(RejectReasons.BadAnswer, run.Answer(Q(1), 7, 5000).Refused);       // a choice that does not exist
        Assert.Equal(RejectReasons.WrongRegion, run.Answer(Q(1, 2), 1, 5000).Refused);  // a question of another chapter
        Assert.Equal(0, run.Count);
        Assert.Equal(0, run.Snapshot.Score);
    }

    [Fact]
    public void A_time_that_ran_out_is_a_wrong_answer()
    {
        var run = new LiveRun("story", 1);
        var s = run.Answer(Q(1), -1, 40000);
        Assert.Equal((1, 0, 1), (s.Bugs, s.Score, s.WrongAnswers));
    }

    [Fact]
    public void Six_answers_make_a_stage_and_the_server_agrees_with_what_the_game_showed()
    {
        var run = new LiveRun("story", 1);
        for (var i = 1; i <= 6; i++) run.Answer(Q(i), i == 3 ? 0 : 1, 12000);   // one wrong answer in the stage
        var shown = run.Snapshot;
        Assert.Equal(1, shown.StagesCleared);
        var server = RunReplay.Run(run.ToInput(120000));
        Assert.True(server.Accepted, server.RejectReason);
        Assert.Equal((shown.Score, shown.Xp, shown.Coins, shown.Bugs, shown.Result), (server.Score, server.Xp, server.Coins, server.BugsAtEnd, server.Result));
        Assert.True(server.Xp >= GameRules.StageXp);   // the stage gives 25 XP besides the XP of the answers
    }

    [Fact]
    public void Whatever_the_player_does_the_game_and_the_server_never_disagree()
    {
        var random = new Random(2026);
        for (var game = 0; game < 300; game++)
        {
            var mode = new[] { "story", "survival", "practice" }[game % 3];
            var region = mode == "story" ? random.Next(0, 7) : random.Next(1, 7);
            if (mode == "story" && region == 7) continue;
            var run = new LiveRun(mode, region);
            var limit = Regions.Get(region).TimeLimitMs;
            for (var n = 0; n < random.Next(1, 40) && !run.Snapshot.Ended; n++)
            {
                var kind = random.Next(10);
                var given = kind < 6 ? 1 : kind < 9 ? random.Next(0, 4) : -1;   // right, anything, or the time ran out
                var time = given == -1 ? limit : random.Next(300, limit);
                run.Answer(Q(n + 1, region), given, time);
            }
            var server = RunReplay.Run(run.ToInput(run.Answers.Sum(a => (long)a.TimeMs) + 1000));
            Assert.True(server.Accepted, $"{mode} chapter {region}: {server.RejectReason}");
            Assert.Equal((run.Snapshot.Score, run.Snapshot.Xp, run.Snapshot.Coins, run.Snapshot.Result), (server.Score, server.Xp, server.Coins, server.Result));
        }
    }
}
