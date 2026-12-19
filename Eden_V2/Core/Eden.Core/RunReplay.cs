using System;
using System.Collections.Generic;
using System.Linq;

namespace Eden.Core
{
    /// <summary>
    /// Plays a run again from its answer log, with the real rules, and says what the score, the XP and the coins are (section 8 of the server design).
    /// The game never says which answers were right or how many points they gave: this class finds out. The server uses it to check a run;
    /// the game can use the same class to show the result at once, so the two can never disagree.
    /// Supported modes are listed in GameRules.SupportedModes.
    /// </summary>
    public static class RunReplay
    {
        private static readonly HashSet<string> PowerUps = new HashSet<string> { "fifty_fifty", "freeze", "shield", "extra_hint", "streak_saver" };

        public static ReplayResult Run(ReplayInput input)
        {
            var engine = new Engine(input);
            engine.Execute();
            return engine.Result;
        }

        private sealed class Engine
        {
            private readonly ReplayInput _in;
            private readonly BugCage _cage = new BugCage();
            private bool _stageWrong;   // a wrong answer in the stage that is going on
            private readonly HashSet<int> _seen = new HashSet<int>();
            private int _streak;
            private bool _shieldPending, _streakSaverPending;
            private int _lastSeq;
            public ReplayResult Result { get; } = new ReplayResult();

            public Engine(ReplayInput input) { _in = input; _poolSize = input.PoolSize; }

            private bool Reject(string reason, int seq)
            {
                Result.Accepted = false;
                Result.RejectReason = reason;
                Result.RejectSeq = seq;
                return false;
            }

            // ------------------------------------------------------------------------------------------------------------- the run
            public void Execute()
            {
                var answers = _in.Answers;
                if (!GameRules.SupportedModes.Contains(_in.Mode)) { Reject(RejectReasons.ModeNotSupported, 0); return; }
                if (answers.Count == 0) { Reject(RejectReasons.BadSequence, 1); return; }
                for (var i = 0; i < answers.Count; i++)
                    if (answers[i].Seq != i + 1) { Reject(RejectReasons.BadSequence, answers[i].Seq); return; }

                var isFinale = _in.Mode == GameRules.Story && _in.RegionId == 7;
                var max = isFinale ? GameRules.MaxFinaleAttempts
                        : _in.Mode == GameRules.Story ? GameRules.MaxStoryAnswers
                        : _in.Mode == GameRules.Practice ? GameRules.MaxPracticeAnswers
                        : _in.Mode == GameRules.TimeAttack ? GameRules.MaxTimeAttackAnswers
                        : _in.Mode == GameRules.CodeFixer ? GameRules.MaxFixerAttempts
                     : _in.Mode == GameRules.Daily ? GameRules.DailyQuestions
                     : _in.Mode == GameRules.Duel ? GameRules.DuelQuestions
                     : _in.Mode == GameRules.Class ? GameRules.MaxClassQuestions : GameRules.MaxSurvivalAnswers;
                if (answers.Count > max) { Reject(RejectReasons.TooManyAnswers, max + 1); return; }

                switch (_in.Mode)
                {
                    case GameRules.Story: if (isFinale) Finale(); else Story(); break;
                    case GameRules.Practice: Practice(); break;
                    case GameRules.TimeAttack: TimeAttack(); break;
                    case GameRules.CodeFixer: CodeFixer(); break;
                    case GameRules.Daily: case GameRules.Duel: case GameRules.Class: FixedSet(); break;
                    default: Survival(); break;
                }
                if (!Result.Accepted) return;

                // the answers cannot take more time than the run itself (a pause makes the run longer than the answers, never shorter)
                if (!isFinale)
                {
                    long total = 0;
                    foreach (var a in answers) total += a.TimeMs;
                    if (total > _in.DurationMs + GameRules.TimelineSlackMs) { Reject(RejectReasons.TimelineImpossible, answers.Count); return; }
                }

                // the end that the game reported must be the end of the replay
                if (_in.ClaimedResult != Result.Result || (_in.ClaimedBugs.HasValue && _in.ClaimedBugs.Value != Result.BugsAtEnd))
                    Reject(RejectReasons.ReplayMismatch, answers.Count);
            }

