using System.Text.RegularExpressions;
using Eden.Core;

namespace Eden.Core.Tests;

public class ScoringTests
{
    [Theory]
    [InlineData(40000, 0, 50)]
    [InlineData(40000, 10000, 38)]     // 37.5 is rounded up
    [InlineData(40000, 20000, 25)]
    [InlineData(40000, 40000, 0)]
    [InlineData(40000, 43000, 0)]      // late, but inside the allowed delay: no bonus, never a negative one
    [InlineData(45000, 15000, 33)]
    public void The_time_bonus_is_round_50_times_the_time_left_over_the_limit(int limit, int time, int bonus) => Assert.Equal(bonus, Scoring.TimeBonus(limit, time));

    [Theory]
    [InlineData(40000, 10000, 10, 1, 148)]
    [InlineData(40000, 40000, 10, 5, 150)]
    [InlineData(40000, 40000, 10, 9, 150)]      // the streak bonus stops at +50
    [InlineData(36000, 18000, 12, 1, 160)]      // multiplier 1.2: round(125 x 1.2) = 150, +10
    [InlineData(22000, 0, 20, 1, 310)]          // the fastest answer of region 6: (100 + 50) x 2.0 = 300, +10
    public void The_points_of_a_correct_answer(int limit, int time, int multiplier, int streak, int points) => Assert.Equal(points, Scoring.AnswerPoints(limit, time, multiplier, streak));

    [Theory]
    [InlineData(40000, 10000, 10, 14)]
    [InlineData(40000, 40000, 10, 10)]
    [InlineData(28000, 0, 16, 21)]              // round(10 x 1.6) + 5
    public void The_xp_of_a_correct_answer(int limit, int time, int multiplier, int xp) => Assert.Equal(xp, Scoring.AnswerXp(limit, time, multiplier));

    [Theory]
    [InlineData(40000, 19999, 3)]
    [InlineData(40000, 20000, 2)]
    [InlineData(40000, 40000, 2)]
    public void A_correct_answer_gives_3_coins_when_it_took_less_than_half_of_the_time(int limit, int time, int coins) => Assert.Equal(coins, Scoring.AnswerCoins(limit, time));

    [Fact]
    public void The_board_score_of_survival_puts_the_number_of_answers_first() =>
        Assert.True(Scoring.SurvivalBoardScore(31, 100) > Scoring.SurvivalBoardScore(30, 999_999));
}

public class BugCageTests
{
    [Fact]
    public void Three_correct_answers_in_a_row_remove_a_bug_only_while_there_is_one()
    {
        var cage = new BugCage();
        Assert.False(cage.AddCorrect() || cage.AddCorrect() || cage.AddCorrect());   // no Bug to remove: the streak does not count
        cage.AddWrong(false, false);
        Assert.Equal(1, cage.Bugs);
        Assert.False(cage.AddCorrect());
        Assert.False(cage.AddCorrect());
        Assert.True(cage.AddCorrect());
        Assert.Equal(0, cage.Bugs);
    }

    [Fact]
    public void A_wrong_answer_starts_the_streak_again()
    {
        var cage = new BugCage();
        cage.AddWrong(false, false);
        cage.AddCorrect(); cage.AddCorrect();
        cage.AddWrong(false, false);
        Assert.Equal(0, cage.RemovalStreak);
        Assert.Equal(2, cage.Bugs);
    }

    [Fact]
    public void The_fifth_bug_fills_the_cage_and_no_sixth_is_added()
    {
        var cage = new BugCage();
        for (var i = 0; i < 7; i++) cage.AddWrong(false, false);
        Assert.True(cage.IsFull);
        Assert.Equal(5, cage.Bugs);
    }

    [Fact]
    public void The_shield_blocks_a_bug_and_the_streak_saver_keeps_the_streak()
    {
        var cage = new BugCage();
        cage.AddWrong(false, false);
        cage.AddCorrect(); cage.AddCorrect();
        Assert.False(cage.AddWrong(shield: true, streakSaver: true));   // no Bug, and the streak of 2 stays
        Assert.Equal(1, cage.Bugs);
        Assert.True(cage.AddCorrect());                                 // the third in the streak removes the Bug
    }
}

