using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Eden.Core;

// Checks the game rules and the question files without opening Unity.
// Run from the project folder:  dotnet run --project Tools/RulesTest
public static class Program
{
    private static int failed;

    private static void Check(bool ok, string what)
    {
        if (!ok) failed++;
        Console.WriteLine((ok ? "  ok    " : "  FAIL  ") + what);
    }

    private static QuestionSet LoadSet(string path)
    {
        var options = new JsonSerializerOptions { IncludeFields = true };
        return JsonSerializer.Deserialize<QuestionSet>(File.ReadAllText(path), options);
    }

    private static GameSession NewGame(string path)
    {
        var session = new GameSession(new QuestionBank(LoadSet(path), 1));
        session.Start();
        return session;
    }

    private static int WrongChoice(Question q) { return (q.correctIndex + 1) % q.choices.Length; }

    public static int Main(string[] args)
    {
        string dir = args.Length > 0 ? args[0] : Path.Combine("Assets", "Resources", "Questions");
        foreach (var file in Directory.GetFiles(dir, "*.json"))
        {
            Console.WriteLine("Question file: " + Path.GetFileName(file));
            CheckData(LoadSet(file));
            CheckRules(file);
        }
        Console.WriteLine(failed == 0 ? "ALL CHECKS PASSED" : failed + " CHECK(S) FAILED");
        return failed == 0 ? 0 : 1;
    }

    private static void CheckData(QuestionSet set)
    {
        Language lang;
        Check(Enum.TryParse(set.language, true, out lang), "language name is one of the 9 languages");

        var ids = new HashSet<int>();
        bool shape = true, hints = true;
        foreach (var q in set.questions)
        {
            Difficulty d; QuestionType t;
            shape &= ids.Add(q.id) && Enum.TryParse(q.difficulty, true, out d) && Enum.TryParse(q.type, true, out t)
                     && !string.IsNullOrWhiteSpace(q.text) && !string.IsNullOrWhiteSpace(q.explanation)
                     && q.choices != null && q.choices.Length == 4
                     && q.correctIndex >= 0 && q.correctIndex < 4
                     && new HashSet<string>(q.choices).Count == 4;
            if (GameRules.HintAllowed(q.Difficulty)) hints &= !string.IsNullOrWhiteSpace(q.hint);
        }
        Check(shape, "every question has a unique id, a valid level and type, text, 4 different choices and an answer");
        Check(hints, "every Professional and Legend question has a hint");

        var bank = new QuestionBank(set);
        foreach (Difficulty d in Enum.GetValues(typeof(Difficulty)))
            Check(bank.GetAll(d).Count >= GameRules.QuestionCount(d) + 5,
                  d + " has " + bank.GetAll(d).Count + " questions (needs " + GameRules.QuestionCount(d) +
                  " per play + 5 more for a different mix)");

        // ---- every play draws a random mix: the right number, no question twice, and not the same set every time
        bool drawsOk = true, mixes = true;
        foreach (Difficulty d in Enum.GetValues(typeof(Difficulty)))
        {
            var seen = new HashSet<string>();
            for (int play = 0; play < 20; play++)
            {
                var drawn = new QuestionBank(set, play).DrawLevel(d);
                var drawnIds = new HashSet<int>();
                foreach (var q in drawn) drawnIds.Add(q.id);
                drawsOk &= drawn.Count == GameRules.QuestionCount(d) && drawnIds.Count == drawn.Count;
                var sorted = new List<int>(drawnIds);
                sorted.Sort();
                seen.Add(string.Join(",", sorted));
            }
            mixes &= seen.Count > 1;
        }
        Check(drawsOk, "each play draws 12, 10, 8 and 5 questions, never the same question twice in a level");
        Check(mixes, "20 plays do not all get the same questions: each level gives a different mix");

        var f = set.finalChallenge;
        bool finalOk = f != null && f.lines.Length > 0 && f.errors.Length >= 2 && !string.IsNullOrEmpty(f.passcode);
        if (finalOk)
            foreach (var e in f.errors)
                finalOk &= e.line >= 1 && e.line <= f.lines.Length && e.fixChoices.Length >= 2
                           && e.correctFixIndex >= 0 && e.correctFixIndex < e.fixChoices.Length;
        Check(finalOk, "the final program has valid error lines, fix choices and a passcode");

        // The final screen has room for 16 program lines and 4 fix choices (see EdenSceneBuilder).
        bool fits = f != null && f.lines.Length <= 16;
        if (fits)
            foreach (var e in f.errors)
                fits &= e.fixChoices.Length <= 4 && !string.IsNullOrWhiteSpace(f.lines[e.line - 1]);
        Check(fits, "the final program fits the screen: at most 16 lines, at most 4 fixes, no error on a blank line");

        bool clues = f != null;
        if (clues)
            foreach (var e in f.errors)
                clues &= !string.IsNullOrWhiteSpace(e.hint);
        Check(clues, "every error of the final program has a hint (a clue for the final-challenge hint)");
    }

