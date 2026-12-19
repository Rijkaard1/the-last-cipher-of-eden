using System;
using System.Collections.Generic;

namespace Eden.Core
{
    /// <summary>Every number of the rules in one place (sections 2 and 3 of the Game Design Document, and section 9 of the Server Design).</summary>
    public static class GameRules
    {
        // ---- the Bug cage
        public const int MaxBugs = 5;                    // the fifth Bug ends the run
        public const int StreakToRemoveBug = 3;          // 3 correct answers in a row remove 1 Bug (only while a Bug is in the cage)
        public const int GeneralRemovesBugs = 2;         // defeating a general removes up to 2 Bugs

        // ---- the Story
        public const int StagesPerRegion = 3;
        public const int QuestionsPerStage = 6;          // 2 gates of 3 questions
        public const int StageQuestions = StagesPerRegion * QuestionsPerStage;   // 18
        public const int GeneralHitPoints = 6;
        public const int ScorpionProgramMs = 45000;
        public const int ScorpionProgramDamage = 2;
        public const int PrologueQuestions = 5;
        public const int MaxStoryAnswers = 60;
        public const int MaxFinaleAttempts = 40;

        // ---- the final program
        public const int MaxFinalMistakes = 3;           // 3 mistakes are allowed, the 4th seals the cipher
        public const int FinalHints = 1;

        // ---- Code Fixer
        public const int FixerPrograms = 10;
        public const int FixerMistakes = 3;              // the third mistake ends the run
        public const int MaxFixerAttempts = 80;
        public const int FixerProgramCoins = 25;

        // ---- scoring
        public const int StreakBonusStep = 10;
        public const int StreakBonusMax = 50;
        public const int StageBugPenalty = 100;          // for each Bug in the cage at the end of a stage
        public const int GeneralPoints = 500;
        public const int FinalProgramPoints = 1000;
        public const int FinalUnusedMistakePoints = 200;

        // ---- experience
        public const int StageXp = 25;
        public const int RegionXp = 100;
        public const int GeneralXp = 150;
        public const int GameFinishedXp = 1000;
        public const int MaxLevel = 50;

        // ---- coins
        public const int StageCoins = 10;
        public const int RegionCoins = 50;
        public const int GeneralCoins = 100;

        // ---- time
        public const int MinAnswerMs = 300;              // nobody can read a question and click in less
        public const int LateSlackMs = 3000;             // a slow computer may take 3 s more than the limit
        public const int TimeoutToleranceMs = 1000;      // an answer "time ran out" must have waited at least the limit minus 1 s
        public const int FreezeMs = 10000;               // the Freeze power-up
        public const int TimelineSlackMs = 5000;         // the answers may not take more than the run itself plus 5 s

        // ---- Time Attack
        public const int TimeAttackMs = 180000;          // 3 minutes
        public const int TimeAttackWrongPenaltyMs = 5000;
        public const int TimeAttackFlyMs = 5000;
        public const int MaxTimeAttackAnswers = 150;
        public const int MaxTimeAttackFlies = 8;         // provisional cap of the claim "flies caught"

        // ---- the Daily Challenge: the same 10 questions for everyone for one day
        public const int DailyQuestions = 10;
        public const int DailyCoins = 50;
        public const int DailyStreakCoinsStep = 10;
        public const int DailyStreakCoinsMax = 70;

        // ---- Duels (section 12.2 of the server design)
        public const int DuelQuestions = 10;
        public const int DuelHours = 48;                 // a challenge waits 48 hours in the inbox of the friend
        public const int DuelEloFactor = 24;
        public const int DuelStartRating = 1000;
        public const int DuelMaxRating = 4000;
        public const int DuelWinCoins = 100;             // PROPOSAL: only for the first 3 wins of a Bangkok day, so two friends cannot trade wins for coins
        public const int DuelWinCoinsPerDay = 3;
        public const int GhostAnswerMs = 10000;          // Rook answers every question in 10 seconds

        // ---- classes
        public const int MinClassQuestions = 5;
        public const int MaxClassQuestions = 50;
        public const int DefaultClassQuestions = 10;

        // ---- the other modes
        public const int MaxSurvivalAnswers = 400;
        public const int MaxPracticeAnswers = 100;

        public const string Story = "story";
        public const string Practice = "practice";
        public const string TimeAttack = "time_attack";
        public const string CodeFixer = "code_fixer";
        public const string Daily = "daily";
        public const string Survival = "survival";
        public const string Duel = "duel";
        public const string Class = "class";

        public static readonly IReadOnlyList<string> SupportedModes = new[] { Story, Practice, TimeAttack, Survival, CodeFixer, Daily, Duel, Class };

        /// <summary>The regions of the three bands of Time Attack (chapters 1 to 2, 3 to 4, 5 to 6).</summary>
        public static int[] RegionsOfBand(int band)
        {
            switch (band)
            {
                case 1: return new[] { 1, 2 };
                case 2: return new[] { 3, 4 };
                case 3: return new[] { 5, 6 };
                default: return Array.Empty<int>();
            }
        }
    }
}
