using Eden.Core;

namespace Eden.Core.Tests;

public class DuelRulesTests
{
    [Fact]
    public void The_higher_score_wins_then_the_shorter_time_and_the_same_of_both_is_a_draw()
    {
        Assert.Equal(DuelOutcome.ChallengerWins, DuelRules.Decide(new DuelSide(900, 90000), new DuelSide(800, 10000)));
        Assert.Equal(DuelOutcome.OpponentWins, DuelRules.Decide(new DuelSide(800, 10000), new DuelSide(900, 90000)));
        Assert.Equal(DuelOutcome.ChallengerWins, DuelRules.Decide(new DuelSide(800, 50000), new DuelSide(800, 60000)));
        Assert.Equal(DuelOutcome.OpponentWins, DuelRules.Decide(new DuelSide(800, 60000), new DuelSide(800, 50000)));
        Assert.Equal(DuelOutcome.Draw, DuelRules.Decide(new DuelSide(800, 50000), new DuelSide(800, 50000)));
    }

    [Fact]
    public void The_rating_changes_by_an_Elo_step_with_the_factor_24()
    {
        // equal ratings: expected 0.5, so a win is +12, a draw 0, a loss -12
        Assert.Equal(12, DuelRules.RatingChange(DuelOutcome.ChallengerWins, 1000, 1000));
        Assert.Equal(0, DuelRules.RatingChange(DuelOutcome.Draw, 1000, 1000));
        Assert.Equal(-12, DuelRules.RatingChange(DuelOutcome.OpponentWins, 1000, 1000));
        // 400 points lower: expected 1/11 = 0.0909, so a win is 24 x 0.9091 = 21.8 -> 22, a loss 24 x -0.0909 = -2.2 -> -2, a draw 24 x 0.4091 = 9.8 -> 10
        Assert.Equal(22, DuelRules.RatingChange(DuelOutcome.ChallengerWins, 1000, 1400));
        Assert.Equal(-2, DuelRules.RatingChange(DuelOutcome.OpponentWins, 1000, 1400));
        Assert.Equal(10, DuelRules.RatingChange(DuelOutcome.Draw, 1000, 1400));
        // 400 points higher: the favourite gains little for a win and loses much for a loss
        Assert.Equal(2, DuelRules.RatingChange(DuelOutcome.ChallengerWins, 1400, 1000));
        Assert.Equal(-22, DuelRules.RatingChange(DuelOutcome.OpponentWins, 1400, 1000));
    }

    [Fact]
    public void A_change_is_never_more_than_24_and_a_rating_stays_between_0_and_4000()
    {
        for (var a = 0; a <= 4000; a += 250)
            for (var b = 0; b <= 4000; b += 250)
                foreach (var o in new[] { DuelOutcome.ChallengerWins, DuelOutcome.Draw, DuelOutcome.OpponentWins })
                    Assert.InRange(DuelRules.RatingChange(o, a, b), -24, 24);
        Assert.Equal(0, DuelRules.Apply(5, -12));
        Assert.Equal(4000, DuelRules.Apply(3995, 12));
        Assert.Equal(1012, DuelRules.Apply(1000, 12));
    }

    [Theory]
    [InlineData(0, 55)]
    [InlineData(800, 55)]
    [InlineData(900, 62)]
    [InlineData(1000, 70)]
    [InlineData(1150, 77)]
    [InlineData(1300, 85)]
    [InlineData(4000, 85)]
    public void Rook_is_right_more_often_against_a_better_player(int rating, int percent) => Assert.Equal(percent, DuelRules.GhostCorrectPercent(rating));

    [Fact]
    public void Rook_plays_the_same_game_every_time_and_takes_10_seconds_for_each_question()
    {
        var regions = new[] { 1, 1, 2, 2, 3, 3, 4, 4, 5, 6 };
        var first = DuelRules.PlayGhost(regions, 12345, 1000);
        var again = DuelRules.PlayGhost(regions, 12345, 1000);
        Assert.Equal((first.Score, first.TotalTimeMs), (again.Score, again.TotalTimeMs));
        Assert.Equal(100000, first.TotalTimeMs);
    }

    [Fact]
    public void Rook_scores_what_a_player_who_answers_in_10_seconds_would_score()
    {
        var regions = new[] { 1, 2, 3, 4, 5, 6, 1, 2, 3, 4 };
        const long seed = 777;
        var rng = new SeededRandom(seed ^ 0x526F6F6B);
        var expected = 0;
        var streak = 0;
        foreach (var id in regions)
        {
            if (rng.Next(100) >= 70) { streak = 0; continue; }
            streak++;
            var r = Regions.Get(id);
            expected += Scoring.AnswerPoints(r.TimeLimitMs, 10000, r.MultiplierTenths, streak);
        }
        Assert.Equal(expected, DuelRules.PlayGhost(regions, seed, 1000).Score);
    }

