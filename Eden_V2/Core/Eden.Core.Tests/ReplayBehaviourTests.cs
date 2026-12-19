using Eden.Core;

namespace Eden.Core.Tests;

/// <summary>The rules that are not a whole run: power-ups, the rules of the generals, the clock of Time Attack, the pool of Survival.</summary>
public class ReplayBehaviourTests
{
    private static QuestionFacts Q(int id, int region, int correct = 1) => new() { Id = id, RegionId = region, ChoiceCount = 4, CorrectIndex = correct };
    private static QuestionFacts Order(int id, int region) => new() { Id = id, RegionId = region, IsOrderLines = true, CorrectOrder = new[] { 2, 1, 0 } };

    private static ReplayAnswer A(QuestionFacts q, int given, int time, string? powerUp = null, bool hint = false, int[]? order = null) =>
        new() { Question = q, GivenIndex = given, TimeMs = time, PowerUp = powerUp, UsedHint = hint, GivenOrder = order };

    private static ReplayInput Run(string mode, int region, string claimed, params ReplayAnswer[] answers)
    {
        var input = new ReplayInput { Mode = mode, RegionId = region, ClaimedResult = claimed, DurationMs = 10_000_000 };
        for (var i = 0; i < answers.Length; i++) { answers[i].Seq = i + 1; input.Answers.Add(answers[i]); }
        return input;
    }

    private static IEnumerable<ReplayAnswer> Correct(int region, int from, int count, int time = 5000) => Enumerable.Range(from, count).Select(i => A(Q(i, region), 1, time));

    // ---------------------------------------------------------------------------------------------------------------- power-ups
    [Fact]
    public void The_shield_blocks_the_next_bug_and_is_used_up()
    {
        var r = RunReplay.Run(Run("story", 1, "abandoned",
            A(Q(1, 1), 0, 5000, "shield"),      // wrong, but the Shield blocks the Bug
            A(Q(2, 1), 0, 5000)));              // wrong again: now a Bug comes
        Assert.True(r.Accepted, r.RejectReason);
        Assert.False(r.Answers[0].BugAdded);
        Assert.True(r.Answers[1].BugAdded);
        Assert.Equal(1, r.BugsAtEnd);
        Assert.Equal(1, r.PowerUpsUsed["shield"]);
    }

    [Fact]
    public void A_shield_used_with_a_correct_answer_waits_for_the_next_wrong_one()
    {
        var r = RunReplay.Run(Run("story", 1, "abandoned", A(Q(1, 1), 1, 5000, "shield"), A(Q(2, 1), 0, 5000), A(Q(3, 1), 0, 5000)));
        Assert.Equal(new[] { false, false, true }, r.Answers.Select(a => a.BugAdded).ToArray());
    }

    [Fact]
    public void The_streak_saver_keeps_the_streak_after_one_wrong_answer()
    {
        // 4 correct (streak bonus 10, 20, 30, 40), a wrong answer with the Streak Saver, then a correct one: the streak goes on with 5 and gives +50
        var withSaver = RunReplay.Run(Run("practice", 1, "finished", A(Q(1, 1), 1, 40000), A(Q(2, 1), 1, 40000), A(Q(3, 1), 1, 40000), A(Q(4, 1), 1, 40000),
            A(Q(5, 1), 0, 5000, "streak_saver"), A(Q(6, 1), 1, 40000)));
        var without = RunReplay.Run(Run("practice", 1, "finished", A(Q(1, 1), 1, 40000), A(Q(2, 1), 1, 40000), A(Q(3, 1), 1, 40000), A(Q(4, 1), 1, 40000),
            A(Q(5, 1), 0, 5000), A(Q(6, 1), 1, 40000)));
        Assert.Equal(110 + 120 + 130 + 140 + 150, withSaver.Score);
        Assert.Equal(110 + 120 + 130 + 140 + 110, without.Score);
    }

    [Fact]
    public void Freeze_gives_10_more_seconds_and_the_frozen_time_is_not_counted_against_the_player()
    {
        var slow = RunReplay.Run(Run("practice", 1, "finished", A(Q(1, 1), 1, 52000)));          // 52 s of 40 s: too slow
        Assert.Equal("too_slow", slow.RejectReason);
        var frozen = RunReplay.Run(Run("practice", 1, "finished", A(Q(1, 1), 1, 52000, "freeze")));   // 52 s - 10 s frozen = 42 s: allowed, no bonus
        Assert.True(frozen.Accepted, frozen.RejectReason);
        var quick = RunReplay.Run(Run("practice", 1, "finished", A(Q(1, 1), 1, 30000, "freeze")));    // 30 s - 10 s = 20 s used of 40: bonus 25
        Assert.Equal(125 + 10, quick.Score);
    }

    [Theory]
    [InlineData("cage_key")]
    [InlineData("magic")]
    public void Other_power_ups_are_not_allowed_in_a_run(string powerUp) =>
        Assert.Equal("power_up_not_allowed", RunReplay.Run(Run("story", 1, "abandoned", A(Q(1, 1), 1, 5000, powerUp))).RejectReason);