            // ------------------------------------------------------------------------------------------------------------- one answer
            private sealed class Step
            {
                public bool Correct;
                public bool TimedOut;
                public int Points;
                public bool BugAdded;
            }

            /// <summary>
            /// Checks and applies one question. Returns null when the answer is refused (the reason is then in the result).
            /// <paramref name="endsRun"/>: this answer is the one that ends the run (Time Attack), so a short time is allowed.
            /// </summary>
            private Step? Play(ReplayAnswer a, int limitMs, int multiplierTenths, HintRule hint, bool powerUpsAllowed, bool useCage, bool endsRun = false, int extraAllowanceMs = 0)
            {
                _lastSeq = a.Seq;
                var q = a.Question;
                if (q == null || a.Program != null) { Reject(RejectReasons.BadAnswer, a.Seq); return null; }

                if (!_seen.Add(q.Id))
                {
                    if (_in.Mode != GameRules.Survival || _seen.Count < _poolSize) { Reject(RejectReasons.DuplicateQuestion, a.Seq); return null; }
                    _seen.Clear();   // Survival may ask a question again after the whole pool has been used
                    _seen.Add(q.Id);
                }

                // what the player chose
                bool timedOut, correct;
                if (q.IsOrderLines)
                {
                    var order = a.GivenOrder;
                    timedOut = order == null || order.Length == 0;
                    if (timedOut) correct = false;
                    else
                    {
                        var n = q.CorrectOrder?.Length ?? 0;
                        if (order!.Length != n || !order.OrderBy(x => x).SequenceEqual(Enumerable.Range(0, n))) { Reject(RejectReasons.BadAnswer, a.Seq); return null; }
                        correct = order.SequenceEqual(q.CorrectOrder!);
                    }
                }
                else
                {
                    timedOut = a.GivenIndex == -1;
                    if (a.GivenIndex < -1 || a.GivenIndex >= q.ChoiceCount) { Reject(RejectReasons.BadAnswer, a.Seq); return null; }
                    correct = !timedOut && a.GivenIndex == q.CorrectIndex;
                }

                if (!CheckAids(a, hint, powerUpsAllowed)) return null;
                // time
                var freeze = a.PowerUp == "freeze";
                var allowedMs = limitMs + (freeze ? GameRules.FreezeMs : 0);
                if (!(endsRun && timedOut) && a.TimeMs < GameRules.MinAnswerMs) { Reject(RejectReasons.TooFast, a.Seq); return null; }
                if (a.TimeMs > allowedMs + GameRules.LateSlackMs + extraAllowanceMs) { Reject(RejectReasons.TooSlow, a.Seq); return null; }
                if (timedOut && !endsRun && a.TimeMs < allowedMs - GameRules.TimeoutToleranceMs) { Reject(RejectReasons.BadAnswer, a.Seq); return null; }

                var timeUsed = freeze ? Math.Max(0, a.TimeMs - GameRules.FreezeMs) : a.TimeMs;
                return ApplyAnswer(a, correct, timedOut, limitMs, timeUsed, multiplierTenths, useCage);
            }

            private bool CheckAids(ReplayAnswer a, HintRule hint, bool powerUpsAllowed)
            {
                // power-ups and hints
                var powerUp = a.PowerUp;
                if (powerUp != null)
                {
                    if (!powerUpsAllowed || !PowerUps.Contains(powerUp)) { Reject(RejectReasons.PowerUpNotAllowed, a.Seq); return false; }
                    Result.PowerUpsUsed[powerUp] = (Result.PowerUpsUsed.TryGetValue(powerUp, out var used) ? used : 0) + 1;
                }
                var extraHint = powerUp == "extra_hint";
                if (a.UsedHint || extraHint)
                {
                    Result.HintsUsed++;
                    // Free: a hint for every question. Shop: only the paid one (the Extra Hint). None: no hint (the Crown Wasp's decree, and the modes without hints).
                    if (hint == HintRule.None || (hint == HintRule.Shop && !extraHint)) { Reject(RejectReasons.HintNotAllowed, a.Seq); return false; }
                }

                return true;
            }