    [Fact]
    public void A_better_player_meets_a_better_Rook()
    {
        var regions = new[] { 1, 2, 3, 4, 5, 6, 1, 2, 3, 4 };
        long Total(int rating) => Enumerable.Range(0, 400).Sum(seed => (long)DuelRules.PlayGhost(regions, seed, rating).Score);
        Assert.True(Total(1300) > Total(1000));
        Assert.True(Total(1000) > Total(800));
    }
}

public class QuestionSetTests
{
    private static Dictionary<int, List<int>> Bank(int perRegion = 20) =>
        Enumerable.Range(1, 6).ToDictionary(r => r, r => Enumerable.Range(r * 100, perRegion).ToList());

    [Fact]
    public void A_Duel_takes_five_questions_from_each_of_the_two_regions_of_its_band()
    {
        var picked = QuestionSets.Spread(Bank(), QuestionSets.DuelRegions(2), 10, 99);
        Assert.Equal(10, picked.Count);
        Assert.Equal(10, picked.Distinct().Count());
        Assert.Equal(new Dictionary<int, int> { [3] = 5, [4] = 5 }, picked.GroupBy(id => id / 100).ToDictionary(g => g.Key, g => g.Count()));
    }

    [Fact]
    public void A_class_spreads_its_questions_evenly_over_the_chosen_regions()
    {
        var picked = QuestionSets.Spread(Bank(), QuestionSets.ClassRegions(1, 6), 15, 5);
        Assert.Equal(15, picked.Count);
        var perRegion = picked.GroupBy(id => id / 100).ToDictionary(g => g.Key, g => g.Count());
        Assert.Equal(new Dictionary<int, int> { [1] = 3, [2] = 3, [3] = 3, [4] = 2, [5] = 2, [6] = 2 }, perRegion);   // 15 = 2 x 6 + 3: regions 1 to 3 have one more
    }

    [Fact]
    public void The_same_seed_gives_the_same_set()
    {
        Assert.Equal(QuestionSets.Spread(Bank(), new[] { 1, 2 }, 10, 3), QuestionSets.Spread(Bank(), new[] { 1, 2 }, 10, 3));
        Assert.NotEqual(QuestionSets.Spread(Bank(), new[] { 1, 2 }, 10, 3), QuestionSets.Spread(Bank(), new[] { 1, 2 }, 10, 4));
    }

    [Fact]
    public void A_region_that_runs_out_is_skipped_and_too_few_questions_give_a_short_set()
    {
        var bank = Bank(20);
        bank[1] = new List<int> { 100, 101 };   // region 1 has only 2 questions
        var picked = QuestionSets.Spread(bank, new[] { 1, 2 }, 10, 8);
        Assert.Equal(10, picked.Count);
        Assert.Equal(2, picked.Count(id => id / 100 == 1));
        Assert.Equal(8, picked.Count(id => id / 100 == 2));
        Assert.Equal(4, QuestionSets.Spread(Bank(2), new[] { 1, 2 }, 10, 8).Count);
        Assert.Empty(QuestionSets.Spread(new Dictionary<int, List<int>>(), new[] { 1, 2 }, 10, 8));
    }
}

public class SocialAchievementTests
{
    private static AchievementFacts Totals(string counter, long value) => new() { Totals = new Dictionary<string, long> { [counter] = value } };

    [Fact]
    public void Duelist_needs_5_Duels_won_Rival_Friend_3_wins_over_Rook_and_Teachers_Pet_one_class()
    {
        Assert.DoesNotContain("duelist", Achievements.Satisfied(Totals(Counters.DuelsWon, 4)));
        Assert.Contains("duelist", Achievements.Satisfied(Totals(Counters.DuelsWon, 5)));
        Assert.DoesNotContain("rival_friend", Achievements.Satisfied(Totals(Counters.GhostWins, 2)));
        Assert.Contains("rival_friend", Achievements.Satisfied(Totals(Counters.GhostWins, 3)));
        Assert.DoesNotContain("teachers_pet", Achievements.Satisfied(new AchievementFacts()));
        Assert.Contains("teachers_pet", Achievements.Satisfied(Totals(Counters.ClassesJoined, 1)));
    }

    [Fact]
    public void Duel_and_class_are_modes_that_the_server_checks()
    {
        Assert.Contains("duel", GameRules.SupportedModes);
        Assert.Contains("class", GameRules.SupportedModes);
    }
}
