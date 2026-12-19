using System.Net;
using System.Text.RegularExpressions;
using Eden.Client;
using Eden.Client.Storage;

namespace Eden.Client.Tests;

/// <summary>No server needed: the small database of the game, and a game that cannot reach the server.</summary>
public class StoreTests
{
    private static readonly DateTimeOffset T = new(2026, 12, 19, 10, 0, 0, TimeSpan.FromHours(7));

    [Fact]
    public void The_profile_is_written_and_read_back_exactly()
    {
        using var store = new SqliteClientStore(":memory:");
        Assert.Null(store.GetProfile());
        var p = new ProfileRow
        {
            PlayerKey = new string('k', 43), PlayerId = Guid.NewGuid().ToString(), FriendCode = "K7MQ4RXD", Name = "Coder_1", NameSynced = true, Introduced = true, Username = "player_one", Role = "teacher",
            Level = 7, Xp = 120, XpForNext = 400, Coins = 55, Rank = "Apprentice", CostumeCode = "explorer", DuelRating = 1012, DailyStreak = 3,
            UnlockedModes = new List<string> { "story", "practice", "daily", "class", "time_attack" }, UpdatedAt = T,
        };
        store.SaveProfile(p);
        var back = store.GetProfile()!;
        Assert.Equal((p.PlayerKey, p.PlayerId, p.FriendCode, p.Name, true, true, "player_one", "teacher"), (back.PlayerKey, back.PlayerId, back.FriendCode, back.Name, back.NameSynced, back.Introduced, back.Username, back.Role));
        Assert.Equal((7, 120, 400, 55, "Apprentice", "explorer", 1012, 3), (back.Level, back.Xp, back.XpForNext, back.Coins, back.Rank, back.CostumeCode, back.DuelRating, back.DailyStreak));
        Assert.Equal(p.UnlockedModes, back.UnlockedModes);
        Assert.Equal(T, back.UpdatedAt);
        Assert.True(back.HasAccount);

        p.Name = "Changed"; p.Username = null; p.CostumeCode = null;
        store.SaveProfile(p);   // a second write replaces the one row
        Assert.Equal(("Changed", null, null, false), (store.GetProfile()!.Name, store.GetProfile()!.Username, store.GetProfile()!.CostumeCode, store.GetProfile()!.HasAccount));
    }

    [Fact]
    public void A_key_that_is_not_43_characters_is_refused_by_the_database()
    {
        using var store = new SqliteClientStore(":memory:");
        Assert.ThrowsAny<Exception>(() => store.SaveProfile(new ProfileRow { PlayerKey = "short", Name = "Coder_1", UpdatedAt = T }));
    }

    [Fact]
    public void The_outbox_keeps_its_order_counts_attempts_and_forgets_what_was_sent()
    {
        using var store = new SqliteClientStore(":memory:");
        var a = store.Enqueue("run", "{\"id\":1}", T);
        var b = store.Enqueue("save", "{\"id\":2}", T.AddSeconds(1));
        var c = store.Enqueue("purchase", "{\"id\":3}", T.AddSeconds(2));
        Assert.Equal(3, store.OutboxCount());
        Assert.Equal(new[] { a, b }, store.PeekOutbox(2).Select(r => r.Id));
        store.MarkAttempt(a, "offline"); store.MarkAttempt(a, "offline");
        var first = store.PeekOutbox(1).Single();
        Assert.Equal((2, "offline", "run", "{\"id\":1}"), (first.Attempts, first.LastError, first.Kind, first.Payload));
        store.RemoveOutbox(a);
        Assert.Equal(new[] { b, c }, store.PeekOutbox(10).Select(r => r.Id));
        Assert.ThrowsAny<Exception>(() => store.Enqueue("coffee", "{}", T));   // only the kinds that the server knows
        store.ClearOutbox();
        Assert.Equal(0, store.OutboxCount());
    }

