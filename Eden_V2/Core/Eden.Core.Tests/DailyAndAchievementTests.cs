using Eden.Core;

namespace Eden.Core.Tests;

public class DailyDrawTests
{
    private static Dictionary<int, List<int>> Bank(int perRegion = 20, params int[] emptyRegions) =>
        Enumerable.Range(1, 6).ToDictionary(r => r, r => emptyRegions.Contains(r) ? new List<int>() : Enumerable.Range(r * 100, perRegion).ToList());

    [Fact]
    public void The_generator_gives_the_known_numbers_of_splitmix64()
    {
        var rng = new SeededRandom(42);
        Assert.Equal(13679457532755275413UL, rng.NextUInt64());
        Assert.Equal(2949826092126892291UL, rng.NextUInt64());
        Assert.Equal(5139283748462763858UL, rng.NextUInt64());
    }

    [Fact]
    public void The_seed_of_a_day_and_a_language_is_the_same_on_every_computer()
    {
        Assert.Equal(-2984783721403199739L, DailyDraw.Seed("2026-12-18", "python"));
        Assert.NotEqual(DailyDraw.Seed("2026-12-18", "python"), DailyDraw.Seed("2026-12-18", "java"));
        Assert.NotEqual(DailyDraw.Seed("2026-12-18", "python"), DailyDraw.Seed("2026-12-19", "python"));
    }

    [Fact]
    public void Ten_different_questions_are_drawn_two_from_each_of_the_regions_1_to_4_and_one_from_5_and_6()
    {
        var picked = DailyDraw.Pick(Bank(), 7);
        Assert.Equal(10, picked.Count);
        Assert.Equal(10, picked.Distinct().Count());
        var regions = picked.Select(id => id / 100).GroupBy(r => r).ToDictionary(g => g.Key, g => g.Count());
        Assert.Equal(new Dictionary<int, int> { [1] = 2, [2] = 2, [3] = 2, [4] = 2, [5] = 1, [6] = 1 }, regions);
    }

    [Fact]
    public void The_same_seed_gives_the_same_set_and_another_seed_another_set()
    {
        Assert.Equal(DailyDraw.Pick(Bank(), 7), DailyDraw.Pick(Bank(), 7));
        Assert.NotEqual(DailyDraw.Pick(Bank(), 7), DailyDraw.Pick(Bank(), 8));
    }

    [Fact]
    public void A_region_with_no_questions_is_skipped_and_a_small_bank_gives_fewer_than_ten()
    {
        var skipped = DailyDraw.Pick(Bank(20, 3), 5);
        Assert.Equal(10, skipped.Count);
        Assert.DoesNotContain(skipped, id => id / 100 == 3);
        Assert.Equal(6, DailyDraw.Pick(Bank(1), 5).Count);
    }
}

public class AchievementTests
{
    private static AchievementFacts Facts(Action<RunFacts>? run = null, Dictionary<string, long>? totals = null, int languages = 0, int costumes = 0, int streak = 0)
    {
        var r = new RunFacts { Mode = "story", Result = "won" };
        run?.Invoke(r);
        return new AchievementFacts { Run = run == null ? null : r, Totals = totals ?? new Dictionary<string, long>(), FinaleLanguages = languages, CostumesOwned = costumes, CostumesTotal = 6, DailyStreak = streak };
    }

    private static string[] Earned(AchievementFacts f) => Achievements.Satisfied(f).ToArray();