            private Step ApplyAnswer(ReplayAnswer a, bool correct, bool timedOut, int limitMs, int timeUsed, int multiplierTenths, bool useCage)
            {
                if (a.PowerUp == "shield") _shieldPending = true;
                if (a.PowerUp == "streak_saver") _streakSaverPending = true;
                var step = new Step { Correct = correct, TimedOut = timedOut };
                _stageWrong |= !correct;
                if (correct)
                {
                    step.Points = AwardCorrect(limitMs, timeUsed, multiplierTenths);
                    Result.Coins += Scoring.AnswerCoins(limitMs, timeUsed);
                    if (useCage && _cage.AddCorrect()) Result.BugsRemoved++;
                }
                else
                {
                    var saver = _streakSaverPending;
                    var shield = _shieldPending;
                    _streakSaverPending = false;
                    _shieldPending = false;
                    if (useCage) step.BugAdded = _cage.AddWrong(shield, saver);
                    if (!saver) _streak = 0;
                    Result.WrongAnswers++;
                }
                Result.Answers.Add(new AnswerOutcome { Seq = a.Seq, IsCorrect = correct, TimedOut = timedOut, Points = step.Points, BugAdded = step.BugAdded });
                return step;
            }

            private int AwardCorrect(int limitMs, int timeUsed, int multiplierTenths)
            {
                _streak++;
                var points = Scoring.AnswerPoints(limitMs, timeUsed, multiplierTenths, _streak);
                Result.Score += points;
                Result.Xp += Scoring.AnswerXp(limitMs, timeUsed, multiplierTenths);
                Result.CorrectAnswers++;
                if (timeUsed < 3000) Result.FastCorrect++;
                Result.LongestStreak = Math.Max(Result.LongestStreak, _streak);
                return points;
            }

            private readonly int _poolSize;

            // ------------------------------------------------------------------------------------------------------------- Practice
            private void Practice()
            {
                if (!Regions.Exists(_in.RegionId) || _in.RegionId == 7) { Reject(RejectReasons.WrongRegion, 1); return; }
                var region = Regions.Get(_in.RegionId);
                foreach (var a in _in.Answers)
                {
                    if (a.Question != null && a.Question.RegionId != _in.RegionId) { Reject(RejectReasons.WrongRegion, a.Seq); return; }
                    if (Play(a, region.TimeLimitMs, region.MultiplierTenths, HintRule.Free, true, false) == null) return;
                }
                Result.Result = _in.ClaimedResult == "abandoned" ? "abandoned" : "finished";
                Result.Xp = (Result.Xp + 1) / 2;   // Practice gives half of the XP and no coins
                Result.Coins = 0;
            }

            // ------------------------------------------------------------------------------------------------------------- Time Attack
            private void TimeAttack()
            {
                var regions = GameRules.RegionsOfBand(_in.Band);
                if (regions.Length == 0) { Reject(RejectReasons.WrongRegion, 1); return; }
                Result.FliesCounted = Math.Max(0, Math.Min(_in.ClaimedFlies, GameRules.MaxTimeAttackFlies));
                Result.FliesCapped = _in.ClaimedFlies > GameRules.MaxTimeAttackFlies;
                var budget = (long)GameRules.TimeAttackMs + (long)Result.FliesCounted * GameRules.TimeAttackFlyMs;
                long used = 0;
                var ended = false;
                foreach (var a in _in.Answers)
                {
                    if (ended) { Reject(RejectReasons.TooManyAnswers, a.Seq); return; }
                    var q = a.Question;
                    if (q != null && !regions.Contains(q.RegionId)) { Reject(RejectReasons.WrongRegion, a.Seq); return; }
                    if (q != null && (!Regions.Exists(q.RegionId) || Regions.Get(q.RegionId).TimeLimitSeconds == null)) { Reject(RejectReasons.WrongRegion, a.Seq); return; }
                    var region = q == null ? Regions.Get(regions[0]) : Regions.Get(q.RegionId);
                    // the answer that uses up the clock may be short: the game cuts the last question when the 3 minutes end
                    var endsRun = used + a.TimeMs + (a.GivenIndex == -1 ? GameRules.TimeAttackWrongPenaltyMs : 0) >= budget;
                    var step = Play(a, region.TimeLimitMs, region.MultiplierTenths, HintRule.None, true, false, endsRun);
                    if (step == null) return;
                    used += a.TimeMs + (step.Correct ? 0 : GameRules.TimeAttackWrongPenaltyMs);
                    if (used >= budget) ended = true;
                }
                Result.Result = ended ? "finished" : "abandoned";
            }

