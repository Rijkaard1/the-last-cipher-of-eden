using System.Security.Cryptography;
using System.Text;
using Eden.Client;

namespace Eden.Client.Tests;

/// <summary>
/// The client library against the real server (the same program that Render runs, in this process, with a real PostgreSQL). Every test is a game on its own computer
/// (its own small database and key). The questions are the shipped ones; the right answers are read from the same call that the game uses to get its questions.
/// </summary>
[Collection("server")]
public sealed class ClientServerTests(ServerFixture fx)
{
    private static ContentSlice? _content;

    private async Task<ContentSlice> Content() => _content ??= await fx.NewGame().DownloadQuestionsAsync("python");

    [FactIfServer]
    public async Task Chapter_six_programs_download_separately_from_the_finale()
    {
        using var game = fx.NewGame();
        var all = await game.DownloadQuestionsAsync("python");
        Assert.Equal(3, all.ScorpionPrograms.GetArrayLength());
        Assert.Equal("HOPE-5040", all.FinalChallenge.GetProperty("passcode").GetString());
        Assert.All(all.ScorpionPrograms.EnumerateArray(), p =>
        {
            Assert.False(string.IsNullOrEmpty(p.GetProperty("passcode").GetString()));
            Assert.True(p.GetProperty("errors").GetArrayLength() >= 3);
        });
        var delta = await game.DownloadQuestionsAsync("python", all.ContentVersion);
        Assert.Empty(delta.ScorpionPrograms.EnumerateArray());
        Assert.Empty(delta.RemovedScorpionPrograms);
    }

    [FactIfServer]
    public async Task Offline_chapter_six_wins_sync_all_scorpion_programs_in_their_own_language()
    {
        using var game = fx.NewGame("Fortress");
        foreach (var language in new[] { "python", "java", "csharp", "javascript", "typescript", "php", "cpp", "rust", "sql" })
        {
            var content = await game.DownloadQuestionsAsync(language);
            var now = DateTimeOffset.UtcNow;
            var run = new RunSubmission
            {
                Mode = "story", Language = language, RegionId = 6, Result = "won",
                StartedAt = now.AddMinutes(-10), FinishedAt = now, ContentVersion = content.ContentVersion,
                Answers = content.Questions.Where(q => q.Region == 6).Take(18).Select((q, i) =>
                    new AnswerSubmission { Seq = i + 1, QuestionId = q.Id, Given = Right(q), TimeMs = 22000 }).ToList(),
            };
            Assert.Equal(3, content.ScorpionPrograms.GetArrayLength());
            foreach (var program in content.ScorpionPrograms.EnumerateArray())
                foreach (var error in program.GetProperty("errors").EnumerateArray())
                    run.Answers.Add(new AnswerSubmission
                    {
                        Seq = run.Answers.Count + 1, ProgramKind = "scorpion", ProgramTitle = program.GetProperty("title").GetString(),
                        Given = new { line = error.GetProperty("line").GetInt32(), fix = error.GetProperty("correctFixIndex").GetInt32() }, TimeMs = 15000,
                    });
            game.QueueRun(run);
            var result = Assert.Single((await game.SyncAsync()).Runs).Result;
            Assert.True(result.Verified, result.RejectReason);
            Assert.All(result.Answers, answer => Assert.True(answer.IsCorrect));
            Assert.Equal(7450, result.Score);
            Assert.Equal(237, result.CoinsEarned);
            Assert.Null(result.BoardPosition);
        }
        Assert.Equal(0, game.PendingCount);
    }

    [FactIfServer]
    public async Task Offline_code_fixer_runs_sync_all_shipped_programs_and_rank_only_finished_runs()
    {
        using var game = fx.NewGame("Workshop");
        foreach (var language in new[] { "python", "java", "csharp", "javascript", "typescript", "php", "cpp", "rust", "sql" })
        {
            var content = await game.DownloadQuestionsAsync(language);
            Assert.Equal(15, content.FixerPrograms.GetArrayLength());
            foreach (var batch in content.FixerPrograms.EnumerateArray().Chunk(10))
            {
                var now = DateTimeOffset.UtcNow;
                var run = new RunSubmission
                {
                    Mode = "code_fixer", Language = language, Result = batch.Length == 10 ? "finished" : "abandoned",
                    StartedAt = now.AddMinutes(-5), FinishedAt = now, ContentVersion = content.ContentVersion,
                };
                foreach (var program in batch)
                    foreach (var error in program.GetProperty("errors").EnumerateArray())
                        run.Answers.Add(new AnswerSubmission
                        {
                            Seq = run.Answers.Count + 1, ProgramKind = "fixer", ProgramTitle = program.GetProperty("title").GetString(),
                            Given = new { line = error.GetProperty("line").GetInt32(), fix = error.GetProperty("correctFixIndex").GetInt32() }, TimeMs = 5000,
                        });
                game.QueueRun(run);
            }
            var sync = await game.SyncAsync();
            Assert.Equal(2, sync.Runs.Count);
            Assert.All(sync.Runs, item =>
            {
                Assert.True(item.Result.Verified, item.Result.RejectReason);
                Assert.All(item.Result.Answers, answer => Assert.True(answer.IsCorrect));
            });
            Assert.Equal(250, sync.Runs[0].Result.CoinsEarned);
            Assert.Equal(125, sync.Runs[1].Result.CoinsEarned);
            Assert.Null(sync.Runs[1].Result.BoardPosition);
            var board = (await game.GetLeaderboardAsync("code_fixer", language)).Value;
            Assert.Equal(sync.Runs[0].Result.Score, board.Me!.Score);
            Assert.Equal(0, board.Band);
        }
        Assert.Equal(0, game.PendingCount);
        Assert.Empty((await game.SyncAsync()).Runs);
    }

