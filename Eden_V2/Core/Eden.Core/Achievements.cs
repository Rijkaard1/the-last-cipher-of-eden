using System;
using System.Collections.Generic;
using System.Linq;

namespace Eden.Core
{
    /// <summary>What happened in the run that has just been checked (only the things that the achievements need).</summary>
    public sealed class RunFacts
    {
        public string Mode { get; set; } = "";
        public int RegionId { get; set; }
        public string Result { get; set; } = "";
        public int Answers { get; set; }
        public int WrongAnswers { get; set; }
        public int CorrectAnswers { get; set; }
        public int LongestStreak { get; set; }
        public int PerfectStages { get; set; }
        public int HintsUsed { get; set; }
    }

    /// <summary>Everything that the rules of the achievements read. <see cref="Run"/> is null when no run has just ended (a purchase, for example).</summary>
    public sealed class AchievementFacts
    {
        public RunFacts? Run { get; set; }
        /// <summary>The counters of the player after this run (names in <see cref="Counters"/>).</summary>
        public IReadOnlyDictionary<string, long> Totals { get; set; } = new Dictionary<string, long>();
        /// <summary>In how many languages the player has finished the Story (the finale won).</summary>
        public int FinaleLanguages { get; set; }
        public int CostumesOwned { get; set; }
        public int CostumesTotal { get; set; }
        public int DailyStreak { get; set; }
    }

    /// <summary>The names of the counters that the server keeps for each player (table player_counters).</summary>
    public static class Counters
    {
        public const string BugsDrivenOut = "bugs_driven_out";
        public const string FastCorrectAnswers = "fast_correct_answers";
        public const string CoinsEarned = "coins_earned";
        public const string CoinsSpent = "coins_spent";
        public const string FliesCaught = "flies_caught";
        public const string FixerProgramsCompleted = "fixer_programs_completed";
        public const string DuelsWon = "duels_won";
        public const string GhostWins = "ghost_wins";
        public const string ClassesJoined = "classes_joined";
    }

    /// <summary>One achievement: its code (as in the table achievements), the rule, and, for those that count something, the progress.</summary>
    public sealed class AchievementRule
    {
        public AchievementRule(string code, Func<AchievementFacts, bool> earned, Func<AchievementFacts, (long Current, long Target)>? progress = null)
        {
            Code = code; Earned = earned; Progress = progress;
        }

        public string Code { get; }
        public Func<AchievementFacts, bool> Earned { get; }
        public Func<AchievementFacts, (long Current, long Target)>? Progress { get; }
    }

    /// <summary>
    /// The rules of the 30 achievements (section 10.3 of the Game Design Document). The server evaluates them after every checked run and every purchase, in the same
    /// transaction, and the game may show the banner at once with the same code.
    /// Not earnable yet (they need features that come later): eden_reborn (the epilogues), boss_rusher (Boss Rush).
    /// duelist (5 Duels won against players), rival_friend (the ghost of Rook beaten 3 times) and teachers_pet (a class joined) are earned with the counters of step S6.
    /// </summary>
    public static class Achievements
    {
        private static long Total(AchievementFacts f, string counter) => f.Totals.TryGetValue(counter, out var v) ? v : 0;

        private static bool Won(AchievementFacts f, int region) =>
            f.Run != null && f.Run.Mode == GameRules.Story && f.Run.RegionId == region && f.Run.Result == "won";

        private static AchievementRule Region(string code, int region) => new AchievementRule(code, f => Won(f, region));
        private static AchievementRule Counter(string code, string counter, long target) =>
            new AchievementRule(code, f => Total(f, counter) >= target, f => (Math.Min(Total(f, counter), target), target));

        public static readonly IReadOnlyList<AchievementRule> Rules = new List<AchievementRule>
        {
            Region("first_steps", 0), Region("garden_keeper", 1), Region("river_runner", 2), Region("library_scholar", 3),
            Region("tower_master", 4), Region("tunnel_explorer", 5), Region("fortress_breaker", 6), Region("legend_of_eden", 7),
            new AchievementRule("eden_reborn", f => false),
            new AchievementRule("perfect_stage", f => f.Run != null && f.Run.Mode == GameRules.Story && f.Run.PerfectStages > 0),
            new AchievementRule("flawless_region", f => f.Run != null && f.Run.Mode == GameRules.Story && f.Run.RegionId >= 1 && f.Run.RegionId <= 6
                                                        && f.Run.Result == "won" && f.Run.WrongAnswers == 0),
            new AchievementRule("streak_10", f => f.Run != null && f.Run.LongestStreak >= 10),
            new AchievementRule("streak_25", f => f.Run != null && f.Run.LongestStreak >= 25),
            Counter("lightning", Counters.FastCorrectAnswers, 10),
            new AchievementRule("no_hints", f => Won(f, 3) && f.Run!.HintsUsed == 0),
            new AchievementRule("polyglot", f => f.FinaleLanguages >= 3, f => (Math.Min(f.FinaleLanguages, 3), 3)),
            new AchievementRule("all_nine", f => f.FinaleLanguages >= 9, f => (Math.Min(f.FinaleLanguages, 9), 9)),
            new AchievementRule("collector", f => f.CostumesTotal > 0 && f.CostumesOwned >= f.CostumesTotal, f => (f.CostumesOwned, f.CostumesTotal)),
            Counter("coin_hoard", Counters.CoinsEarned, 5000),
            new AchievementRule("time_master", f => f.Run != null && f.Run.Mode == GameRules.TimeAttack && f.Run.CorrectAnswers >= 30),
            new AchievementRule("survivor", f => f.Run != null && f.Run.Mode == GameRules.Survival && f.Run.Answers >= 100),
            new AchievementRule("boss_rusher", f => false),
            Counter("code_fixer_50", Counters.FixerProgramsCompleted, 50),
            new AchievementRule("daily_seven", f => f.DailyStreak >= 7, f => (Math.Min(f.DailyStreak, 7), 7)),
            Counter("duelist", Counters.DuelsWon, 5),
            Counter("rival_friend", Counters.GhostWins, 3),
            Counter("teachers_pet", Counters.ClassesJoined, 1),
            Counter("bug_hunter", Counters.BugsDrivenOut, 50),
            Counter("popup_hunter", Counters.FliesCaught, 20),
            Counter("big_spender", Counters.CoinsSpent, 2000),
        };

        /// <summary>The codes of all achievements whose rule is true for these facts.</summary>
        public static IReadOnlyList<string> Satisfied(AchievementFacts facts) => Rules.Where(r => r.Earned(facts)).Select(r => r.Code).ToList();
    }
}