    [Fact]
    public void Saves_the_run_log_the_cache_and_the_settings_work_and_the_player_can_be_forgotten()
    {
        using var store = new SqliteClientStore(":memory:");
        store.SaveProfile(new ProfileRow { PlayerKey = new string('k', 43), Name = "Coder_1", UpdatedAt = T });
        store.PutSave(new SaveRow { Language = "python", RegionId = 2, Bugs = 1, State = "{\"map\":[1]}", UpdatedAt = T });
        store.PutSave(new SaveRow { Language = "python", RegionId = 3, Bugs = 0, State = "{}", UpdatedAt = T.AddMinutes(1), SyncedAt = T.AddMinutes(2) });   // the same language: replaced
        Assert.Equal((3, T.AddMinutes(2)), (store.GetSave("python")!.RegionId, store.GetSave("python")!.SyncedAt));
        Assert.Single(store.Saves());
        Assert.Null(store.GetSave("java"));

        var run = Guid.NewGuid();
        store.LogRun(new RunLogRow { Id = run, Mode = "practice", Language = "python", Result = "finished", StartedAt = T });
        store.LogRun(new RunLogRow { Id = run, Mode = "practice", Language = "python", Result = "finished", StartedAt = T });   // the same id twice: one line
        store.UpdateRun(run, "verified", 940, null);
        Assert.Equal(("verified", 940), (store.RunLog(10).Single().State, store.RunLog(10).Single().Score));

        Assert.Null(store.GetCache("friends", out _));
        store.PutCache("friends", "{\"a\":1}", T);
        store.PutCache("friends", "{\"a\":2}", T.AddMinutes(5));
        Assert.Equal(("{\"a\":2}", T.AddMinutes(5)), (store.GetCache("friends", out var at), at));

        store.SetMeta("content_version", "3"); store.SetSetting("volume", "0.4"); store.SetSetting("volume", "0.6");
        Assert.Equal(("3", "0.6"), (store.GetMeta("content_version"), store.GetSetting("volume")));

        store.ForgetPlayer();
        Assert.Null(store.GetProfile());
        Assert.Empty(store.Saves());
        Assert.Empty(store.RunLog(10));
        Assert.Null(store.GetCache("friends", out _));
        Assert.Null(store.GetMeta("content_version"));
        Assert.Equal("0.6", store.GetSetting("volume"));   // the settings are the computer's, not the player's
    }

    [Fact]
    public void A_database_file_keeps_everything_when_the_game_is_closed_and_opened_again()
    {
        var path = Path.Combine(Path.GetTempPath(), "eden_client_" + Guid.NewGuid().ToString("N") + ".db");
        try
        {
            string key;
            using (var first = EdenClient.Open(new EdenClientOptions(), new SqliteClientStore(path)))
            {
                key = first.Profile.PlayerKey;
                first.SetName("Paing_Htoo");
                first.QueueSave("python", 1, 0, "{\"a\":1}");
                first.Store.Dispose();
            }
            using var second = EdenClient.Open(new EdenClientOptions(), new SqliteClientStore(path));
            Assert.Equal((key, "Paing_Htoo", 1), (second.Profile.PlayerKey, second.Profile.Name, second.PendingCount));
            Assert.Equal("{\"a\":1}", second.GetSave("python")!.State);
            second.Store.Dispose();
        }
        finally
        {
            Microsoft.Data.Sqlite.SqliteConnection.ClearAllPools();
            foreach (var f in new[] { path, path + "-wal", path + "-shm" }) if (File.Exists(f)) File.Delete(f);
        }
    }
}

public class OfflineTests
{
    /// <summary>A computer with no network: every call fails the way it does when nothing answers.</summary>
    private sealed class NoNetwork : HttpMessageHandler
    {
        public int Calls;
        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
        {
            Calls++;
            throw new HttpRequestException("No such host is known.");
        }
    }

    private static (EdenClient Client, NoNetwork Net) Offline(string? name = null)
    {
        var net = new NoNetwork();
        return (EdenClient.Open(new EdenClientOptions { Handler = net, InitialName = name, WakeTimeout = TimeSpan.FromSeconds(2) }, new SqliteClientStore(":memory:")), net);
    }

    [Fact]
    public void The_first_start_makes_a_key_and_a_name_and_asks_nobody()
    {
        var (client, net) = Offline();
        Assert.Matches(@"^[A-Za-z0-9_-]{43}$", client.Profile.PlayerKey);
        Assert.Matches(@"^Coder_\d{5}$", client.Profile.Name);
        Assert.True(NameRules.IsValid(client.Profile.Name));
        Assert.False(client.Profile.Introduced);
        Assert.Equal(0, net.Calls);
        // two computers never share a key
        Assert.NotEqual(client.Profile.PlayerKey, Offline().Client.Profile.PlayerKey);
    }

    [Fact]
    public void A_name_from_the_name_box_is_kept_and_a_bad_one_is_not()
    {
        Assert.Equal("Htin_Lin", Offline("Htin_Lin").Client.Profile.Name);
        Assert.Matches(@"^Coder_\d{5}$", Offline("no way!").Client.Profile.Name);   // the box was skipped or the name was wrong: the game makes a name
        var (client, _) = Offline();
        client.SetName("Linn_Thant");
        Assert.Equal(("Linn_Thant", false), (client.Profile.Name, client.Profile.NameSynced));
        foreach (var bad in new[] { "ab", "has space", "name\n", new string('a', 21), "tag<b>", "" })
            Assert.Throws<ArgumentException>(() => client.SetName(bad));
        Assert.Equal("Linn_Thant", client.Profile.Name);
    }