            // ------------------------------------------------------------------------------------------------------------- Daily Challenge, Duel and Class
            /// <summary>
            /// A fixed set of questions: the same 10 for everyone for one day (Daily Challenge), the 10 of a Duel, or the set of a class. No Bugs, no hints, no power-ups.
            /// Which questions they are, and who may play them, is checked by the server. A Duel pays no coins for the answers (the winner gets them from the server),
            /// and Class Mode gives XP and no coins.
            /// </summary>
            private void FixedSet()
            {
                var expected = _in.ExpectedQuestions > 0 ? _in.ExpectedQuestions : _in.Mode == GameRules.Class ? GameRules.DefaultClassQuestions : GameRules.DailyQuestions;
                if (_in.Answers.Count > expected) { Reject(RejectReasons.TooManyAnswers, expected + 1); return; }
                foreach (var a in _in.Answers)
                {
                    var q = a.Question;
                    if (q != null && (q.RegionId < 1 || q.RegionId > 6)) { Reject(RejectReasons.WrongRegion, a.Seq); return; }
                    var region = Regions.Get(q?.RegionId ?? 1);
                    if (Play(a, region.TimeLimitMs, region.MultiplierTenths, HintRule.None, false, false) == null) return;
                }
                Result.Result = _in.Answers.Count == expected ? "finished" : "abandoned";
                if (_in.Mode != GameRules.Daily) Result.Coins = 0;
            }

            // ------------------------------------------------------------------------------------------------------------- Survival
            private void Survival()
            {
                foreach (var a in _in.Answers)
                {
                    if (_cage.IsFull) { Reject(RejectReasons.TooManyAnswers, a.Seq); return; }
                    var q = a.Question;
                    if (q != null && (q.RegionId < 1 || q.RegionId > 6)) { Reject(RejectReasons.WrongRegion, a.Seq); return; }
                    var region = Regions.Get(q?.RegionId ?? 1);
                    if (Play(a, region.TimeLimitMs, region.MultiplierTenths, HintRule.None, true, true) == null) return;
                }
                Result.BugsAtEnd = _cage.Bugs;
                Result.Result = _cage.IsFull ? "finished" : "abandoned";   // Survival ends when the fifth Bug comes
            }

            // A sound line takes no choice. A faulty line requires a real choice and can only pay once.
            private bool CheckRepair(ReplayAnswer a, ProgramFacts current, HashSet<int> fixedLines, out bool correct)
            {
                correct = false;
                if (a.ProgramTimedOut || a.Program?.Id != current.Id || a.ProgramLine < 1 ||
                    a.ProgramLine > current.LineCount || fixedLines.Contains(a.ProgramLine))
                    return Reject(RejectReasons.BadAnswer, a.Seq);
                var error = current.Errors.FirstOrDefault(e => e.Line == a.ProgramLine);
                if (error == null) return a.ProgramFix == -1 || Reject(RejectReasons.BadAnswer, a.Seq);
                if (a.ProgramFix < 0 || a.ProgramFix >= error.FixCount) return Reject(RejectReasons.BadAnswer, a.Seq);
                correct = a.ProgramFix == error.CorrectFix;
                if (correct) fixedLines.Add(error.Line);
                return true;
            }