    private static void CheckRules(string path)
    {
        // ---- a perfect run reaches the final challenge and wins
        var g = NewGame(path);
        int asked = 0;
        bool levelsOk = true;
        while (true)
        {
            int inLevel = 0;
            while (g.State == GameState.Playing)
            {
                g.BeginQuestion();
                levelsOk &= g.Timer.TimeLimit == GameRules.TimeLimit(g.Level);
                levelsOk &= g.HintAvailable == GameRules.HintAllowed(g.Level);
                levelsOk &= (g.UseHint() != null) == GameRules.HintAllowed(g.Level);
                g.SubmitAnswer(g.CurrentQuestion.correctIndex);
                inLevel++; asked++;
            }
            levelsOk &= inLevel == GameRules.QuestionCount(g.Level);
            if (GameRules.IsLastLevel(g.Level)) break;
            g.NextLevel();
        }
        Check(asked == 35 && levelsOk, "a perfect run asks 12 + 10 + 8 + 5 = 35 questions with the right timer and hints");
        Check(g.State == GameState.LevelComplete && g.Cell.BugCount == 0, "after Legend the level is complete with 0 bugs");

        g.StartFinalChallenge();
        Check(g.Final.RevealPasscode() == null, "the passcode is hidden while the program has errors");
        var data = LoadSet(path).finalChallenge;
        foreach (var e in data.errors)
        {
            Check(g.SelectLine(e.line) == FixResult.NeedsFix, "line " + e.line + " is reported as wrong");
            g.SubmitFix(e.line, e.correctFixIndex);
        }
        Check(g.State == GameState.Victory && g.Final.Mistakes == 0, "fixing every error gives the victory ending");
        Check(g.Final.RevealPasscode() == data.passcode, "the passcode is revealed: " + g.Final.RevealPasscode());

        // ---- bug cell: wrong adds a bug, 3 correct in a row remove one
        g = NewGame(path);
        var r = g.SubmitAnswer(WrongChoice(g.CurrentQuestion));
        Check(r.BugAdded && g.Cell.BugCount == 1, "a wrong answer adds 1 bug");
        g.SubmitAnswer(g.CurrentQuestion.correctIndex);
        g.SubmitAnswer(g.CurrentQuestion.correctIndex);
        Check(g.Cell.BugCount == 1, "2 correct answers in a row do not remove the bug yet");
        r = g.SubmitAnswer(g.CurrentQuestion.correctIndex);
        Check(r.BugRemoved && g.Cell.BugCount == 0, "the 3rd correct answer in a row removes the bug");

        g.SubmitAnswer(WrongChoice(g.CurrentQuestion));
        g.SubmitAnswer(g.CurrentQuestion.correctIndex);
        g.SubmitAnswer(g.CurrentQuestion.correctIndex);
        g.SubmitAnswer(WrongChoice(g.CurrentQuestion));
        g.SubmitAnswer(g.CurrentQuestion.correctIndex);
        Check(g.Cell.BugCount == 2 && g.Cell.CorrectStreak == 1, "a wrong answer resets the streak");

        // ---- time running out counts as wrong
        g = NewGame(path);
        g.BeginQuestion();
        bool rang = g.Timer.Tick(GameRules.TimeLimit(Difficulty.Beginner) - 1f);
        bool rang2 = g.Timer.Tick(2f);
        r = g.TimeUp();
        Check(!rang && rang2 && r.TimedOut && !r.IsCorrect && g.Cell.BugCount == 1, "time running out counts as a wrong answer");

        // ---- pause holds the timer, and resume never starts a timer that was not running
        g = NewGame(path);
        g.BeginQuestion();
        g.Timer.Tick(5f);
        g.Timer.Pause();
        bool movedWhilePaused = g.Timer.Tick(100f) || g.Timer.TimeLeft != GameRules.TimeLimit(Difficulty.Beginner) - 5f;
        g.Timer.Resume();
        Check(!movedWhilePaused && g.Timer.IsRunning && !g.Timer.IsPaused,
              "a paused timer does not count down, and resume goes on from the same time");
        g.SubmitAnswer(g.CurrentQuestion.correctIndex);   // the result is on screen: the timer is stopped
        g.Timer.Pause();
        g.Timer.Resume();
        Check(!g.Timer.IsRunning, "pausing and resuming on a result screen does not start the timer");
        g.Timer.Pause();
        g.Timer.Resume();
        bool rangLater = g.Timer.Tick(1000f);
        Check(!rangLater && g.Cell.BugCount == 0, "so the next question cannot run out of time before it is shown");

        // ---- 5 bugs end the game
        g = NewGame(path);
        for (int i = 0; i < 4; i++) g.SubmitAnswer(WrongChoice(g.CurrentQuestion));
        Check(g.State == GameState.Playing && g.Cell.BugCount == 4, "4 bugs: the game goes on");
        r = g.SubmitAnswer(WrongChoice(g.CurrentQuestion));
        Check(r.GameOver && g.State == GameState.GameOver, "5 bugs: game over");

        // ---- bugs carry over to the next level
        g = NewGame(path);
        while (g.QuestionNumber < g.QuestionsInLevel) g.SubmitAnswer(g.CurrentQuestion.correctIndex);
        r = g.SubmitAnswer(WrongChoice(g.CurrentQuestion));   // wrong on the last Beginner question
        int before = g.Cell.BugCount;
        Check(r.LevelCompleted && before == 1, "the level ends after its last question even when that answer is wrong");
        g.NextLevel();
        Check(g.Level == Difficulty.Amateur && g.Cell.BugCount == before, "bugs stay in the cell when the next level starts");

        // ---- the streak does not count while the cell is empty
        g = NewGame(path);
        for (int i = 0; i < 4; i++) g.SubmitAnswer(g.CurrentQuestion.correctIndex);
        Check(g.Cell.CorrectStreak == 0, "correct answers with no bug in the cell do not build a streak");

        // ---- final challenge: a wrong fix is a mistake, 3 allowed, the 4th is the bad ending
        var first = LoadSet(path).finalChallenge.errors[0];
        int wrongFix = (first.correctFixIndex + 1) % first.fixChoices.Length;
        g = AtFinal(path);
        for (int i = 0; i < 3; i++) g.SubmitFix(first.line, wrongFix);
        Check(g.Final.Mistakes == 3 && g.State == GameState.FinalChallenge, "3 wrong fixes in the final challenge are allowed");
        g.SubmitFix(first.line, wrongFix);
        Check(g.State == GameState.BadEnding && g.Final.RevealPasscode() == null, "the 4th wrong fix is the bad ending");

        // ---- final challenge: picking a line with no error adds a bug to the cell
        g = AtFinal(path);
        int fineLine = 1;
        while (g.Final.GetError(fineLine) != null) fineLine++;
        Check(g.SelectLine(fineLine) == FixResult.LineIsFine && g.Cell.BugCount == 1 && g.Final.Mistakes == 0,
              "picking a line with no error adds a bug to the cell, not a mistake");
        for (int i = 0; i < 3; i++) g.SelectLine(fineLine);
        Check(g.State == GameState.FinalChallenge && g.Cell.BugCount == 4, "4 bugs in the final challenge: it goes on");
        g.SelectLine(fineLine);
        Check(g.State == GameState.GameOver, "the 5th bug in the final challenge is game over");

        CheckFinalMore(path);
    }