    [Fact]
    public void The_extra_hint_is_the_hint_of_a_shop_region_and_a_free_region_gives_hints_for_nothing()
    {
        Assert.True(RunReplay.Run(Run("story", 1, "abandoned", A(Q(1, 1), 1, 5000, "extra_hint", hint: true))).Accepted);   // region 1: shop
        Assert.True(RunReplay.Run(Run("story", 3, "abandoned", A(Q(1, 3), 1, 5000, hint: true))).Accepted);                // region 3: free
        Assert.Equal("hint_not_allowed", RunReplay.Run(Run("story", 4, "abandoned", A(Q(1, 4), 1, 5000, "extra_hint"))).RejectReason);   // region 4: none
    }

    // ---------------------------------------------------------------------------------------------------------------- the generals
    private static List<ReplayAnswer> Stages(int region, int firstId = 1) => Correct(region, firstId, 18, 5000).ToList();

    [Fact]
    public void A_wrong_answer_in_the_fight_adds_a_bug_and_does_not_take_a_hit_point()
    {
        var answers = Stages(2);
        answers.Add(A(Q(100, 2), 0, 5000));                        // wrong: +1 Bug, the general keeps 6 hit points
        answers.AddRange(Correct(2, 101, 6));                      // 6 correct: the general falls
        var r = RunReplay.Run(Run("story", 2, "won", answers.ToArray()));
        Assert.True(r.Accepted, r.RejectReason);
        Assert.True(r.GeneralDefeated);
        Assert.Equal(0, r.BugsAtEnd);        // 1 Bug, 3 correct removed it... and the general removes up to 2
        Assert.Equal(25, r.Answers.Count);
    }

    [Fact]
    public void The_scroll_beetle_takes_two_hit_points_for_lines_put_in_order()
    {
        var answers = Stages(3);
        answers.Add(A(Order(100, 3), -1, 5000, order: new[] { 2, 1, 0 }));   // 2 hit points
        answers.AddRange(Correct(3, 101, 4));                                 // 4 more: 6 in all
        var won = RunReplay.Run(Run("story", 3, "won", answers.ToArray()));
        Assert.True(won.Accepted, won.RejectReason);
        Assert.Equal("won", won.Result);

        answers.RemoveAt(answers.Count - 1);                                  // one answer less: the general still stands
        var notYet = RunReplay.Run(Run("story", 3, "abandoned", answers.ToArray()));
        Assert.Equal("abandoned", notYet.Result);
    }

    [Fact]
    public void Lines_in_the_wrong_order_are_a_wrong_answer_and_a_bad_list_is_refused()
    {
        var wrong = RunReplay.Run(Run("practice", 3, "finished", A(Order(1, 3), -1, 5000, order: new[] { 0, 1, 2 })));
        Assert.Equal(0, wrong.Score);
        Assert.False(wrong.Answers[0].IsCorrect);
        Assert.Equal("bad_answer", RunReplay.Run(Run("practice", 3, "finished", A(Order(1, 3), -1, 5000, order: new[] { 0, 1, 1 }))).RejectReason);
    }

    [Fact]
    public void The_leak_slug_shrinks_the_timer_by_one_second_with_every_answer_of_the_fight()
    {
        // fight answer 1: 30 s limit (+3 s of delay); fight answer 4: 27 s limit
        var answers = Stages(5);
        answers.Add(A(Q(100, 5), 1, 33000));      // answer 1 of the fight: 33 s is the most
        answers.Add(A(Q(101, 5), 1, 5000));
        answers.Add(A(Q(102, 5), 1, 5000));
        answers.Add(A(Q(103, 5), 1, 31000));      // answer 4: the limit is 27 s, so 31 s is too slow
        var r = RunReplay.Run(Run("story", 5, "abandoned", answers.ToArray()));
        Assert.Equal("too_slow", r.RejectReason);
        Assert.Equal(22, r.RejectSeq);
    }

    [Fact]
    public void The_loop_worm_restarts_the_timer_once()
    {
        var answers = Stages(2);
        answers.Add(A(Q(100, 2), 1, 36000 + 30000));   // a slow answer after the restart: allowed once
        answers.Add(A(Q(101, 2), 1, 36000 + 30000));   // but not twice
        Assert.Equal("too_slow", RunReplay.Run(Run("story", 2, "abandoned", answers.ToArray())).RejectReason);
        answers.RemoveAt(answers.Count - 1);
        Assert.True(RunReplay.Run(Run("story", 2, "abandoned", answers.ToArray())).Accepted);
    }