            // Code Fixer has no Bug cage or countdown. A repair earns points once, and only a completed program pays coins.
            private void CodeFixer()
            {
                ProgramFacts? current = null;
                var fixedLines = new HashSet<int>();
                var finished = false;
                foreach (var a in _in.Answers)
                {
                    if (finished) { Reject(RejectReasons.TooManyAnswers, a.Seq); return; }
                    var program = a.Program;
                    if (a.Question != null || program == null || program.Kind != "fixer" ||
                        program.Difficulty is < 1 or > 4 || program.Errors.Count is < 1 or > 3)
                    { Reject(RejectReasons.BadAnswer, a.Seq); return; }
                    if (a.PowerUp != null) { Reject(RejectReasons.PowerUpNotAllowed, a.Seq); return; }
                    if (a.UsedHint) { Reject(RejectReasons.HintNotAllowed, a.Seq); return; }
                    if (a.TimeMs < GameRules.MinAnswerMs) { Reject(RejectReasons.TooFast, a.Seq); return; }

                    if (current == null)
                    {
                        if (!_seen.Add(program.Id)) { Reject(RejectReasons.DuplicateQuestion, a.Seq); return; }
                        current = program;
                        fixedLines.Clear();
                    }
                    if (!CheckRepair(a, current, fixedLines, out var correct)) return;

                    var outcome = new AnswerOutcome { Seq = a.Seq };
                    if (correct)
                    {
                        outcome.IsCorrect = true;
                        // Beginner through Legend use the first four difficulty multipliers, without a speed bonus.
                        outcome.Points = AwardCorrect(0, a.TimeMs, Regions.Get(current.Difficulty).MultiplierTenths);
                        if (fixedLines.Count == current.Errors.Count)
                        {
                            Result.FixerProgramsCompleted++;
                            Result.Coins += GameRules.FixerProgramCoins;
                            current = null;
                        }
                    }
                    else
                    {
                        _streak = 0;
                        Result.WrongAnswers++;
                    }
                    Result.Answers.Add(outcome);
                    finished = Result.FixerProgramsCompleted == GameRules.FixerPrograms || Result.WrongAnswers == GameRules.FixerMistakes;
                }
                Result.Result = finished ? "finished" : "abandoned";
            }

            private sealed class ScorpionFight
            {
                // Question ids and program ids come from different tables.
                public readonly HashSet<int> Seen = new HashSet<int>();
                public readonly HashSet<int> FixedLines = new HashSet<int>();
                public ProgramFacts? Current;
                public int ElapsedMs;
                public bool Frozen;
            }