    [Fact]
    public void There_is_one_rule_for_each_of_the_30_achievements_of_the_database()
    {
        Assert.Equal(30, Achievements.Rules.Count);
        Assert.Equal(30, Achievements.Rules.Select(r => r.Code).Distinct().Count());
        var seed = File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "seed_postgres.sql"));
        var codes = System.Text.RegularExpressions.Regex.Matches(seed, @"\(\d+,\s*'(?<code>[a-z_0-9]+)',\s*'[^']*(?:''[^']*)*',\s*'[^']*',\s*'(?:story|skill|collection|modes|fun)'")
            .Select(m => m.Groups["code"].Value).ToList();
        Assert.Equal(codes.Order(), Achievements.Rules.Select(r => r.Code).Order());
    }

    [Theory]
    [InlineData(0, "first_steps")]
    [InlineData(1, "garden_keeper")]
    [InlineData(2, "river_runner")]
    [InlineData(3, "library_scholar")]
    [InlineData(4, "tower_master")]
    [InlineData(5, "tunnel_explorer")]
    [InlineData(6, "fortress_breaker")]
    [InlineData(7, "legend_of_eden")]
    public void Winning_a_region_of_the_story_earns_its_achievement(int region, string code)
    {
        Assert.Contains(code, Earned(Facts(r => r.RegionId = region)));
        Assert.DoesNotContain(code, Earned(Facts(r => { r.RegionId = region; r.Result = "lost"; })));
        Assert.DoesNotContain(code, Earned(Facts(r => { r.RegionId = region; r.Mode = "practice"; })));
    }

    [Fact]
    public void Skill_achievements_come_from_the_facts_of_the_run()
    {
        Assert.Contains("perfect_stage", Earned(Facts(r => { r.RegionId = 1; r.Result = "abandoned"; r.PerfectStages = 1; })));
        Assert.Contains("flawless_region", Earned(Facts(r => { r.RegionId = 2; r.WrongAnswers = 0; })));
        Assert.DoesNotContain("flawless_region", Earned(Facts(r => { r.RegionId = 2; r.WrongAnswers = 1; })));
        Assert.DoesNotContain("flawless_region", Earned(Facts(r => { r.RegionId = 7; })));      // the finale has no flawless region
        Assert.Equal(new[] { "streak_10" }, Earned(Facts(r => { r.Mode = "practice"; r.Result = "finished"; r.LongestStreak = 12; })));
        Assert.Contains("streak_25", Earned(Facts(r => { r.Mode = "practice"; r.LongestStreak = 25; })));
        Assert.Contains("no_hints", Earned(Facts(r => { r.RegionId = 3; r.HintsUsed = 0; })));
        Assert.DoesNotContain("no_hints", Earned(Facts(r => { r.RegionId = 3; r.HintsUsed = 1; })));
    }

    [Fact]
    public void The_achievements_of_the_modes()
    {
        Assert.Contains("time_master", Earned(Facts(r => { r.Mode = "time_attack"; r.Result = "finished"; r.CorrectAnswers = 30; })));
        Assert.DoesNotContain("time_master", Earned(Facts(r => { r.Mode = "time_attack"; r.Result = "finished"; r.CorrectAnswers = 29; })));
        Assert.Contains("survivor", Earned(Facts(r => { r.Mode = "survival"; r.Result = "finished"; r.Answers = 100; })));
        Assert.DoesNotContain("survivor", Earned(Facts(r => { r.Mode = "survival"; r.Answers = 99; })));
        Assert.Contains("daily_seven", Earned(Facts(streak: 7)));
        Assert.DoesNotContain("daily_seven", Earned(Facts(streak: 6)));
    }

    [Theory]
    [InlineData(Counters.FastCorrectAnswers, 10, "lightning")]
    [InlineData(Counters.CoinsEarned, 5000, "coin_hoard")]
    [InlineData(Counters.BugsDrivenOut, 50, "bug_hunter")]
    [InlineData(Counters.FliesCaught, 20, "popup_hunter")]
    [InlineData(Counters.CoinsSpent, 2000, "big_spender")]
    public void The_counter_achievements_come_at_their_number_and_show_their_progress(string counter, int target, string code)
    {
        Assert.DoesNotContain(code, Earned(Facts(totals: new() { [counter] = target - 1 })));
        Assert.Contains(code, Earned(Facts(totals: new() { [counter] = target })));
        var rule = Achievements.Rules.Single(r => r.Code == code);
        Assert.Equal((target - 1L, (long)target), rule.Progress!(Facts(totals: new() { [counter] = target - 1 })));
        Assert.Equal(((long)target, (long)target), rule.Progress!(Facts(totals: new() { [counter] = target * 3 })));   // the progress stops at the target
    }

    [Fact]
    public void The_collections()
    {
        Assert.DoesNotContain("polyglot", Earned(Facts(languages: 2)));
        Assert.Contains("polyglot", Earned(Facts(languages: 3)));
        Assert.DoesNotContain("all_nine", Earned(Facts(languages: 8)));
        Assert.Contains("all_nine", Earned(Facts(languages: 9)));
        Assert.DoesNotContain("collector", Earned(Facts(costumes: 5)));
        Assert.Contains("collector", Earned(Facts(costumes: 6)));
    }

    [Fact]
    public void Code_fixer_50_counts_completed_programs_and_caps_displayed_progress()
    {
        var rule = Achievements.Rules.Single(r => r.Code == "code_fixer_50");
        AchievementFacts With(long n) => Facts(totals: new() { [Counters.FixerProgramsCompleted] = n });
        Assert.False(rule.Earned(With(49)));
        Assert.True(rule.Earned(With(50)));
        Assert.Equal((49L, 50L), rule.Progress!(With(49)));
        Assert.Equal((50L, 50L), rule.Progress!(With(52)));
    }

    [Fact]
    public void The_achievements_that_need_later_features_are_not_earned_yet()
    {
        var everything = Facts(r => { r.Mode = "story"; r.RegionId = 7; r.WrongAnswers = 0; r.LongestStreak = 99; r.PerfectStages = 3; r.CorrectAnswers = 99; r.Answers = 200; },
            new() { [Counters.FastCorrectAnswers] = 999, [Counters.CoinsEarned] = 99999, [Counters.BugsDrivenOut] = 999, [Counters.FliesCaught] = 999, [Counters.CoinsSpent] = 99999 }, 9, 6, 99);
        var earned = Earned(everything);
        foreach (var later in new[] { "eden_reborn", "boss_rusher", "duelist", "rival_friend", "teachers_pet" }) Assert.DoesNotContain(later, earned);
    }
}