    [Fact]
    public async Task Without_a_network_the_game_connects_to_nothing_and_everything_waits_in_the_outbox()
    {
        var (client, _) = Offline();
        var run = new RunSubmission
        {
            Mode = "practice", Language = "python", RegionId = 1, StartedAt = DateTimeOffset.UtcNow.AddMinutes(-2), FinishedAt = DateTimeOffset.UtcNow, Result = "finished",
            Answers = { new AnswerSubmission { Seq = 1, QuestionId = 1, Given = 1, TimeMs = 4000 } },
        };
        var id = client.QueueRun(run);
        client.QueueSave("python", 1, 0, "{}");
        client.QueuePurchase("shield");
        Assert.Equal(3, client.PendingCount);
        Assert.Equal(("practice", "pending"), (client.LocalRunLog().Single().Mode, client.LocalRunLog().Single().State));

        var connect = await client.ConnectAsync();
        Assert.False(connect.Online);
        Assert.Equal(SyncStop.Offline, connect.Sync.Stopped);
        Assert.Equal(3, connect.Sync.Remaining);

        var sync = await client.SyncAsync();
        Assert.Equal((false, SyncStop.Offline, 3), (sync.Online, sync.Stopped, sync.Remaining));
        Assert.NotEqual(Guid.Empty, id);
    }

    [Fact]
    public async Task A_read_without_a_network_and_without_an_earlier_answer_is_an_offline_error_with_a_formal_message()
    {
        var (client, _) = Offline();
        var e = await Assert.ThrowsAsync<EdenOfflineException>(() => client.GetLeaderboardAsync("survival", "python"));
        Assert.Equal("The server cannot be reached. The game continues offline, and results are sent later.", e.Message);
        await Assert.ThrowsAsync<EdenOfflineException>(() => client.GetFriendsAsync());
        await Assert.ThrowsAsync<EdenOfflineException>(() => client.SendFriendRequestAsync("K7MQ4RXD"));
    }

    [Fact]
    public void Versions_are_compared_as_numbers_not_as_text()
    {
        Assert.True(EdenClient.CompareVersions("2.0.0", "2.0.0") == 0);
        Assert.True(EdenClient.CompareVersions("2.10.0", "2.9.0") > 0);   // as text "2.10.0" is smaller
        Assert.True(EdenClient.CompareVersions("1.9.9", "2.0.0") < 0);
    }
}

public class MessageTests
{
    private static readonly string[] Codes =
    {
        "unknown_key", "player_banned", "invalid_credentials", "username_taken", "already_has_account", "no_account", "local_progress_exists", "forbidden", "not_found", "run_id_taken",
        "already_friends", "request_exists", "player_blocked", "friend_limit", "own_class", "class_closed", "payload_too_large", "validation_failed", "teacher_code_invalid",
        "name_not_allowed", "language_not_released", "insufficient_coins", "carry_limit", "already_owned", "not_for_sale", "not_owned", "purchase_id_taken", "client_too_old",
        "rate_limited", "mode_locked", "not_friends", "not_enough_questions", "duel_finished", "cannot_ban_admin", "method_not_allowed", "unavailable", "server_error",
    };

    [Fact]
    public void Every_code_of_the_server_has_a_formal_sentence()
    {
        foreach (var code in Codes)
        {
            var text = ErrorMessages.ForCode(code, 400);
            Assert.True(text.Length > 15 && text.EndsWith('.') || text.EndsWith('?'), code + ": " + text);
            Assert.NotEqual(ErrorMessages.ForCode("zz_unknown", 400), text);   // not the sentence for an unknown code
            // formal English: no contractions, no slang
            Assert.DoesNotMatch(new Regex(@"\b\w+'(t|s|re|ve|ll|d|m)\b", RegexOptions.IgnoreCase), text);
            Assert.DoesNotContain("!", text);
        }
        Assert.Equal("The server failed. Please try again later.", ErrorMessages.ForCode("brand_new_code", 500));
        Assert.Equal("The request could not be completed.", ErrorMessages.ForCode("brand_new_code", 400));
    }

    [Fact]
    public void Every_rejection_of_a_run_has_a_formal_sentence()
    {
        foreach (var reason in new[] { "mode_locked", "replay_mismatch", "content_outdated", "set_mismatch", "daily_already_played", "daily_date_mismatch", "duel_expired", "duel_already_played", "duel_not_yours", "class_closed", "class_not_member", "too_fast", "timeline_impossible" })
        {
            var text = ErrorMessages.ForRejection(reason);
            Assert.Matches(@"^(This|The) ", text);
            Assert.DoesNotMatch(new Regex(@"\b\w+'(t|s|re|ve|ll|d|m)\b"), text);
            Assert.NotEqual(ErrorMessages.ForRejection("something_else"), text);
        }
        Assert.Equal("This result was not counted because it could not be verified.", ErrorMessages.ForRejection(null));
    }
}