            private bool PlayScorpion(ReplayAnswer a, ScorpionFight fight, RegionRule region, out int damage)
            {
                damage = 0;
                var program = a.Program;
                if (a.Question != null || program == null || program.Kind != "scorpion" || program.Errors.Count < 3)
                    return Reject(RejectReasons.BadAnswer, a.Seq);
                if (fight.Current == null)
                {
                    if (!fight.Seen.Add(program.Id)) return Reject(RejectReasons.DuplicateQuestion, a.Seq);
                    fight.Current = program;
                }
                if (fight.Current.Id != program.Id) return Reject(RejectReasons.BadAnswer, a.Seq);

                // Each entry contributes only the time since the previous attempt. Freeze extends this clock once.
                const int limit = GameRules.ScorpionProgramMs;
                var allowed = limit + (fight.Frozen ? GameRules.FreezeMs : 0);
                if (!a.ProgramTimedOut && fight.ElapsedMs >= allowed) return Reject(RejectReasons.TooSlow, a.Seq);
                if (!CheckAids(a, region.Hint, true)) return false;
                if (a.PowerUp == "freeze")
                {
                    if (fight.Frozen || fight.ElapsedMs >= allowed) return Reject(RejectReasons.PowerUpNotAllowed, a.Seq);
                    fight.Frozen = true;
                    allowed += GameRules.FreezeMs;
                }
                if (a.TimeMs < (a.ProgramTimedOut ? 0 : GameRules.MinAnswerMs)) return Reject(RejectReasons.TooFast, a.Seq);
                if (a.TimeMs > allowed + GameRules.LateSlackMs - fight.ElapsedMs) return Reject(RejectReasons.TooSlow, a.Seq);
                fight.ElapsedMs += a.TimeMs;

                var correct = false;
                if (a.ProgramTimedOut)
                {
                    if (a.ProgramLine != 0 || a.ProgramFix != -1 || fight.ElapsedMs < allowed - GameRules.TimeoutToleranceMs)
                        return Reject(RejectReasons.BadAnswer, a.Seq);
                }
                else if (!CheckRepair(a, fight.Current, fight.FixedLines, out correct)) return false;

                var timeUsed = Math.Max(0, fight.ElapsedMs - (allowed - limit));
                ApplyAnswer(a, correct, a.ProgramTimedOut, limit, timeUsed, region.MultiplierTenths, true);
                if (fight.FixedLines.Count == fight.Current.Errors.Count)
                {
                    damage = GameRules.ScorpionProgramDamage;
                    Result.ScorpionProgramsCompleted++;
                    fight.Current = null;
                    fight.FixedLines.Clear();
                }
                // A timeout costs a mistake and restarts only the clock. Paid lines stay fixed.
                if (a.ProgramTimedOut || fight.Current == null)
                {
                    fight.ElapsedMs = 0;
                    fight.Frozen = false;
                }
                return true;
            }

            // ------------------------------------------------------------------------------------------------------------- Story: the Prologue and the six regions
            private void Story()
            {
                if (_in.RegionId < 0 || _in.RegionId > 6) { Reject(RejectReasons.WrongRegion, 1); return; }
                var region = Regions.Get(_in.RegionId);
                var prologue = _in.RegionId == 0;
                var stageAnswers = 0;
                var inFight = false;
                var hitPoints = GameRules.GeneralHitPoints;
                var scorpion = _in.RegionId == 6 ? new ScorpionFight() : null;
                var fightAnswers = 0;
                var loopWormUsed = false;
                var done = false;

                foreach (var a in _in.Answers)
                {
                    if (done || _cage.IsFull) { Reject(RejectReasons.TooManyAnswers, a.Seq); return; }
                    if (a.Question != null && a.Question.RegionId != _in.RegionId) { Reject(RejectReasons.WrongRegion, a.Seq); return; }

                    var damage = 0;
                    if (inFight && scorpion != null)
                    {
                        if (!PlayScorpion(a, scorpion, region, out damage)) return;
                    }
                    else
                    {
                        var limitMs = region.TimeLimitMs;
                        if (inFight && _in.RegionId == 5) limitMs = Math.Max(8, 30 - fightAnswers) * 1000;   // Leak Slug
                        var extra = inFight && _in.RegionId == 2 && !loopWormUsed ? limitMs : 0;             // Loop Worm
                        var step = Play(a, limitMs, region.MultiplierTenths, region.Hint, true, true, false, extra);
                        if (step == null) return;
                        if (extra > 0 && a.TimeMs > limitMs + GameRules.LateSlackMs) loopWormUsed = true;
                        // The Scroll Beetle loses two hit points for lines in the right order.
                        if (inFight && step.Correct) damage = _in.RegionId == 3 && a.Question!.IsOrderLines ? 2 : 1;
                    }
                    if (_cage.IsFull) { Result.Result = "lost"; done = true; continue; }   // the next answer, if any, is refused above

                    if (prologue)
                    {
                        stageAnswers++;
                        if (stageAnswers == GameRules.PrologueQuestions) { Result.Result = "won"; done = true; }
                        continue;
                    }

                    if (!inFight)
                    {
                        stageAnswers++;
                        if (stageAnswers < GameRules.QuestionsPerStage) continue;
                        // the end of a stage: the Bugs left in the cage cost points, and the stage gives XP and coins
                        stageAnswers = 0;
                        Result.StagesCleared++;
                        if (!_stageWrong) Result.PerfectStages++;
                        _stageWrong = false;
                        Result.Score = Math.Max(0, Result.Score - GameRules.StageBugPenalty * _cage.Bugs);
                        Result.Xp += GameRules.StageXp;
                        Result.Coins += GameRules.StageCoins;
                        if (Result.StagesCleared == GameRules.StagesPerRegion) inFight = true;
                    }
                    else
                    {
                        fightAnswers++;
                        hitPoints -= damage;
                        if (hitPoints > 0) continue;
                        Result.GeneralDefeated = true;
                        Result.RegionCleared = true;
                        Result.Score += GameRules.GeneralPoints;
                        Result.Xp += GameRules.GeneralXp + GameRules.RegionXp;
                        Result.Coins += GameRules.GeneralCoins + GameRules.RegionCoins;
                        var before = _cage.Bugs;
                        _cage.Remove(GameRules.GeneralRemovesBugs);
                        Result.BugsRemoved += before - _cage.Bugs;
                        Result.Result = "won";
                        done = true;
                    }
                }

                if (!done) Result.Result = "abandoned";
                Result.BugsAtEnd = _cage.Bugs;
            }