    private static object Right(QuestionFile q) => q.CorrectOrder is { } order ? order : q.CorrectIndex!.Value;
    private static object Wrong(QuestionFile q) => q.CorrectOrder is { } order ? order.AsEnumerable().Reverse().ToArray() : (q.CorrectIndex!.Value + 1) % q.Choices!.Count;

    /// <summary>A Practice run in chapter 1 with the first <paramref name="count"/> questions.</summary>
    private async Task<RunSubmission> Practice(int count = 5, bool right = true, int ms = 5000)
    {
        var questions = (await Content()).Questions.Where(q => q.Region == 1).Take(count).ToList();
        var now = DateTimeOffset.UtcNow;
        return new RunSubmission
        {
            Mode = "practice", Language = "python", RegionId = 1, StartedAt = now.AddSeconds(-(count * ms / 1000 + 20)), FinishedAt = now, Result = "finished",
            Answers = questions.Select((q, i) => new AnswerSubmission { Seq = i + 1, QuestionId = q.Id, Given = right ? Right(q) : Wrong(q), TimeMs = ms }).ToList(),
        };
    }

    /// <summary>The questions of a fixed set (a Duel, a class or the Daily Challenge) answered in 5 seconds each.</summary>
    private async Task<List<AnswerSubmission>> Set(IEnumerable<int> ids, bool right = true)
    {
        var byId = (await Content()).Questions.ToDictionary(q => q.Id);
        return ids.Select((id, i) => new AnswerSubmission { Seq = i + 1, QuestionId = id, Given = right ? Right(byId[id]) : Wrong(byId[id]), TimeMs = 5000 }).ToList();
    }

    private static RunSubmission Fixed(string mode, List<AnswerSubmission> answers, Guid? duelId = null, Guid? classId = null, string? dailyDate = null)
    {
        var now = DateTimeOffset.UtcNow;
        return new RunSubmission { Mode = mode, Language = "python", DuelId = duelId, ClassId = classId, DailyDate = dailyDate, StartedAt = now.AddSeconds(-answers.Count * 5 - 20), FinishedAt = now, Result = "finished", Answers = answers };
    }