    [Fact]
    public void The_bugs_left_at_the_end_of_a_stage_cost_100_points_each()
    {
        // a stage is 6 answers: 2 wrong, then 4 correct in a row (3 of them remove one Bug): one Bug is left, so 100 points are taken off
        var answers = new List<ReplayAnswer> { A(Q(1, 1), 0, 5000), A(Q(2, 1), 0, 5000) };
        answers.AddRange(Correct(1, 3, 4, 40000));
        var r = RunReplay.Run(Run("story", 1, "abandoned", answers.ToArray()));
        Assert.Equal(1, r.StagesCleared);
        Assert.Equal(110 + 120 + 130 + 140 - 100, r.Score);
        Assert.Equal(1, r.BugsAtEnd);
        Assert.Equal(4 * 10 + 25, r.Xp);       // 4 correct answers of 10 xp, and the stage
        Assert.Equal(4 * 2 + 10, r.Coins);
        // one answer before the end of the stage the penalty has not been taken yet
        var before = RunReplay.Run(Run("story", 1, "abandoned", answers.Take(5).ToArray()));
        Assert.Equal(110 + 120 + 130, before.Score);
    }

    // ---------------------------------------------------------------------------------------------------------------- the other modes
    [Fact]
    public void Time_attack_counts_a_wrong_answer_as_5_more_seconds_and_each_claimed_fly_as_5_less()
    {
        // 4 answers of 40 s = 160 s; a wrong answer of 5 s costs 5 more = 170 s: the clock still runs. Then 15 s = 185 s: the 3 minutes are over.
        var answers = new List<ReplayAnswer>(Correct(1, 1, 4, 40000)) { A(Q(10, 1), 0, 5000) };
        var input = Run("time_attack", 0, "abandoned", answers.ToArray()); input.Band = 1;
        Assert.Equal("abandoned", RunReplay.Run(input).Result);

        answers.Add(A(Q(11, 1), 1, 15000));
        input = Run("time_attack", 0, "finished", answers.ToArray()); input.Band = 1;
        Assert.Equal("finished", RunReplay.Run(input).Result);

        // with 2 flies (10 more seconds) the same run has not used its 190 seconds yet
        input = Run("time_attack", 0, "abandoned", answers.ToArray()); input.Band = 1; input.ClaimedFlies = 2;
        Assert.Equal("abandoned", RunReplay.Run(input).Result);
        input = Run("time_attack", 0, "finished", answers.ToArray()); input.Band = 1; input.ClaimedFlies = 2;
        Assert.Equal("replay_mismatch", RunReplay.Run(input).RejectReason);
    }

    [Fact]
    public void The_flies_that_count_are_limited_and_the_last_question_may_be_cut_short()
    {
        var answers = new List<ReplayAnswer>(Correct(1, 1, 4, 40000)) { A(Q(10, 1), -1, 20000) };   // a time-out after 20 s of 40 s, but the clock ends here (180 s)
        var input = Run("time_attack", 0, "finished", answers.ToArray()); input.Band = 1;
        var r = RunReplay.Run(input);
        Assert.True(r.Accepted, r.RejectReason);
        Assert.Equal("finished", r.Result);

        input = Run("time_attack", 0, "abandoned", Correct(1, 1, 1).ToArray()); input.Band = 1; input.ClaimedFlies = 20;
        r = RunReplay.Run(input);
        Assert.Equal(8, r.FliesCounted);
        Assert.True(r.FliesCapped);
    }

    [Fact]
    public void Time_attack_takes_questions_only_of_the_regions_of_its_band()
    {
        var input = Run("time_attack", 0, "abandoned", A(Q(1, 3), 1, 5000)); input.Band = 1;   // band 1 is the regions 1 and 2
        Assert.Equal("wrong_region", RunReplay.Run(input).RejectReason);
    }

    [Fact]
    public void Survival_may_ask_a_question_again_only_after_the_whole_pool_was_used()
    {
        var answers = new[] { A(Q(1, 1), 1, 5000), A(Q(2, 1), 1, 5000), A(Q(1, 1), 1, 5000) };
        var input = Run("survival", 0, "abandoned", answers); input.PoolSize = 5;
        Assert.Equal("duplicate_question", RunReplay.Run(input).RejectReason);
        input = Run("survival", 0, "abandoned", answers); input.PoolSize = 2;
        Assert.True(RunReplay.Run(input).Accepted);
    }

    [Fact]
    public void Practice_takes_only_the_region_that_was_chosen_and_gives_half_of_the_xp_and_no_coins()
    {
        Assert.Equal("wrong_region", RunReplay.Run(Run("practice", 2, "finished", A(Q(1, 3), 1, 5000))).RejectReason);
        var r = RunReplay.Run(Run("practice", 2, "finished", A(Q(1, 2), 1, 5000)));
        Assert.Equal(0, r.Coins);
        Assert.Equal((12 + 4 + 1) / 2, r.Xp);   // 17 xp (12 + round(5 x 31/36) = 4) halved and rounded up
    }

    [Fact]
    public void An_unreadable_log_never_throws()
    {
        var input = Run("story", 1, "abandoned", new ReplayAnswer { Question = null });
        Assert.Equal("bad_answer", RunReplay.Run(input).RejectReason);
        Assert.Equal("wrong_region", RunReplay.Run(Run("story", 9, "abandoned", A(Q(1, 1), 1, 5000))).RejectReason);
    }
}