            // ------------------------------------------------------------------------------------------------------------- Story: the finale (the final program)
            private void Finale()
            {
                ProgramFacts? program = null;
                var fixedLines = new HashSet<int>();
                var mistakes = 0;
                var hintsLeft = GameRules.FinalHints;
                var done = false;

                foreach (var a in _in.Answers)
                {
                    _lastSeq = a.Seq;
                    if (done || _cage.IsFull) { Reject(RejectReasons.TooManyAnswers, a.Seq); return; }
                    if (a.Program == null || a.Program.Kind != "final" || a.Question != null) { Reject(RejectReasons.BadAnswer, a.Seq); return; }
                    program ??= a.Program;
                    if (a.Program.Id != program.Id) { Reject(RejectReasons.BadAnswer, a.Seq); return; }
                    if (a.PowerUp != null) { Reject(RejectReasons.PowerUpNotAllowed, a.Seq); return; }   // no power-ups in the final challenge
                    if (a.UsedHint) { if (hintsLeft <= 0) { Reject(RejectReasons.HintNotAllowed, a.Seq); return; } hintsLeft--; }
                    if (a.ProgramLine < 1 || a.ProgramLine > program.LineCount) { Reject(RejectReasons.BadAnswer, a.Seq); return; }

                    var error = program.Errors.FirstOrDefault(e => e.Line == a.ProgramLine);
                    var outcome = new AnswerOutcome { Seq = a.Seq };
                    if (error == null)
                    {
                        // a line that has no error: a Bug goes into the cage
                        outcome.BugAdded = _cage.AddWrong(false, false);
                        Result.WrongAnswers++;
                    }
                    else
                    {
                        if (fixedLines.Contains(error.Line) || a.ProgramFix < 0 || a.ProgramFix >= error.FixCount) { Reject(RejectReasons.BadAnswer, a.Seq); return; }
                        if (a.ProgramFix == error.CorrectFix) { fixedLines.Add(error.Line); outcome.IsCorrect = true; Result.CorrectAnswers++; }
                        else { mistakes++; Result.WrongAnswers++; }
                    }
                    Result.Answers.Add(outcome);

                    if (_cage.IsFull || mistakes > GameRules.MaxFinalMistakes) { Result.Result = "lost"; done = true; }   // the 4th mistake seals the cipher
                    else if (fixedLines.Count == program.Errors.Count)
                    {
                        Result.FinalProgramFixed = true;
                        Result.Score = GameRules.FinalProgramPoints + GameRules.FinalUnusedMistakePoints * (GameRules.MaxFinalMistakes - mistakes);
                        Result.Xp = GameRules.GameFinishedXp;
                        Result.Result = "won";
                        done = true;
                    }
                }
                if (!done) Result.Result = "abandoned";
                Result.BugsAtEnd = _cage.Bugs;
            }
        }
    }
}