public class ProgressionTests
{
    [Theory]
    [InlineData(1, 100)]
    [InlineData(2, 150)]
    [InlineData(10, 550)]
    [InlineData(49, 2500)]
    public void Xp_for_the_next_level(int level, int xp) => Assert.Equal(xp, Progression.XpForNextLevel(level));

    [Fact]
    public void Xp_is_kept_inside_the_level_and_a_big_gain_can_give_several_levels()
    {
        Progression.AddXp(1, 90, 20, out var level, out var xp);        // 110: level 1 needs 100
        Assert.Equal((2, 10), (level, xp));
        Progression.AddXp(1, 0, 100 + 150 + 200 + 5, out level, out xp);   // levels 1, 2 and 3 are paid, 5 are left
        Assert.Equal((4, 5), (level, xp));
        Progression.AddXp(3, 0, 10, out level, out xp);
        Assert.Equal((3, 10), (level, xp));
    }

    [Fact]
    public void The_level_stops_at_50()
    {
        Progression.AddXp(49, 0, 1_000_000, out var level, out var xp);
        Assert.Equal((50, 0), (level, xp));
        Progression.AddXp(50, 0, 500, out level, out xp);
        Assert.Equal((50, 0), (level, xp));
    }

    [Theory]
    [InlineData(1, "story", 1, "won", 2)]
    [InlineData(2, "story", 6, "won", 7)]
    [InlineData(7, "story", 7, "won", 8)]
    [InlineData(5, "story", 1, "won", 5)]          // the rank never goes down
    [InlineData(1, "story", 3, "lost", 1)]
    [InlineData(1, "practice", 3, "won", 1)]
    [InlineData(1, "story", 0, "won", 1)]          // the Prologue gives no rank
    public void The_rank_comes_from_winning_regions_of_the_story(int current, string mode, int region, string result, int rank) =>
        Assert.Equal(rank, Progression.RankAfter(current, mode, region, result));

    [Fact]
    public void Modes_open_with_the_chapters_that_were_won()
    {
        Assert.Equal("story,practice,daily,class", string.Join(",", Progression.UnlockedModes(new HashSet<int>(), false)));
        Assert.Contains("time_attack", Progression.UnlockedModes(new HashSet<int> { 2 }, false));
        Assert.DoesNotContain("survival", Progression.UnlockedModes(new HashSet<int> { 4 }, false));
        Assert.Contains("duel", Progression.UnlockedModes(new HashSet<int> { 4 }, false));
        Assert.Contains("survival", Progression.UnlockedModes(new HashSet<int> { 5 }, false));
        Assert.Contains("boss_rush", Progression.UnlockedModes(new HashSet<int> { 7 }, false));
        Assert.Equal(9, Progression.UnlockedModes(new HashSet<int>(), true).Count);
    }
}

public class RegionsTests
{
    [Fact]
    public void The_regions_are_the_same_as_the_fixed_data_of_the_database()
    {
        var seed = File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "seed_postgres.sql"));
        var rows = Regex.Matches(seed, @"\((?<id>\d), '(?<code>[a-z]+)',\s*'(?:[^']|'')*',\s*(?<mult>\d\.\d), (?<time>\d+|NULL),\s*'(?<hint>[a-z]+)', \d+\)");
        Assert.Equal(8, rows.Count);
        foreach (Match row in rows)
        {
            var rule = Regions.Get(int.Parse(row.Groups["id"].Value));
            Assert.Equal(row.Groups["code"].Value, rule.Code);
            Assert.Equal((int)Math.Round(double.Parse(row.Groups["mult"].Value, System.Globalization.CultureInfo.InvariantCulture) * 10), rule.MultiplierTenths);
            Assert.Equal(row.Groups["time"].Value == "NULL" ? (int?)null : int.Parse(row.Groups["time"].Value), rule.TimeLimitSeconds);
            Assert.Equal(row.Groups["hint"].Value, rule.Hint.ToString().ToLowerInvariant());
        }
    }
}