    private static string KeyHash(string key) => Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(key))).ToLowerInvariant();

    // ---------------------------------------------------------------------------------------------------------------- first contact
    [FactIfServer]
    public async Task The_first_connection_introduces_the_player_with_the_name_from_the_name_box()
    {
        using var game = fx.NewGame("Htin_Lin");
        Assert.False(game.Profile.Introduced);
        var connect = await game.ConnectAsync();
        Assert.True(connect.Online);
        Assert.False(connect.UpdateRequired);
        Assert.True(connect.ContentUpdateAvailable);   // the game has no questions stored yet
        Assert.Equal(1, connect.Status!.ContentVersion);

        var p = game.Profile;
        Assert.True(p.Introduced && p.NameSynced);
        Assert.Matches(@"^[A-Z0-9]{8}$", p.FriendCode!);
        Assert.Equal(("Htin_Lin", "player", 1), (p.Name, p.Role, p.Level));
        Assert.Contains("story", p.UnlockedModes);
        // the server knows the player by the hash of the key, never by the key
        Assert.Equal(1, await fx.Scalar<long>("SELECT count(*) FROM player_keys WHERE key_hash = @h", ("h", KeyHash(p.PlayerKey))));
        Assert.Equal(0, await fx.Scalar<long>("SELECT count(*) FROM player_keys WHERE key_hash = @h", ("h", p.PlayerKey)));
    }

    [FactIfServer]
    public async Task A_skipped_name_box_gives_a_name_that_the_server_accepts()
    {
        using var game = fx.NewGame();
        await game.ConnectAsync();
        Assert.Matches(@"^Coder_\d{5}$", game.Profile.Name);
        Assert.Equal(game.Profile.Name, await fx.Scalar<string>("SELECT name FROM players WHERE friend_code = @c", ("c", game.Profile.FriendCode!)));
    }

    [FactIfServer]
    public async Task A_name_that_the_server_refuses_is_replaced_and_reported_so_that_the_game_asks_again()
    {
        using var game = fx.NewGame("Admin_one");   // the format is right, but a word on the list of refused words is in it
        Assert.Equal("Admin_one", game.Profile.Name);
        var connect = await game.ConnectAsync();
        Assert.True(connect.Sync.NameRefused);
        Assert.Matches(@"^Coder_\d{5}$", game.Profile.Name);
        Assert.True(game.Profile.Introduced && game.Profile.NameSynced);

        // later the player types another name; it reaches the server at the next sync
        game.SetName("Kaung_Htoo");
        Assert.False(game.Profile.NameSynced);
        var sync = await game.SyncAsync();
        Assert.False(sync.NameRefused);
        Assert.Equal("Kaung_Htoo", await fx.Scalar<string>("SELECT name FROM players WHERE friend_code = @c", ("c", game.Profile.FriendCode!)));

        game.SetName("Rook_fan");   // refused again: the server keeps the old name
        var refused = await game.SyncAsync();
        Assert.True(refused.NameRefused);
        Assert.Equal("Kaung_Htoo", game.Profile.Name);
    }

    [FactIfServer]
    public async Task A_game_that_is_too_old_does_not_send_anything()
    {
        using var game = fx.NewGame("Old_game", version: "1.0.0");
        game.QueueRun(await Practice());
        var connect = await game.ConnectAsync();
        Assert.True(connect.Online);
        Assert.True(connect.UpdateRequired);
        Assert.Equal((SyncStop.UpdateRequired, 1), (connect.Sync.Stopped, connect.Sync.Remaining));
        Assert.False(game.Profile.Introduced);
        // and a sync that is called anyway is stopped by the server (426)
        Assert.Equal(SyncStop.UpdateRequired, (await game.SyncAsync()).Stopped);
    }

    [FactIfServer]
    public async Task The_game_learns_when_there_are_newer_questions_and_can_download_them()
    {
        using var game = fx.NewGame();
        var first = await game.ConnectAsync();
        Assert.True(first.ContentUpdateAvailable);
        var slice = await game.DownloadQuestionsAsync("python");
        Assert.True(slice.Questions.Count > 20);
        Assert.NotEmpty(slice.Questions[0].Text);
        game.SetContentVersion(slice.ContentVersion);
        Assert.False((await game.ConnectAsync()).ContentUpdateAvailable);
        Assert.Empty((await game.DownloadQuestionsAsync("python", slice.ContentVersion)).Questions);   // nothing is newer
    }

    // ---------------------------------------------------------------------------------------------------------------- offline play, sent later
    [FactIfServer]
    public async Task A_run_played_offline_is_sent_later_and_the_numbers_of_the_server_replace_the_local_ones()
    {
        using var game = fx.NewGame("Offline_one");
        var run = await Practice(5);
        fx.NetworkDown = true;
        try
        {
            game.QueueRun(run);
            Assert.False((await game.ConnectAsync()).Online);
            Assert.Equal((1, "pending"), (game.PendingCount, game.LocalRunLog().Single().State));
            Assert.Equal(0, game.Profile.Xp);
        }
        finally { fx.NetworkDown = false; }

        var connect = await game.ConnectAsync();
        Assert.Equal((true, 1, 0), (connect.Online, connect.Sync.Sent, connect.Sync.Remaining));
        var result = connect.Sync.Runs.Single().Result;
        Assert.Equal((run.Id, "verified"), (result.Id, result.Status));
        Assert.True(result.Score > 0 && result.XpEarned > 0);
        Assert.Equal(0, game.PendingCount);
        var log = game.LocalRunLog().Single();
        Assert.Equal(("verified", result.Score), (log.State, log.Score));
        // the profile of the game is the profile of the server
        Assert.Equal(result.Player!.Xp, game.Profile.Xp);
        Assert.Equal(await fx.Scalar<int>("SELECT xp FROM players WHERE friend_code = @c", ("c", game.Profile.FriendCode!)), game.Profile.Xp);
        Assert.Equal(1, await fx.Scalar<long>("SELECT count(*) FROM runs WHERE id = @r", ("r", run.Id)));
    }

    [FactIfServer]
    public async Task More_than_20_waiting_runs_go_in_batches_in_order()
    {
        using var game = fx.NewGame("Many_runs");
        var ids = new List<Guid>();
        for (var i = 0; i < 25; i++) ids.Add(game.QueueRun(await Practice(3)));
        var sync = await game.SyncAsync();
        Assert.Equal((25, 0, SyncStop.None), (sync.Sent, sync.Remaining, sync.Stopped));
        Assert.Equal(ids, sync.Runs.Select(r => r.Id).ToList());
        Assert.Equal(25, await fx.Scalar<long>("SELECT count(*) FROM runs WHERE player_id = (SELECT id FROM players WHERE friend_code = @c)", ("c", game.Profile.FriendCode!)));
    }

    [FactIfServer]
    public async Task A_run_that_is_sent_twice_counts_once()
    {
        using var game = fx.NewGame("Twice_sent");
        var run = await Practice(5);
        game.QueueRun(run);
        game.QueueRun(run);   // the same id: for example the game was closed before it learned that the run was sent
        var sync = await game.SyncAsync();
        Assert.Equal(2, sync.Sent);
        Assert.Equal(sync.Runs[0].Result.Score, sync.Runs[1].Result.Score);
        Assert.Equal(1, await fx.Scalar<long>("SELECT count(*) FROM runs WHERE id = @r", ("r", run.Id)));
        Assert.Equal(sync.Runs[0].Result.XpEarned, game.Profile.Xp);   // the XP of one run, not of two
        Assert.Single(game.LocalRunLog());
    }

    [FactIfServer]
    public async Task A_run_that_the_server_does_not_count_is_marked_with_a_formal_reason()
    {
        using var game = fx.NewGame("Too_quick");
        game.QueueRun(await Practice(5, ms: 100));   // nobody reads a question and answers in 0.1 s
        var sync = await game.SyncAsync();
        var line = sync.Runs.Single();
        Assert.Equal(("rejected", "too_fast"), (line.Result.Status, line.Result.RejectReason));
        Assert.Equal("This result was not counted because some answers were given too quickly.", line.Message);
        Assert.Equal(("rejected", "too_fast"), (game.LocalRunLog().Single().State, game.LocalRunLog().Single().Reason));
        Assert.Equal((0, 0), (game.PendingCount, game.Profile.Xp));   // nothing was paid, and nothing waits any more
    }

    [FactIfServer]
    public async Task A_server_that_fails_in_the_middle_of_a_sync_loses_nothing()
    {
        using var game = fx.NewGame("Dying_server");
        for (var i = 0; i < 3; i++) game.QueueRun(await Practice(4));

        fx.FailOnce = "sync";   // the call is lost before it reaches the server
        var first = await game.SyncAsync();
        Assert.Equal((SyncStop.Offline, 3), (first.Stopped, first.Remaining));
        Assert.Equal(1, game.Store.PeekOutbox(1)[0].Attempts);

        fx.LoseAnswerOnce = "sync";   // the server does the work, but the answer never arrives: the game cannot know
        var second = await game.SyncAsync();
        Assert.Equal((SyncStop.Offline, 3), (second.Stopped, second.Remaining));
        Assert.Equal(3, await fx.Scalar<long>("SELECT count(*) FROM runs WHERE player_id = (SELECT id FROM players WHERE friend_code = @c)", ("c", game.Profile.FriendCode!)));

        var third = await game.SyncAsync();   // the same runs are sent again: the server knows them and gives the same answers
        Assert.Equal((3, 0), (third.Sent, third.Remaining));
        Assert.Equal(3, await fx.Scalar<long>("SELECT count(*) FROM runs WHERE player_id = (SELECT id FROM players WHERE friend_code = @c)", ("c", game.Profile.FriendCode!)));
        Assert.All(game.LocalRunLog(), r => Assert.Equal("verified", r.State));
    }

    [FactIfServer]
    public async Task A_server_that_has_forgotten_the_player_is_told_again_and_gets_the_results()
    {
        using var game = fx.NewGame("Forgotten");
        await game.ConnectAsync();
        var oldCode = game.Profile.FriendCode;
        await fx.Run("DELETE FROM players WHERE friend_code = @c", ("c", oldCode!));   // a new database, or a profile removed by the team

        game.QueueRun(await Practice());
        var sync = await game.SyncAsync();
        Assert.Equal((1, 0), (sync.Sent, sync.Remaining));
        Assert.True(game.Profile.Introduced);
        Assert.Equal(1, await fx.Scalar<long>("SELECT count(*) FROM players WHERE friend_code = @c", ("c", game.Profile.FriendCode!)));
        Assert.Equal("Forgotten", game.Profile.Name);
    }

    [FactIfServer]
    public async Task A_banned_player_is_stopped_and_keeps_the_results()
    {
        using var game = fx.NewGame("Banned_one");
        await game.ConnectAsync();
        await fx.Run("UPDATE players SET banned_at = now() WHERE friend_code = @c", ("c", game.Profile.FriendCode!));
        game.QueueRun(await Practice());
        var sync = await game.SyncAsync();
        Assert.Equal((SyncStop.Banned, 1), (sync.Stopped, sync.Remaining));
        var e = await Assert.ThrowsAsync<EdenApiException>(() => game.RefreshProfileAsync());
        Assert.Equal(("player_banned", "This player has been banned."), (e.Code, e.Message));
        await fx.Run("UPDATE players SET banned_at = NULL WHERE friend_code = @c", ("c", game.Profile.FriendCode!));
        Assert.Equal(0, (await game.SyncAsync()).Remaining);
    }

    // ---------------------------------------------------------------------------------------------------------------- saves and purchases
    [FactIfServer]
    public async Task A_save_is_sent_and_the_newer_save_wins_when_two_computers_disagree()
    {
        var early = DateTimeOffset.UtcNow.AddHours(-2);
        using var a = fx.NewGame("Saver_one");
        a.QueueSave("python", 2, 1, "{\"map\":[1,2]}");
        Assert.Equal(1, (await a.SyncAsync()).Sent);
        Assert.NotNull(a.GetSave("python")!.SyncedAt);

        // another computer of the same player (with an account) and an older clock: its save is older, so the server's save wins
        await a.AddAccountAsync("saver_one", "correct horse battery");
        using var b = fx.NewGame(clock: () => early);
        await b.LoginAsync("saver_one", "correct horse battery");
        Assert.Equal("{\"map\":[1,2]}", b.GetSave("python")!.State.Replace(" ", ""));   // the login pulled the save of the server
        b.QueueSave("python", 1, 0, "{\"map\":[9]}");
        var sync = await b.SyncAsync();
        Assert.Equal(new[] { "python" }, sync.SaveConflicts);
        Assert.Equal((2, "{\"map\":[1,2]}"), (b.GetSave("python")!.RegionId, b.GetSave("python")!.State.Replace(" ", "")));
        Assert.Equal(0, b.PendingCount);

        // a newer save from b is accepted, and a gets it with PullSaves
        using var c = fx.NewGame();
        await c.LoginAsync("saver_one", "correct horse battery");
        c.QueueSave("python", 3, 2, "{\"map\":[1,2,3]}");
        Assert.Empty((await c.SyncAsync()).SaveConflicts);
        var changed = await a.PullSavesAsync();
        Assert.Equal(new[] { "python" }, changed);
        Assert.Equal(3, a.GetSave("python")!.RegionId);
        Assert.Empty(await a.PullSavesAsync());   // nothing newer now
    }

    [FactIfServer]
    public async Task A_purchase_is_sent_with_its_own_id_and_one_that_the_shop_refuses_is_reported()
    {
        using var game = fx.NewGame("Shopper_one");
        await game.ConnectAsync();
        await fx.Run("UPDATE players SET coins = 100 WHERE friend_code = @c", ("c", game.Profile.FriendCode!));
        var ok = game.QueuePurchase("shield");
        var freeze = game.QueuePurchase("freeze");
        for (var i = 0; i < 2; i++) game.QueuePurchase("freeze");   // 60 + 40 is the 100 coins: the second and third Freeze cannot be paid
        var sync = await game.SyncAsync();
        Assert.NotEqual(ok, freeze);
        Assert.Equal(new[] { "shield", "freeze" }, sync.Purchases.Select(p => p.ItemCode));
        Assert.Equal(0, sync.Purchases[1].Coins);
        Assert.Equal(2, sync.Refused.Count(r => r.Code == "insufficient_coins"));
        var refused = sync.Refused[0];
        Assert.Equal(("purchase", "There are not enough coins for this purchase."), (refused.Kind, refused.Message));
        Assert.Contains("\"itemCode\":\"freeze\"", refused.Payload);   // the game takes this item back
        Assert.Equal(game.Profile.Coins, await fx.Scalar<int>("SELECT coins FROM players WHERE friend_code = @c", ("c", game.Profile.FriendCode!)));
        Assert.Equal(0, game.PendingCount);
    }

    // ---------------------------------------------------------------------------------------------------------------- the account
    [FactIfServer]
    public async Task Protect_my_progress_and_log_in_on_another_computer()
    {
        using var a = fx.NewGame("Account_one");
        a.QueueRun(await Practice(5));
        await a.SyncAsync();
        var xp = a.Profile.Xp;
        Assert.True(xp > 0);
        Assert.False(a.Profile.HasAccount);

        var weak = await Assert.ThrowsAsync<EdenApiException>(() => a.AddAccountAsync("account_one", "password"));
        Assert.Equal("validation_failed", weak.Code);
        await a.AddAccountAsync("account_one", "correct horse battery");
        Assert.Equal("account_one", a.Profile.Username);
        Assert.Equal(0, await fx.Scalar<long>("SELECT count(*) FROM players WHERE password_hash LIKE '%correct horse%'"));

        using var b = fx.NewGame();   // a new computer, never connected: no progress to lose
        var wrong = await Assert.ThrowsAsync<EdenApiException>(() => b.LoginAsync("account_one", "wrong password here"));
        Assert.Equal(("invalid_credentials", "The username or the password is incorrect."), (wrong.Code, wrong.Message));
        await b.LoginAsync("account_one", "correct horse battery");
        Assert.Equal(("Account_one", a.Profile.FriendCode, xp), (b.Profile.Name, b.Profile.FriendCode, b.Profile.Xp));
        Assert.True(b.Profile.Introduced && b.Profile.HasAccount);
        Assert.Equal(2, await fx.Scalar<long>("SELECT count(*) FROM player_keys WHERE player_id = (SELECT id FROM players WHERE friend_code = @c)", ("c", a.Profile.FriendCode!)));

        // after the login the second computer plays for the same player
        b.QueueRun(await Practice(5));
        await b.SyncAsync();
        Assert.True((await a.RefreshProfileAsync()).Xp > xp);
    }

    [FactIfServer]
    public async Task A_computer_with_progress_asks_before_it_is_replaced_by_an_account()
    {
        using var owner = fx.NewGame("Owner_acct");
        await owner.AddAccountAsync("owner_acct", "correct horse battery");   // the first contact happens by itself

        using var other = fx.NewGame("Has_progress");
        other.QueueRun(await Practice(5));
        await other.SyncAsync();
        var queued = other.QueuePurchase("shield");
        Assert.Equal(1, other.PendingCount);

        var e = await Assert.ThrowsAsync<EdenApiException>(() => other.LoginAsync("owner_acct", "correct horse battery"));
        Assert.Equal(("local_progress_exists", "This computer already has progress. Logging in will replace it. Do you wish to continue?"), (e.Code, e.Message));
        Assert.Equal(("Has_progress", 1), (other.Profile.Name, other.PendingCount));   // nothing changed

        await other.LoginAsync("owner_acct", "correct horse battery", replaceLocal: true);
        Assert.Equal(("Owner_acct", 0), (other.Profile.Name, other.PendingCount));   // what this computer had is gone, as the player agreed
        Assert.Empty(other.LocalRunLog());
        Assert.NotEqual(Guid.Empty, queued);
    }

    [FactIfServer]
    public async Task Logging_out_gives_the_computer_a_new_player_and_the_account_keeps_its_progress()
    {
        using var game = fx.NewGame("Logout_one");
        var none = await Assert.ThrowsAsync<EdenApiException>(() => game.LogoutAsync());   // a profile without an account cannot be left
        Assert.Equal("no_account", none.Code);

        await game.AddAccountAsync("logout_one", "correct horse battery");
        var oldKey = game.Profile.PlayerKey;
        await game.LogoutAsync();
        Assert.NotEqual(oldKey, game.Profile.PlayerKey);
        Assert.False(game.Profile.Introduced);
        Assert.Matches(@"^Coder_\d{5}$", game.Profile.Name);
        Assert.Equal(0, await fx.Scalar<long>("SELECT count(*) FROM player_keys WHERE key_hash = @h", ("h", KeyHash(oldKey))));
        await game.LoginAsync("logout_one", "correct horse battery");   // and back in
        Assert.Equal("Logout_one", game.Profile.Name);
    }

    [FactIfServer]
    public async Task Delete_my_data_removes_the_player_from_the_server_and_starts_again_here()
    {
        using var game = fx.NewGame("Delete_me");
        game.QueueRun(await Practice());
        await game.SyncAsync();
        var code = game.Profile.FriendCode!;
        var oldKey = game.Profile.PlayerKey;
        await game.DeleteMyDataAsync(null);
        Assert.Equal(0, await fx.Scalar<long>("SELECT count(*) FROM players WHERE friend_code = @c", ("c", code)));
        Assert.Equal(0, await fx.Scalar<long>("SELECT count(*) FROM runs WHERE player_id NOT IN (SELECT id FROM players)"));
        Assert.NotEqual(oldKey, game.Profile.PlayerKey);
        Assert.Empty(game.LocalRunLog());
        Assert.Equal((0, false), (game.PendingCount, game.Profile.Introduced));
    }

    // ---------------------------------------------------------------------------------------------------------------- reads
    [FactIfServer]
    public async Task A_read_shows_the_last_answer_when_the_server_cannot_be_reached()
    {
        using var game = fx.NewGame("Reader_one");
        game.QueueRun(await Practice());
        await game.SyncAsync();

        var live = await game.GetHistoryAsync();
        Assert.False(live.FromCache);
        Assert.Single(live.Value.Runs);
        var board = await game.GetLeaderboardAsync("survival", "python");
        var friends = await game.GetFriendsAsync();
        var achievements = await game.GetAchievementsAsync();
        Assert.Equal(30, achievements.Value.Count);

        fx.NetworkDown = true;
        try
        {
            var kept = await game.GetHistoryAsync();
            Assert.True(kept.FromCache);
            Assert.Equal(live.Value.Runs[0].Id, kept.Value.Runs[0].Id);
            Assert.Equal(live.FetchedAt, kept.FetchedAt);
            Assert.True((await game.GetLeaderboardAsync("survival", "python")).FromCache);
            Assert.True((await game.GetFriendsAsync()).FromCache);
            await Assert.ThrowsAsync<EdenOfflineException>(() => game.GetShopAsync());                 // never read: nothing to show
            await Assert.ThrowsAsync<EdenOfflineException>(() => game.GetLeaderboardAsync("survival", "java"));   // another board
        }
        finally { fx.NetworkDown = false; }
        Assert.False((await game.GetHistoryAsync()).FromCache);
        Assert.Equal("survival", board.Value.Mode);
        Assert.Empty(friends.Value.Friends);
    }

    [FactIfServer]
    public async Task The_boards_the_history_the_statistics_the_shop_and_the_inventory_can_be_read()
    {
        using var game = fx.NewGame("Reader_two");
        game.QueueRun(await Practice());
        await game.SyncAsync();
        Assert.Equal("python", (await game.GetStatsAsync("python")).Value.Language);
        Assert.NotEmpty((await game.GetShopAsync()).Value);
        Assert.Empty((await game.GetInventoryAsync()).Value);
        Assert.Equal("all", (await game.GetLeaderboardAsync("time_attack", "python", band: 1)).Value.Scope);
        var daily = (await game.GetDailyAsync("python")).Value;
        Assert.Equal(10, daily.QuestionIds.Count);
        Assert.False(daily.AlreadyPlayed);
        Assert.Equal("daily", (await game.GetDailyBoardAsync("python")).Value.Mode);
    }

    // ---------------------------------------------------------------------------------------------------------------- results that are wanted at once
    [FactIfServer]
    public async Task The_Daily_Challenge_is_played_and_the_answer_comes_at_once_or_the_run_waits()
    {
        using var game = fx.NewGame("Daily_one");
        var daily = (await game.GetDailyAsync("python")).Value;
        var run = Fixed("daily", await Set(daily.QuestionIds), dailyDate: daily.Date);
        var result = await game.SubmitRunAsync(run);
        Assert.NotNull(result);
        Assert.True(result!.Verified);
        Assert.True(result.CoinsEarned >= 50);   // the coins of the day
        Assert.Equal(result.Player!.Coins, game.Profile.Coins);
        Assert.Equal(0, game.PendingCount);
        Assert.True((await game.GetDailyAsync("python")).Value.AlreadyPlayed);

        // a second run while the network is down waits in the outbox, and the game is told with null
        using var other = fx.NewGame("Daily_two");
        var second = Fixed("daily", await Set(daily.QuestionIds), dailyDate: daily.Date);
        fx.NetworkDown = true;
        try { Assert.Null(await other.SubmitRunAsync(second)); }
        finally { fx.NetworkDown = false; }
        Assert.Equal(1, other.PendingCount);
        Assert.True((await other.SyncAsync()).Runs.Single().Result.Verified);
    }

    [FactIfServer]
    public async Task A_run_that_the_server_cannot_read_is_a_mistake_of_the_game_and_is_not_queued()
    {
        using var game = fx.NewGame("Mistake_one");
        var run = await Practice();
        run.Mode = "no_such_mode";
        var e = await Assert.ThrowsAsync<EdenApiException>(() => game.SubmitRunAsync(run));
        Assert.Equal(("validation_failed", 422), (e.Code, e.Status));
        Assert.Equal(0, game.PendingCount);
    }

    // ---------------------------------------------------------------------------------------------------------------- friends, Duels and classes
    [FactIfServer]
    public async Task Friends_play_a_Duel_through_the_client_and_a_ghost_Duel_answers_at_once()
    {
        using var a = fx.NewGame("Duel_alpha"); using var b = fx.NewGame("Duel_beta");
        await a.ConnectAsync(); await b.ConnectAsync();
        await a.SendFriendRequestAsync(b.Profile.FriendCode!);
        Assert.Equal(a.Profile.FriendCode, (await b.GetFriendsAsync()).Value.Received.Single().FriendCode);
        await b.AcceptFriendAsync(a.Profile.FriendCode!);
        Assert.Equal(b.Profile.FriendCode, (await a.GetFriendsAsync()).Value.Friends.Single().FriendCode);
        var again = await Assert.ThrowsAsync<EdenApiException>(() => a.SendFriendRequestAsync(b.Profile.FriendCode!));
        Assert.Equal("These players are already friends.", again.Message);

        var duel = await a.CreateDuelAsync("python", 1, b.Profile.FriendCode);
        Assert.Equal((10, "created"), (duel.QuestionIds.Count, duel.Status));
        var first = await a.SubmitRunAsync(Fixed("duel", await Set(duel.QuestionIds), duelId: duel.Id));
        Assert.Equal("sent", first!.Duel!.Status);
        var inbox = (await b.GetDuelsAsync("inbox")).Value;
        Assert.Equal(duel.Id, inbox.Single().Id);
        var last = await b.SubmitRunAsync(Fixed("duel", await Set(inbox[0].QuestionIds, right: false), duelId: duel.Id));
        Assert.Equal(("finished", "lost", -12), (last!.Duel!.Status, last.Duel.Outcome, last.Duel.RatingChange));
        Assert.Equal(1012, (await a.RefreshProfileAsync()).DuelRating);
        Assert.Equal(988, (await b.RefreshProfileAsync()).DuelRating);

        // against the ghost of Rook (no friend code): the run ends the Duel at once
        var ghost = await a.CreateDuelAsync("python", 2);
        var result = await a.SubmitRunAsync(Fixed("duel", await Set(ghost.QuestionIds), duelId: ghost.Id));
        Assert.Equal(("finished", true), (result!.Duel!.Status, result.Duel.IsGhost));
        Assert.Equal(100000, result.Duel.OpponentTimeMs);   // Rook takes 10 seconds for each question

        Assert.Equal("duel_finished", (await Assert.ThrowsAsync<EdenApiException>(() => b.DeclineDuelAsync(duel.Id))).Code);
    }

    [FactIfServer]
    public async Task A_teacher_makes_a_class_students_join_play_and_the_teacher_reads_the_results_and_the_file()
    {
        using var teacher = fx.NewGame("Teacher_one"); using var student = fx.NewGame("Student_one");
        await teacher.ConnectAsync(); await student.ConnectAsync();
        var denied = await Assert.ThrowsAsync<EdenApiException>(() => teacher.CreateClassAsync(new ClassCreate { Name = "Class A", Language = "python", RegionFrom = 1, RegionTo = 2, QuestionCount = 5 }));
        Assert.Equal("forbidden", denied.Code);

        var code = await fx.Scalar<string>("SELECT 'ABCDEFGH' || lpad((floor(random() * 9999))::text, 4, '0')");
        await fx.Run("INSERT INTO teacher_codes (code, expires_at) VALUES (@c, now() + interval '1 day')", ("c", code));
        await teacher.BecomeTeacherAsync(code);
        Assert.Equal("teacher", teacher.Profile.Role);

        var cls = await teacher.CreateClassAsync(new ClassCreate { Name = "Class A", Language = "python", RegionFrom = 1, RegionTo = 2, QuestionCount = 5 });
        Assert.Equal((5, "teacher"), (cls.QuestionIds.Count, cls.Role));
        var joined = await student.JoinClassAsync(cls.Code.ToLowerInvariant());
        Assert.Equal(("student", "teachers_pet"), (joined.Role, joined.NewAchievements!.Single().Code));
        var result = await student.SubmitRunAsync(Fixed("class", await Set(cls.QuestionIds), classId: cls.Id));
        Assert.True(result!.Verified);
        Assert.Equal(0, result.CoinsEarned);   // Class Mode gives XP and no coins

        var results = (await teacher.GetClassResultsAsync(cls.Id)).Value;
        Assert.Equal(("Student_one", 1), (results.Students.Single().Name, results.Students.Single().Runs));
        var csv = await teacher.ExportClassCsvAsync(cls.Id);
        Assert.StartsWith("name,runs,best_score,answers,correct_answers,accuracy_percent\r\nStudent_one,1,", csv);
        var forbidden = await Assert.ThrowsAsync<EdenApiException>(() => student.GetClassResultsAsync(cls.Id));
        Assert.Equal("forbidden", forbidden.Code);

        await teacher.CloseClassAsync(cls.Id);
        var closed = await student.SubmitRunAsync(Fixed("class", await Set(cls.QuestionIds), classId: cls.Id));
        Assert.Equal("class_closed", closed!.RejectReason);
        await student.LeaveClassAsync(cls.Id);
        Assert.Empty((await student.GetClassesAsync()).Value);
    }
}