    // More final challenge cases: mixing mistakes and bugs, limits, and starting again.
    private static void CheckFinalMore(string path)
    {
        var data = LoadSet(path).finalChallenge;
        var first = data.errors[0];
        int wrongFix = (first.correctFixIndex + 1) % first.fixChoices.Length;
        int fineLine = 1;
        while (data.errors.Length > 0 && Array.Exists(data.errors, e => e.line == fineLine)
               || string.IsNullOrWhiteSpace(data.lines[fineLine - 1])) fineLine++;

        // ---- a wrong fix and then the right fix on the same line
        var g = AtFinal(path);
        g.SelectLine(first.line);
        Check(g.SubmitFix(first.line, wrongFix) == FixResult.WrongFix && g.Final.FixedCount == 0,
              "a wrong fix leaves the line broken");
        Check(g.SubmitFix(first.line, first.correctFixIndex) == FixResult.Fixed && g.Final.Mistakes == 1,
              "the right fix still works after a wrong one, and the mistake is kept");
        Check(g.Final.Lines[first.line - 1] == first.fixChoices[first.correctFixIndex],
              "the fixed line shows the corrected code");

        // ---- a fixed line cannot be picked again and costs nothing
        Check(g.SelectLine(first.line) == FixResult.AlreadyFixed && g.Cell.BugCount == 0 && g.Final.Mistakes == 1,
              "picking a line that is already fixed does nothing");

        // ---- exactly 3 mistakes, then fixing everything, is still a victory
        g = AtFinal(path);
        for (int i = 0; i < 3; i++) g.SubmitFix(first.line, wrongFix);
        foreach (var e in data.errors) g.SubmitFix(e.line, e.correctFixIndex);
        Check(g.State == GameState.Victory && g.Final.Mistakes == 3 && g.Final.RevealPasscode() == data.passcode,
              "3 wrong fixes and then every right fix: victory with the passcode");

        // ---- mistakes and bugs are counted apart
        g = AtFinal(path);
        for (int i = 0; i < 3; i++) g.SubmitFix(first.line, wrongFix);
        for (int i = 0; i < 4; i++) g.SelectLine(fineLine);
        Check(g.State == GameState.FinalChallenge && g.Final.Mistakes == 3 && g.Cell.BugCount == 4,
              "3 wrong fixes and 4 bugs at the same time: the challenge goes on");
        foreach (var e in data.errors) g.SubmitFix(e.line, e.correctFixIndex);
        Check(g.State == GameState.Victory, "it can still be won from there");

        // ---- correct fixes do not remove bugs (the streak is only for questions)
        g = AtFinal(path);
        g.SelectLine(fineLine);
        for (int i = 0; i < data.errors.Length - 1; i++) g.SubmitFix(data.errors[i].line, data.errors[i].correctFixIndex);
        Check(g.Cell.BugCount == 1, "right fixes in a row do not take a bug out of the cell");

        // ---- bugs from the Legend level come into the final challenge
        g = AtFinal(path, 4);
        Check(g.State == GameState.FinalChallenge && g.Cell.BugCount == 4,
              "bugs from the Legend level are still in the cell at the final challenge");
        g.SelectLine(fineLine);
        Check(g.State == GameState.GameOver, "with 4 bugs brought in, one line with no error is game over");

        // ---- after an ending the program can no longer be changed
        g = AtFinal(path);
        for (int i = 0; i < 4; i++) g.SubmitFix(first.line, wrongFix);
        Check(g.State == GameState.BadEnding && Throws(() => g.SubmitFix(first.line, first.correctFixIndex)),
              "after the bad ending no more fixes are accepted");
        Check(Throws(() => g.SelectLine(fineLine)), "after the bad ending no more lines can be picked");

        // ---- the final-challenge hint: one, free, points to the first line that still has an error
        var byLine = new List<ProgramError>(data.errors);
        byLine.Sort((x, y) => x.line.CompareTo(y.line));
        g = AtFinal(path);
        Check(g.Final.HintsLeft == GameRules.FinalHints && g.Final.HintedLine == -1, "the final challenge starts with 1 hint");
        g.SubmitFix(byLine[0].line, byLine[0].correctFixIndex);   // fix the top error first
        var hinted = g.UseFinalHint();
        Check(hinted != null && hinted.line == byLine[1].line && g.Final.HintedLine == byLine[1].line,
              "the hint points to the first line from the top that still has an error");
        Check(g.Final.Mistakes == 0 && g.Cell.BugCount == 0 && g.State == GameState.FinalChallenge,
              "using the hint costs no mistake and adds no Bug");
        Check(g.UseFinalHint() == null && g.Final.HintsLeft == 0, "there is only one hint");
        g = AtFinal(path);
        for (int i = 0; i < 4; i++) g.SubmitFix(first.line, wrongFix);
        Check(g.State == GameState.BadEnding && Throws(() => g.UseFinalHint()), "no hint after the challenge has ended");

        // ---- Try Again: a new adventure starts clean
        g.Start();
        Check(g.State == GameState.Playing && g.Level == Difficulty.Beginner && g.Cell.BugCount == 0
              && g.Final == null && g.CorrectAnswers == 0 && g.WrongAnswers == 0,
              "starting again after an ending: Beginner level, empty cell, no final program");
        var again = AtFinal(path);
        Check(again.Final.FixedCount == 0 && again.Final.Mistakes == 0 && again.Final.Lines[first.line - 1] == data.lines[first.line - 1],
              "the next final challenge starts with every error back and no mistakes");
    }

    private static bool Throws(Action action)
    {
        try { action(); return false; }
        catch (InvalidOperationException) { return true; }
    }

    // Plays every level correctly, except the last `legendWrong` Legend questions, then opens the final challenge.
    private static GameSession AtFinal(string path, int legendWrong = 0)
    {
        var g = NewGame(path);
        while (true)
        {
            while (g.State == GameState.Playing)
            {
                bool wrong = GameRules.IsLastLevel(g.Level) && g.QuestionsInLevel - g.QuestionNumber < legendWrong;
                g.SubmitAnswer(wrong ? WrongChoice(g.CurrentQuestion) : g.CurrentQuestion.correctIndex);
            }
            if (GameRules.IsLastLevel(g.Level)) break;
            g.NextLevel();
        }
        g.StartFinalChallenge();
        return g;
    }
}
