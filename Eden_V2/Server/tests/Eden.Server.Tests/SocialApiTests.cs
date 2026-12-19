using System.Net;
using System.Net.Http.Json;
using System.Security.Cryptography;
using System.Text.Json;
using Eden.Server.Data.Content;
using Npgsql;

namespace Eden.Server.Tests;

/// <summary>Step S6: friends, Duels, classes and administration, against a real database (the fixture of the run tests: Python with synthetic questions).</summary>
[Collection("database")]
public sealed class SocialApiTests(RunFixture fx) : IClassFixture<RunFixture>
{
    private static string NewKey() => Convert.ToBase64String(RandomNumberGenerator.GetBytes(32)).TrimEnd('=').Replace('+', '-').Replace('/', '_');
    private static readonly DateTimeOffset Start = DateTimeOffset.UtcNow.AddMinutes(-30).ToOffset(TimeSpan.FromHours(7));

    private async Task<(HttpStatusCode Status, JsonElement Body)> Call(HttpMethod method, string path, string? key, object? body = null)
    {
        var request = new HttpRequestMessage(method, "/api/v1" + path);
        if (key is not null) request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + key);
        request.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        if (body is not null) request.Content = JsonContent.Create(body);
        var response = await fx.Client.SendAsync(request);
        var text = await response.Content.ReadAsStringAsync();
        return (response.StatusCode, text.Length > 0 && response.Content.Headers.ContentType?.MediaType != "text/csv" ? JsonDocument.Parse(text).RootElement.Clone() : default);
    }

    private sealed record Player(string Key, Guid Id, string FriendCode, string Name);

    private async Task<Player> NewPlayer(string? role = null)
    {
        var key = NewKey();
        var name = "P" + Guid.NewGuid().ToString("N")[..10];
        var (status, me) = await Call(HttpMethod.Post, "/me", key, new { name });
        Assert.Equal(HttpStatusCode.Created, status);
        var player = new Player(key, Guid.Parse(me.GetProperty("id").GetString()!), me.GetProperty("friendCode").GetString()!, name);
        if (role is not null) await Run("UPDATE players SET role = @r::player_role WHERE id = @p", ("r", role), ("p", player.Id));
        return player;
    }

    private async Task Run(string sql, params (string Name, object Value)[] args)
    {
        await TestRetry.Async(async () =>
        {
            await using var cmd = fx.Data!.CreateCommand(sql);
            foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
            await cmd.ExecuteNonQueryAsync();
        });
    }

    private async Task<T> Scalar<T>(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = fx.Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        return (T)(await cmd.ExecuteScalarAsync())!;
    }

    private Task Release(string code) => Run("UPDATE languages SET is_released = true WHERE code = @c", ("c", code));

    /// <summary>Wins the Story regions, so that the modes open (Duels open after chapter 4).</summary>
    private async Task Unlock(Player p, params int[] regions)
    {
        foreach (var region in regions)
            await Run("""
                INSERT INTO runs (id, player_id, mode_id, language_id, region_id, started_at, result, client_version, verified)
                VALUES (gen_random_uuid(), @p, (SELECT id FROM modes WHERE code = 'story'), (SELECT id FROM languages WHERE code = 'python'), @r, now() - interval '2 days', 'won', '2.0.0', true)
                """, ("p", p.Id), ("r", region));
    }

    private static readonly Lazy<Dictionary<int, string>> ShippedCorrect = new(() =>
        QuestionFileReader.ReadFolder(ContentFixture.ContentFolder).Languages.Single(l => l.Language == "python").Questions.ToDictionary(q => q.Id, q => q.CorrectJson));

    /// <summary>The answer of a shipped question: the index of a choice, or the order of the lines for a question to put in order.</summary>
    private static object ShippedGiven(int id, bool right)
    {
        var json = ShippedCorrect.Value[id];
        if (json.StartsWith('['))
        {
            var order = System.Text.Json.JsonSerializer.Deserialize<int[]>(json)!;
            return right ? order : order.Reverse().ToArray();
        }
        var index = int.Parse(json);
        return right ? index : (index + 1) % 4;
    }

    private static object A(int seq, int qid, object? given, int ms, string? powerUp = null) => new { seq, questionId = qid, given, timeMs = ms, usedHint = false, powerUp };

    /// <summary>The questions of a set answered rightly or wrongly (the synthetic questions have the right answer 1, the shipped ones are read from the files).</summary>
    private static IEnumerable<object> Answers(IEnumerable<int> ids, bool right = true, int ms = 5000) =>
        ids.Select((id, i) => A(i + 1, id, id >= 1000 ? (right ? 1 : 0) : ShippedGiven(id, right), ms));

    private static object RightAnswer(int id) => id >= 1000 ? 1 : ShippedGiven(id, true);

    private static Dictionary<string, object?> RunBody(string mode, IEnumerable<object> answers, string result = "finished", Guid? duelId = null, Guid? classId = null, int durationSeconds = 600) => new()
    {
        ["id"] = Guid.NewGuid(), ["mode"] = mode, ["language"] = "python", ["result"] = result, ["clientVersion"] = "2.0.0", ["contentVersion"] = 1,
        ["duelId"] = duelId, ["classId"] = classId, ["startedAt"] = Start, ["finishedAt"] = Start.AddSeconds(durationSeconds), ["answers"] = answers,
    };

    private async Task<JsonElement> Post(Player p, object run, HttpStatusCode expected = HttpStatusCode.Created)
    {
        var (status, body) = await Call(HttpMethod.Post, "/runs", p.Key, run);
        Assert.Equal(expected, status);
        return body;
    }

    private static int[] Ids(JsonElement list) => list.EnumerateArray().Select(x => x.GetInt32()).ToArray();
    private static Guid IdOf(JsonElement e) => Guid.Parse(e.GetProperty("id").GetString()!);

    private async Task Befriend(Player a, Player b)
    {
        Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode })).Status);
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Post, $"/friends/{a.FriendCode}/accept", b.Key)).Status);
    }

    /// <summary>Gives an achievement before the test starts, so that its coins do not mix with the coins that the test counts (ten right answers in a row earn Streak 10).</summary>
    private Task Earned(Player p, string code) =>
        Run("INSERT INTO player_achievements (player_id, achievement_id) SELECT @p, id FROM achievements WHERE code = @c", ("p", p.Id), ("c", code));

    private Task<int> Coins(Player p) => Scalar<int>("SELECT coins FROM players WHERE id = @p", ("p", p.Id));
    private Task<int> Rating(Player p) => Scalar<int>("SELECT duel_rating::int FROM players WHERE id = @p", ("p", p.Id));

    // ---------------------------------------------------------------------------------------------------------------- friends
    [FactIfDb]
    public async Task A_friend_request_is_accepted_and_both_players_see_the_friend()
    {
        var a = await NewPlayer(); var b = await NewPlayer();
        Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode.ToLowerInvariant() })).Status);   // the code is read in any case

        var (_, mine) = await Call(HttpMethod.Get, "/friends", a.Key);
        Assert.Equal(b.FriendCode, mine.GetProperty("sent")[0].GetProperty("friendCode").GetString());
        Assert.Equal(0, mine.GetProperty("friends").GetArrayLength());
        var (_, theirs) = await Call(HttpMethod.Get, "/friends", b.Key);
        Assert.Equal((a.Name, a.FriendCode), (theirs.GetProperty("received")[0].GetProperty("name").GetString(), theirs.GetProperty("received")[0].GetProperty("friendCode").GetString()));

        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Post, $"/friends/{a.FriendCode}/accept", b.Key)).Status);
        foreach (var (player, other) in new[] { (a, b), (b, a) })
        {
            var (_, lists) = await Call(HttpMethod.Get, "/friends", player.Key);
            Assert.Equal(other.FriendCode, lists.GetProperty("friends")[0].GetProperty("friendCode").GetString());
            Assert.Equal(1, lists.GetProperty("friends")[0].GetProperty("level").GetInt32());
            Assert.Equal(0, lists.GetProperty("received").GetArrayLength() + lists.GetProperty("sent").GetArrayLength());
        }
    }

    [FactIfDb]
    public async Task Friend_requests_that_make_no_sense_are_refused()
    {
        var a = await NewPlayer(); var b = await NewPlayer();
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = "ZZZZZZZZ" })).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = a.FriendCode })).Status);   // myself
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = "abc" })).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/friends", a.Key, new { })).Status);
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, $"/friends/{b.FriendCode}/accept", a.Key)).Status);   // b has not asked

        Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode })).Status);
        var (status, again) = await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode });
        Assert.Equal((HttpStatusCode.Conflict, "request_exists"), (status, again.GetProperty("code").GetString()));
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, $"/friends/{b.FriendCode}/accept", a.Key)).Status);   // a cannot accept the own request

        await Call(HttpMethod.Post, $"/friends/{a.FriendCode}/accept", b.Key);
        var (s2, friends) = await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode });
        Assert.Equal((HttpStatusCode.Conflict, "already_friends"), (s2, friends.GetProperty("code").GetString()));
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Get, "/friends", null)).Status);
    }

    [FactIfDb]
    public async Task Two_requests_to_each_other_make_a_friendship()
    {
        var a = await NewPlayer(); var b = await NewPlayer();
        await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode });
        await Call(HttpMethod.Post, "/friends", b.Key, new { friendCode = a.FriendCode });
        var (_, lists) = await Call(HttpMethod.Get, "/friends", a.Key);
        Assert.Equal(1, lists.GetProperty("friends").GetArrayLength());
        Assert.Equal(2, await Scalar<int>("SELECT count(*)::int FROM friend_links WHERE status = 'accepted' AND player_id IN (@a, @b)", ("a", a.Id), ("b", b.Id)));
    }

    [FactIfDb]
    public async Task A_block_is_not_shown_and_only_the_blocker_can_lift_it()
    {
        var a = await NewPlayer(); var b = await NewPlayer();
        await Befriend(a, b);

        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Post, $"/friends/{b.FriendCode}/block", a.Key)).Status);   // a blocks b: the friendship goes
        Assert.Equal(0, (await Call(HttpMethod.Get, "/friends", b.Key)).Body.GetProperty("friends").GetArrayLength());
        Assert.Equal(0, (await Call(HttpMethod.Get, "/friends", a.Key)).Body.GetProperty("friends").GetArrayLength());

        // b asks again: the same answer as always, but nothing is written
        Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/friends", b.Key, new { friendCode = a.FriendCode })).Status);
        Assert.Equal(0, (await Call(HttpMethod.Get, "/friends", a.Key)).Body.GetProperty("received").GetArrayLength());
        Assert.Equal(0, (await Call(HttpMethod.Get, "/friends", b.Key)).Body.GetProperty("sent").GetArrayLength());

        // b cannot lift the block by removing the friend; a has to remove it
        await Call(HttpMethod.Delete, $"/friends/{a.FriendCode}", b.Key);
        Assert.Equal(1, await Scalar<int>("SELECT count(*)::int FROM friend_links WHERE player_id = @a AND friend_id = @b AND status = 'blocked'", ("a", a.Id), ("b", b.Id)));
        var (status, own) = await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode });   // a asks the blocked player
        Assert.Equal((HttpStatusCode.Conflict, "player_blocked"), (status, own.GetProperty("code").GetString()));

        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, $"/friends/{b.FriendCode}", a.Key)).Status);
        Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode })).Status);
        Assert.Equal(1, (await Call(HttpMethod.Get, "/friends", b.Key)).Body.GetProperty("received").GetArrayLength());
    }

    [FactIfDb]
    public async Task A_request_can_be_refused_or_cancelled_and_a_friend_can_be_removed()
    {
        var a = await NewPlayer(); var b = await NewPlayer(); var c = await NewPlayer();
        await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode });
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, $"/friends/{a.FriendCode}", b.Key)).Status);   // b refuses
        Assert.Equal(0, (await Call(HttpMethod.Get, "/friends", a.Key)).Body.GetProperty("sent").GetArrayLength());
        await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode });
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, $"/friends/{b.FriendCode}", a.Key)).Status);   // a cancels
        Assert.Equal(0, (await Call(HttpMethod.Get, "/friends", b.Key)).Body.GetProperty("received").GetArrayLength());

        await Befriend(a, c);
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, $"/friends/{c.FriendCode}", a.Key)).Status);
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM friend_links WHERE player_id IN (@a, @c)", ("a", a.Id), ("c", c.Id)));
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Delete, "/friends/ZZZZZZZZ", a.Key)).Status);
    }

    [FactIfDb]
    public async Task A_player_can_send_20_friend_requests_a_day()
    {
        var a = await NewPlayer();
        for (var i = 0; i < 20; i++) Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = "ZZZZZZZZ" })).Status);
        var (status, body) = await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = "ZZZZZZZZ" });
        Assert.Equal((HttpStatusCode.TooManyRequests, "rate_limited"), (status, body.GetProperty("code").GetString()));
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/friends", a.Key)).Status);   // only the requests are limited
    }

    // ---------------------------------------------------------------------------------------------------------------- Duels
    [FactIfDb]
    public async Task A_Duel_needs_chapter_4_a_friend_and_a_released_language()
    {
        await Release("python");
        var a = await NewPlayer(); var b = await NewPlayer(); var stranger = await NewPlayer();
        var (locked, body) = await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 1 });
        Assert.Equal((HttpStatusCode.Forbidden, "mode_locked"), (locked, body.GetProperty("code").GetString()));

        await Unlock(a, 1, 2, 3, 4);
        await Befriend(a, b);
        var (s1, notFriend) = await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 1, opponentFriendCode = stranger.FriendCode });
        Assert.Equal((HttpStatusCode.Forbidden, "not_friends"), (s1, notFriend.GetProperty("code").GetString()));
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 1, opponentFriendCode = "ZZZZZZZZ" })).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 4 })).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/duels", a.Key, new { band = 1 })).Status);
        var (s2, php) = await Call(HttpMethod.Post, "/duels", a.Key, new { language = "php", band = 1 });
        Assert.Equal((HttpStatusCode.UnprocessableEntity, "language_not_released"), (s2, php.GetProperty("code").GetString()));
        Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 2, opponentFriendCode = b.FriendCode })).Status);
    }

    [FactIfDb]
    public async Task A_ghost_Duel_ends_at_once_pays_100_coins_for_a_win_and_does_not_change_the_rating()
    {
        await Release("python");
        var p = await NewPlayer();
        await Unlock(p, 1, 2, 3, 4);
        var (status, duel) = await Call(HttpMethod.Post, "/duels", p.Key, new { language = "python", band = 1 });
        Assert.Equal(HttpStatusCode.Created, status);
        Assert.Equal(("created", true, "challenger", 1), (duel.GetProperty("status").GetString(), duel.GetProperty("isGhost").GetBoolean(), duel.GetProperty("role").GetString(), duel.GetProperty("band").GetInt32()));
        Assert.Equal(JsonValueKind.Null, duel.GetProperty("opponent").ValueKind);
        var ids = Ids(duel.GetProperty("questionIds"));
        Assert.Equal(10, ids.Distinct().Count());
        var id = IdOf(duel);

        await Earned(p, "streak_10");
        var before = await Coins(p);
        var result = await Post(p, RunBody("duel", Answers(ids), duelId: id));   // every answer right in 5 seconds: Rook cannot score more than that
        Assert.Equal("verified", result.GetProperty("status").GetString());
        Assert.Equal(100, result.GetProperty("coinsEarned").GetInt32());
        var summary = result.GetProperty("duel");
        Assert.Equal(("finished", "won", 0), (summary.GetProperty("status").GetString(), summary.GetProperty("outcome").GetString(), summary.GetProperty("ratingChange").GetInt32()));
        Assert.Equal(p.Name, summary.GetProperty("winner").GetString());
        Assert.True(summary.GetProperty("myScore").GetInt32() > summary.GetProperty("opponentScore").GetInt32());
        Assert.Equal(100000, summary.GetProperty("opponentTimeMs").GetInt32());   // Rook takes 10 seconds for each question
        Assert.Equal(before + 100, await Coins(p));
        Assert.Equal(1000, await Rating(p));
        Assert.Equal(1, await Scalar<int>("SELECT value::int FROM player_counters WHERE player_id = @p AND counter = 'ghost_wins'", ("p", p.Id)));

        // the same result every time it is read (Rook's numbers are kept)
        var (_, again) = await Call(HttpMethod.Get, $"/duels/{id}", p.Key);
        Assert.Equal(summary.GetProperty("opponentScore").GetInt32(), again.GetProperty("opponentScore").GetInt32());
        var (_, finished) = await Call(HttpMethod.Get, "/duels?box=finished", p.Key);
        Assert.Equal(id.ToString(), finished[0].GetProperty("id").GetString());
        Assert.Equal(0, (await Call(HttpMethod.Get, "/duels?box=sent", p.Key)).Body.GetArrayLength());

        // a Duel is played once
        var second = await Post(p, RunBody("duel", Answers(ids), duelId: id));
        Assert.Equal(("rejected", "duel_expired"), (second.GetProperty("status").GetString(), second.GetProperty("rejectReason").GetString()));
    }

    [FactIfDb]
    public async Task A_lost_ghost_Duel_pays_nothing_and_has_no_winner()
    {
        await Release("python");
        var p = await NewPlayer();
        await Unlock(p, 1, 2, 3, 4);
        var (_, duel) = await Call(HttpMethod.Post, "/duels", p.Key, new { language = "python", band = 3 });
        var ids = Ids(duel.GetProperty("questionIds"));
        var result = await Post(p, RunBody("duel", Answers(ids, right: false, ms: 20000), duelId: IdOf(duel), durationSeconds: 300));
        Assert.Equal(0, result.GetProperty("coinsEarned").GetInt32());
        var summary = result.GetProperty("duel");
        Assert.Equal("lost", summary.GetProperty("outcome").GetString());
        Assert.Equal(JsonValueKind.Null, summary.GetProperty("winner").ValueKind);
        Assert.Equal(0, summary.GetProperty("myScore").GetInt32());
    }

    [FactIfDb]
    public async Task A_Duel_between_friends_is_played_by_both_and_decided_with_an_Elo_step()
    {
        await Release("python");
        var a = await NewPlayer(); var b = await NewPlayer();
        await Unlock(a, 1, 2, 3, 4);
        await Befriend(a, b);
        var (_, duel) = await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 1, opponentFriendCode = b.FriendCode });
        var id = IdOf(duel);
        var ids = Ids(duel.GetProperty("questionIds"));
        Assert.Equal(b.Name, duel.GetProperty("opponent").GetString());
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Get, $"/duels/{id}", b.Key)).Status);       // not delivered yet
        Assert.Equal(0, (await Call(HttpMethod.Get, "/duels", b.Key)).Body.GetArrayLength());
        await Earned(a, "streak_10");
        var coinsA = await Coins(a);

        var first = await Post(a, RunBody("duel", Answers(ids), duelId: id));
        Assert.Equal("sent", first.GetProperty("duel").GetProperty("status").GetString());
        Assert.Equal(0, first.GetProperty("coinsEarned").GetInt32());
        Assert.Equal(JsonValueKind.Null, first.GetProperty("duel").GetProperty("opponentScore").ValueKind);

        // the Duel is in the inbox of b, with its questions; the score of a is hidden
        var (_, inbox) = await Call(HttpMethod.Get, "/duels?box=inbox", b.Key);
        Assert.Equal(id.ToString(), inbox[0].GetProperty("id").GetString());
        Assert.Equal(("opponent", a.Name), (inbox[0].GetProperty("role").GetString(), inbox[0].GetProperty("challenger").GetString()));
        Assert.Equal(ids, Ids(inbox[0].GetProperty("questionIds")));
        Assert.Equal(JsonValueKind.Null, inbox[0].GetProperty("opponentScore").ValueKind);
        var (_, waiting) = await Call(HttpMethod.Get, "/duels?box=sent", a.Key);
        Assert.Equal(id.ToString(), waiting[0].GetProperty("id").GetString());

        Assert.Equal("duel_not_yours", (await Post(await NewPlayer(), RunBody("duel", Answers(ids), duelId: id))).GetProperty("rejectReason").GetString());   // a third player

        var last = await Post(b, RunBody("duel", Answers(ids, right: false), duelId: id));
        var summary = last.GetProperty("duel");
        Assert.Equal(("finished", "lost", -12), (summary.GetProperty("status").GetString(), summary.GetProperty("outcome").GetString(), summary.GetProperty("ratingChange").GetInt32()));
        Assert.Equal(0, last.GetProperty("coinsEarned").GetInt32());
        Assert.Equal(a.Name, summary.GetProperty("winner").GetString());

        // the winner is the player who sent the first run: the rating, the coins and the counter reach that player now
        Assert.Equal((1012, 988), (await Rating(a), await Rating(b)));
        Assert.Equal(coinsA + 100, await Coins(a));
        Assert.Equal(1, await Scalar<int>("SELECT value::int FROM player_counters WHERE player_id = @p AND counter = 'duels_won'", ("p", a.Id)));
        var (_, seenByA) = await Call(HttpMethod.Get, $"/duels/{id}", a.Key);
        Assert.Equal(("won", 12), (seenByA.GetProperty("outcome").GetString(), seenByA.GetProperty("ratingChange").GetInt32()));
        Assert.Equal(0, seenByA.GetProperty("opponentScore").GetInt32());
        Assert.Equal(0, (await Call(HttpMethod.Get, "/duels?box=inbox", b.Key)).Body.GetArrayLength());
        Assert.Equal(id.ToString(), (await Call(HttpMethod.Get, "/duels?box=finished", b.Key)).Body[0].GetProperty("id").GetString());
        Assert.Equal(1012, (await Call(HttpMethod.Get, "/me", a.Key)).Body.GetProperty("duelRating").GetInt32());

        var again = await Post(b, RunBody("duel", Answers(ids), duelId: id));
        Assert.Equal("duel_expired", again.GetProperty("rejectReason").GetString());   // a finished Duel
    }

    [FactIfDb]
    public async Task A_Duel_between_friends_can_end_in_a_draw()
    {
        await Release("python");
        var a = await NewPlayer(); var b = await NewPlayer();
        await Unlock(a, 1, 2, 3, 4);
        await Befriend(a, b);
        var (_, duel) = await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 2, opponentFriendCode = b.FriendCode });
        var id = IdOf(duel);
        var ids = Ids(duel.GetProperty("questionIds"));
        await Post(a, RunBody("duel", Answers(ids), duelId: id));
        var last = await Post(b, RunBody("duel", Answers(ids), duelId: id));   // the same answers in the same times
        var summary = last.GetProperty("duel");
        Assert.Equal(("draw", 0), (summary.GetProperty("outcome").GetString(), summary.GetProperty("ratingChange").GetInt32()));
        Assert.Equal(JsonValueKind.Null, summary.GetProperty("winner").ValueKind);
        Assert.Equal(0, last.GetProperty("coinsEarned").GetInt32());
        Assert.Equal((1000, 1000), (await Rating(a), await Rating(b)));
    }

    [FactIfDb]
    public async Task A_Duel_run_must_use_exactly_the_questions_of_the_Duel()
    {
        await Release("python");
        var p = await NewPlayer();
        await Unlock(p, 1, 2, 3, 4);
        async Task<string> Rejected(Dictionary<string, object?> run) { var b = await Post(p, run); Assert.Equal("rejected", b.GetProperty("status").GetString()); return b.GetProperty("rejectReason").GetString()!; }
        var (_, duel) = await Call(HttpMethod.Post, "/duels", p.Key, new { language = "python", band = 1 });
        var id = IdOf(duel);
        var ids = Ids(duel.GetProperty("questionIds"));
        var others = Enumerable.Range(0, 40).Select(i => RunFixture.Q(3, i)).Where(q => !ids.Contains(q)).Take(10);

        Assert.Equal("set_mismatch", await Rejected(RunBody("duel", Answers(others), duelId: id)));
        Assert.Equal("set_mismatch", await Rejected(RunBody("duel", Answers(ids.Take(9)), duelId: id)));                                   // a question is missing
        Assert.Equal("set_mismatch", await Rejected(RunBody("duel", Answers(ids.Take(9).Append(ids[0])), duelId: id)));                    // a question twice
        Assert.Equal("power_up_not_allowed", await Rejected(RunBody("duel", ids.Select((q, i) => A(i + 1, q, RightAnswer(q), 5000, i == 0 ? "shield" : null)), duelId: id)));
        Assert.Equal("duel_not_yours", await Rejected(RunBody("duel", Answers(ids), duelId: Guid.NewGuid())));
        var (status, body) = await Call(HttpMethod.Post, "/runs", p.Key, RunBody("duel", Answers(ids)));                                  // no duelId
        Assert.Equal(HttpStatusCode.UnprocessableEntity, status);
        Assert.True(body.GetProperty("fields").TryGetProperty("duelId", out _));
        // the refused runs did not use the Duel up
        Assert.Equal("verified", (await Post(p, RunBody("duel", Answers(ids), duelId: id))).GetProperty("status").GetString());
    }

    [FactIfDb]
    public async Task The_opponent_can_decline_and_an_old_Duel_expires_when_it_is_read()
    {
        await Release("python");
        var a = await NewPlayer(); var b = await NewPlayer();
        await Unlock(a, 1, 2, 3, 4);
        await Befriend(a, b);
        async Task<(Guid Id, int[] Ids)> Challenge()
        {
            var (_, duel) = await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 1, opponentFriendCode = b.FriendCode });
            return (IdOf(duel), Ids(duel.GetProperty("questionIds")));
        }

        var (declined, ids) = await Challenge();
        await Post(a, RunBody("duel", Answers(ids), duelId: declined));
        Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Delete, $"/duels/{declined}", a.Key)).Status);   // only the opponent declines
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, $"/duels/{declined}", b.Key)).Status);
        Assert.Equal("expired", (await Call(HttpMethod.Get, $"/duels/{declined}", b.Key)).Body.GetProperty("status").GetString());
        Assert.Equal("duel_expired", (await Post(b, RunBody("duel", Answers(ids), duelId: declined))).GetProperty("rejectReason").GetString());
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Delete, $"/duels/{Guid.NewGuid()}", b.Key)).Status);

        // 48 hours pass: the Duel is set to expired by the call that reads it, and its run is refused
        var (late, lateIds) = await Challenge();
        await Post(a, RunBody("duel", Answers(lateIds), duelId: late));
        await Run("UPDATE duels SET created_at = now() - interval '3 days', expires_at = now() - interval '1 day' WHERE id = @id", ("id", late));
        Assert.Equal(0, (await Call(HttpMethod.Get, "/duels?box=inbox", b.Key)).Body.GetArrayLength());
        Assert.Equal("expired", await Scalar<string>("SELECT status::text FROM duels WHERE id = @id", ("id", late)));
        Assert.Equal("duel_expired", (await Post(b, RunBody("duel", Answers(lateIds), duelId: late))).GetProperty("rejectReason").GetString());
        Assert.Contains(late.ToString(), (await Call(HttpMethod.Get, "/duels?box=finished", a.Key)).Body.EnumerateArray().Select(d => d.GetProperty("id").GetString()));
    }

    [FactIfDb]
    public async Task Only_the_first_three_Duel_wins_of_a_day_pay_coins_and_three_wins_over_Rook_earn_Rival_Friend()
    {
        await Release("python");
        var p = await NewPlayer();
        await Unlock(p, 1, 2, 3, 4);
        await Earned(p, "streak_10");
        var paid = new List<int>();
        var earned = new List<string>();
        for (var i = 0; i < 4; i++)
        {
            var (_, duel) = await Call(HttpMethod.Post, "/duels", p.Key, new { language = "python", band = 1 });
            var result = await Post(p, RunBody("duel", Answers(Ids(duel.GetProperty("questionIds"))), duelId: IdOf(duel)));
            paid.Add(result.GetProperty("coinsEarned").GetInt32());
            earned.AddRange(result.GetProperty("newAchievements").EnumerateArray().Select(a => a.GetProperty("code").GetString()!));
        }
        Assert.Equal(new[] { 100, 100, 100, 0 }, paid);
        Assert.Equal(new[] { "rival_friend" }, earned);
        Assert.Equal(3, await Scalar<int>("SELECT count(*)::int FROM duels WHERE challenger_id = @p AND reward_given", ("p", p.Id)));
    }

    [FactIfDb]
    public async Task Duelist_is_earned_by_the_winner_of_the_fifth_Duel_even_when_the_other_player_ends_it()
    {
        await Release("python");
        var a = await NewPlayer(); var b = await NewPlayer();
        await Unlock(a, 1, 2, 3, 4);
        await Befriend(a, b);
        await Run("INSERT INTO player_counters (player_id, counter, value) VALUES (@a, 'duels_won', 4)", ("a", a.Id));
        var (_, duel) = await Call(HttpMethod.Post, "/duels", a.Key, new { language = "python", band = 1, opponentFriendCode = b.FriendCode });
        var ids = Ids(duel.GetProperty("questionIds"));
        await Post(a, RunBody("duel", Answers(ids), duelId: IdOf(duel)));
        await Post(b, RunBody("duel", Answers(ids, right: false), duelId: IdOf(duel)));
        var (_, achievements) = await Call(HttpMethod.Get, "/me/achievements", a.Key);
        var duelist = achievements.EnumerateArray().Single(x => x.GetProperty("code").GetString() == "duelist");
        Assert.NotEqual(JsonValueKind.Null, duelist.GetProperty("earnedAt").ValueKind);
    }

    // ---------------------------------------------------------------------------------------------------------------- classes
    private async Task<JsonElement> MakeClass(Player teacher, int count = 5, int from = 1, int to = 2)
    {
        var (status, body) = await Call(HttpMethod.Post, "/classes", teacher.Key, new { name = "Class 1A", language = "python", regionFrom = from, regionTo = to, questionCount = count });
        Assert.Equal(HttpStatusCode.Created, status);
        return body;
    }

    [FactIfDb]
    public async Task Only_a_teacher_makes_a_class_and_the_set_of_questions_is_fixed()
    {
        await Release("python"); await Release("java");
        var student = await NewPlayer(); var teacher = await NewPlayer("teacher");
        var (denied, body) = await Call(HttpMethod.Post, "/classes", student.Key, new { name = "X", language = "python", regionFrom = 1, regionTo = 2 });
        Assert.Equal((HttpStatusCode.Forbidden, "forbidden"), (denied, body.GetProperty("code").GetString()));

        var made = await MakeClass(teacher, 8);
        Assert.Matches("^[A-HJKMNP-Z2-9]{6}$", made.GetProperty("code").GetString()!);
        Assert.Equal(8, Ids(made.GetProperty("questionIds")).Distinct().Count());
        Assert.Equal(("teacher", 0, false, "Class 1A"), (made.GetProperty("role").GetString(), made.GetProperty("members").GetInt32(), made.GetProperty("closed").GetBoolean(), made.GetProperty("name").GetString()));
        var (_, list) = await Call(HttpMethod.Get, "/classes", teacher.Key);
        Assert.Equal(made.GetProperty("id").GetString(), list[0].GetProperty("id").GetString());
        // the set is stored: it does not change when it is read again
        var (_, same) = await Call(HttpMethod.Get, $"/classes/{made.GetProperty("id").GetString()}", teacher.Key);
        Assert.Equal(Ids(made.GetProperty("questionIds")), Ids(same.GetProperty("questionIds")));

        foreach (var bad in new object[]
        {
            new { name = "", language = "python", regionFrom = 1, regionTo = 2 },
            new { name = "X", language = "python", regionFrom = 3, regionTo = 2 },
            new { name = "X", language = "python", regionFrom = 0, regionTo = 2 },
            new { name = "X", language = "python", regionFrom = 1, regionTo = 7 },
            new { name = "X", language = "python", regionFrom = 1, regionTo = 2, questionCount = 4 },
            new { name = "X", language = "python", regionFrom = 1, regionTo = 2, questionCount = 51 },
            new { name = "X", language = "python", regionFrom = 1, regionTo = 2, deadline = DateTimeOffset.UtcNow.AddDays(-1) },
        })
            Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/classes", teacher.Key, bad)).Status);

        var (s2, few) = await Call(HttpMethod.Post, "/classes", teacher.Key, new { name = "X", language = "java", regionFrom = 1, regionTo = 1, questionCount = 50 });
        Assert.Equal((HttpStatusCode.UnprocessableEntity, "not_enough_questions"), (s2, few.GetProperty("code").GetString()));
    }

    [FactIfDb]
    public async Task A_student_joins_with_the_code_plays_the_set_and_the_teacher_sees_the_results()
    {
        await Release("python");
        var teacher = await NewPlayer("teacher"); var s1 = await NewPlayer(); var s2 = await NewPlayer(); var outsider = await NewPlayer();
        var made = await MakeClass(teacher);
        var id = IdOf(made);
        var ids = Ids(made.GetProperty("questionIds"));
        var code = made.GetProperty("code").GetString()!;

        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/classes/join", s1.Key, new { code = "ZZZZZZ" })).Status);
        var (joined, class1) = await Call(HttpMethod.Post, "/classes/join", s1.Key, new { code = code[..3].ToLowerInvariant() + "-" + code[3..] });   // typed as abc-xyz
        Assert.Equal(HttpStatusCode.OK, joined);
        Assert.Equal(("student", 1), (class1.GetProperty("role").GetString(), class1.GetProperty("members").GetInt32()));
        Assert.Equal(new[] { "teachers_pet" }, class1.GetProperty("newAchievements").EnumerateArray().Select(a => a.GetProperty("code").GetString()).ToArray());
        var (_, again) = await Call(HttpMethod.Post, "/classes/join", s1.Key, new { code });
        Assert.False(again.TryGetProperty("newAchievements", out _));   // nothing new the second time
        Assert.Equal(1, again.GetProperty("members").GetInt32());
        await Call(HttpMethod.Post, "/classes/join", s2.Key, new { code });
        Assert.Equal(HttpStatusCode.Conflict, (await Call(HttpMethod.Post, "/classes/join", teacher.Key, new { code })).Status);

        // the student reads the class with the questions; a stranger cannot
        var (_, asStudent) = await Call(HttpMethod.Get, $"/classes/{id}", s1.Key);
        Assert.Equal(ids, Ids(asStudent.GetProperty("questionIds")));
        Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Get, $"/classes/{id}", outsider.Key)).Status);
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Get, $"/classes/{Guid.NewGuid()}", s1.Key)).Status);
        Assert.Equal(id.ToString(), (await Call(HttpMethod.Get, "/classes", s1.Key)).Body[0].GetProperty("id").GetString());

        // s1 plays the set twice (the best score counts); s2 plays it once, with every answer wrong
        var coinsBefore = await Coins(s1);
        var good = await Post(s1, RunBody("class", Answers(ids), classId: id));
        Assert.Equal(("verified", 0), (good.GetProperty("status").GetString(), good.GetProperty("coinsEarned").GetInt32()));   // XP, and no coins
        Assert.True(good.GetProperty("xpEarned").GetInt32() > 0);
        Assert.Equal(coinsBefore, await Coins(s1));
        await Post(s1, RunBody("class", Answers(ids, right: false), classId: id));
        await Post(s2, RunBody("class", Answers(ids, right: false), classId: id));

        var (_, mine) = await Call(HttpMethod.Get, $"/classes/{id}", s1.Key);
        Assert.Equal(2, mine.GetProperty("myRuns").GetInt32());
        Assert.Equal(good.GetProperty("score").GetInt32(), mine.GetProperty("myBestScore").GetInt32());

        var (status, results) = await Call(HttpMethod.Get, $"/classes/{id}/results", teacher.Key);
        Assert.Equal(HttpStatusCode.OK, status);
        var students = results.GetProperty("students").EnumerateArray().ToDictionary(x => x.GetProperty("name").GetString()!);
        var line = students[s1.Name];
        Assert.Equal((2, 10, 5, 50.0), (line.GetProperty("runs").GetInt32(), line.GetProperty("answers").GetInt32(), line.GetProperty("correctAnswers").GetInt32(), line.GetProperty("accuracyPercent").GetDouble()));
        Assert.Equal(good.GetProperty("score").GetInt32(), line.GetProperty("bestScore").GetInt32());
        Assert.Equal((1, 0), (students[s2.Name].GetProperty("runs").GetInt32(), students[s2.Name].GetProperty("bestScore").GetInt32()));
        Assert.Equal(5, results.GetProperty("hardQuestions").GetArrayLength());   // every question was missed by somebody
        Assert.InRange(results.GetProperty("hardQuestions")[0].GetProperty("correctPercent").GetDouble(), 0, 34);   // 1 right answer in 3

        Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Get, $"/classes/{id}/results", s1.Key)).Status);   // a student does not see the results of the class
        Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Get, $"/classes/{id}/export", s1.Key)).Status);

        var response = await fx.Client.SendAsync(new HttpRequestMessage(HttpMethod.Get, $"/api/v1/classes/{id}/export")
        {
            Headers = { { "Authorization", "Bearer " + teacher.Key }, { "X-Client-Version", "2.0.0" } },
        });
        var csv = await response.Content.ReadAsStringAsync();
        Assert.Equal("text/csv", response.Content.Headers.ContentType?.MediaType);
        Assert.Contains($"class-{code}.csv", response.Content.Headers.ContentDisposition?.ToString());
        var lines = csv.TrimEnd().Split("\r\n");
        Assert.Equal("name,runs,best_score,answers,correct_answers,accuracy_percent", lines[0]);
        Assert.Equal(3, lines.Length);
        Assert.Contains(lines, l => l == $"{s1.Name},2,{good.GetProperty("score").GetInt32()},10,5,50.0");
    }

    [FactIfDb]
    public async Task A_class_run_is_checked_for_membership_the_set_and_the_end_of_the_class()
    {
        await Release("python");
        var teacher = await NewPlayer("teacher"); var student = await NewPlayer(); var outsider = await NewPlayer();
        var made = await MakeClass(teacher);
        var id = IdOf(made);
        var ids = Ids(made.GetProperty("questionIds"));
        await Call(HttpMethod.Post, "/classes/join", student.Key, new { code = made.GetProperty("code").GetString() });
        async Task<string> Rejected(Player p, Dictionary<string, object?> run) { var b = await Post(p, run); Assert.Equal("rejected", b.GetProperty("status").GetString()); return b.GetProperty("rejectReason").GetString()!; }

        Assert.Equal("class_not_member", await Rejected(outsider, RunBody("class", Answers(ids), classId: id)));
        Assert.Equal("class_not_member", await Rejected(outsider, RunBody("class", Answers(ids), classId: Guid.NewGuid())));
        Assert.Equal("set_mismatch", await Rejected(student, RunBody("class", Answers(Enumerable.Range(0, 5).Select(i => RunFixture.Q(5, i))), classId: id)));
        Assert.Equal("set_mismatch", await Rejected(student, RunBody("class", Answers(ids.Take(4)), classId: id)));
        Assert.Equal("power_up_not_allowed", await Rejected(student, RunBody("class", ids.Select((q, i) => A(i + 1, q, RightAnswer(q), 5000, i == 0 ? "freeze" : null)), classId: id)));
        var (status, body) = await Call(HttpMethod.Post, "/runs", student.Key, RunBody("class", Answers(ids)));   // no classId
        Assert.Equal(HttpStatusCode.UnprocessableEntity, status);
        Assert.True(body.GetProperty("fields").TryGetProperty("classId", out _));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM runs WHERE class_id = @c AND verified", ("c", id)));   // nothing that was refused counts

        // the teacher closes the class: no new run counts, and nobody can join
        Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Post, $"/classes/{id}/close", student.Key)).Status);
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Post, $"/classes/{id}/close", teacher.Key)).Status);
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Post, $"/classes/{id}/close", teacher.Key)).Status);   // again: nothing changes
        Assert.Equal("class_closed", await Rejected(student, RunBody("class", Answers(ids), classId: id)));
        var (joined, closed) = await Call(HttpMethod.Post, "/classes/join", outsider.Key, new { code = made.GetProperty("code").GetString() });
        Assert.Equal((HttpStatusCode.Gone, "class_closed"), (joined, closed.GetProperty("code").GetString()));
        Assert.True((await Call(HttpMethod.Get, $"/classes/{id}", student.Key)).Body.GetProperty("closed").GetBoolean());

        // the deadline: a class past its deadline is closed in the same way
        var late = await MakeClass(teacher);
        var lateId = IdOf(late);
        await Call(HttpMethod.Post, "/classes/join", student.Key, new { code = late.GetProperty("code").GetString() });
        await Run("UPDATE classes SET deadline = now() - interval '1 minute' WHERE id = @id", ("id", lateId));
        Assert.Equal("class_closed", await Rejected(student, RunBody("class", Answers(Ids(late.GetProperty("questionIds"))), classId: lateId)));
    }

    [FactIfDb]
    public async Task A_student_who_leaves_disappears_from_the_list_and_the_earlier_runs_stay_without_the_class()
    {
        await Release("python");
        var teacher = await NewPlayer("teacher"); var student = await NewPlayer();
        var made = await MakeClass(teacher);
        var id = IdOf(made);
        await Call(HttpMethod.Post, "/classes/join", student.Key, new { code = made.GetProperty("code").GetString() });
        var run = await Post(student, RunBody("class", Answers(Ids(made.GetProperty("questionIds"))), classId: id));
        var runId = IdOf(run);

        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, $"/classes/{id}/members/me", student.Key)).Status);
        Assert.Equal(0, (await Call(HttpMethod.Get, $"/classes/{id}/results", teacher.Key)).Body.GetProperty("students").GetArrayLength());
        Assert.Equal(0, (await Call(HttpMethod.Get, "/classes", student.Key)).Body.GetArrayLength());
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM runs WHERE id = @id AND class_id IS NOT NULL", ("id", runId)));
        Assert.Equal("verified", (await Call(HttpMethod.Get, $"/runs/{runId}", student.Key)).Body.GetProperty("status").GetString());   // the run stays
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Delete, $"/classes/{Guid.NewGuid()}/members/me", student.Key)).Status);
    }

    [FactIfDb]
    public async Task Wrong_class_codes_are_limited()
    {
        var p = await NewPlayer();
        for (var i = 0; i < 10; i++) Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/classes/join", p.Key, new { code = "ZZZZZ" + i })).Status);
        var (status, body) = await Call(HttpMethod.Post, "/classes/join", p.Key, new { code = "ZZZZZZ" });
        Assert.Equal((HttpStatusCode.TooManyRequests, "rate_limited"), (status, body.GetProperty("code").GetString()));
    }

    // ---------------------------------------------------------------------------------------------------------------- administration
    [FactIfDb]
    public async Task The_admin_calls_need_the_role_admin()
    {
        var player = await NewPlayer(); var teacher = await NewPlayer("teacher");
        foreach (var who in new[] { player, teacher })
        {
            Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Post, "/admin/teacher-codes", who.Key)).Status);
            Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Post, $"/admin/players/{player.FriendCode}/ban", who.Key)).Status);
            Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Get, "/admin/runs", who.Key)).Status);
            Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Put, "/admin/questions/1/active", who.Key, new { active = false })).Status);
        }
    }

    [FactIfDb]
    public async Task A_teacher_code_made_by_an_administrator_lasts_14_days_and_makes_a_teacher_once()
    {
        await Release("python");
        var admin = await NewPlayer("admin"); var player = await NewPlayer(); var other = await NewPlayer();
        var (status, made) = await Call(HttpMethod.Post, "/admin/teacher-codes", admin.Key);
        Assert.Equal(HttpStatusCode.Created, status);
        var code = made.GetProperty("code").GetString()!;
        Assert.Matches("^[A-Z0-9]{12}$", code);
        var days = (DateTimeOffset.Parse(made.GetProperty("expiresAt").GetString()!) - DateTimeOffset.UtcNow).TotalDays;
        Assert.InRange(days, 13.9, 14.1);

        Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Post, "/classes", player.Key, new { name = "Mine", language = "python", regionFrom = 1, regionTo = 2 })).Status);
        var (s2, me) = await Call(HttpMethod.Post, "/me/teacher", player.Key, new { code });
        Assert.Equal((HttpStatusCode.OK, "teacher"), (s2, me.GetProperty("role").GetString()));
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/me/teacher", other.Key, new { code })).Status);   // a code is used once
        Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/classes", player.Key, new { name = "Mine", language = "python", regionFrom = 1, regionTo = 2 })).Status);
    }

    [FactIfDb]
    public async Task A_banned_player_is_refused_and_a_ban_can_be_lifted()
    {
        var admin = await NewPlayer("admin"); var player = await NewPlayer(); var other = await NewPlayer("admin");
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Post, $"/admin/players/{player.FriendCode}/ban", admin.Key)).Status);
        var (status, body) = await Call(HttpMethod.Get, "/me", player.Key);
        Assert.Equal((HttpStatusCode.Forbidden, "player_banned"), (status, body.GetProperty("code").GetString()));
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Post, $"/admin/players/{player.FriendCode}/ban", admin.Key)).Status);   // again: nothing changes
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, $"/admin/players/{player.FriendCode}/ban", admin.Key)).Status);
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", player.Key)).Status);

        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/admin/players/ZZZZZZZZ/ban", admin.Key)).Status);
        var (s2, refused) = await Call(HttpMethod.Post, $"/admin/players/{other.FriendCode}/ban", admin.Key);
        Assert.Equal((HttpStatusCode.Conflict, "cannot_ban_admin"), (s2, refused.GetProperty("code").GetString()));
    }

    [FactIfDb]
    public async Task A_banned_player_is_not_in_the_friend_lists_of_others()
    {
        var admin = await NewPlayer("admin"); var a = await NewPlayer(); var b = await NewPlayer();
        await Befriend(a, b);
        await Call(HttpMethod.Post, $"/admin/players/{b.FriendCode}/ban", admin.Key);
        Assert.Equal(0, (await Call(HttpMethod.Get, "/friends", a.Key)).Body.GetProperty("friends").GetArrayLength());
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/friends", a.Key, new { friendCode = b.FriendCode })).Status);
    }

    [FactIfDb]
    public async Task A_question_switched_off_stays_off_after_the_importer_runs_again()
    {
        var admin = await NewPlayer("admin");
        var sourceId = ShippedCorrect.Value.Keys.Min();
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Put, $"/admin/questions/{sourceId}/active?language=python", admin.Key, new { })).Status);   // no value
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Put, "/admin/questions/99999999/active", admin.Key, new { active = false })).Status);
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Put, "/admin/questions/99999999/active?language=python", admin.Key, new { active = false })).Status);

        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Put, $"/admin/questions/{sourceId}/active?language=python", admin.Key, new { active = false })).Status);
        const string where = "WHERE source_id = @s AND language_id = (SELECT id FROM languages WHERE code = 'python')";
        Assert.Equal((false, true), (await Scalar<bool>($"SELECT active FROM questions {where}", ("s", sourceId)), await Scalar<bool>($"SELECT admin_off FROM questions {where}", ("s", sourceId))));

        // the server imports its question files when it starts: the question must not come back
        var package = QuestionFileReader.ReadFolder(ContentFixture.ContentFolder);
        await TestRetry.Async(() => new ContentImporter(fx.Data!).ImportAsync(package, new ContentManifest { ContentVersion = 1 }));
        Assert.False(await Scalar<bool>($"SELECT active FROM questions {where}", ("s", sourceId)));

        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Put, $"/admin/questions/{sourceId}/active?language=python", admin.Key, new { active = true })).Status);
        Assert.Equal((true, false), (await Scalar<bool>($"SELECT active FROM questions {where}", ("s", sourceId)), await Scalar<bool>($"SELECT admin_off FROM questions {where}", ("s", sourceId))));
    }

    [FactIfDb]
    public async Task Rejected_and_flagged_runs_are_listed_for_review()
    {
        var admin = await NewPlayer("admin"); var p = await NewPlayer();
        var rejected = await Post(p, new Dictionary<string, object?>   // Time Attack is locked for a new player
        {
            ["id"] = Guid.NewGuid(), ["mode"] = "time_attack", ["language"] = "python", ["band"] = 1, ["result"] = "finished", ["clientVersion"] = "2.0.0", ["startedAt"] = Start,
            ["finishedAt"] = Start.AddSeconds(200), ["answers"] = Answers(Enumerable.Range(0, 3).Select(i => RunFixture.Q(1, i))),
        });
        Assert.Equal("mode_locked", rejected.GetProperty("rejectReason").GetString());
        var (_, list) = await Call(HttpMethod.Get, "/admin/runs?kind=rejected", admin.Key);
        var line = list.EnumerateArray().Single(r => r.GetProperty("id").GetString() == rejected.GetProperty("id").GetString());
        Assert.Equal(("mode_locked", p.FriendCode, "rejected", "time_attack"), (line.GetProperty("rejectReason").GetString(), line.GetProperty("friendCode").GetString(), line.GetProperty("status").GetString(), line.GetProperty("mode").GetString()));

        await Run("UPDATE runs SET flag = 'many_runs' WHERE id = @id", ("id", IdOf(rejected)));
        var (_, flagged) = await Call(HttpMethod.Get, "/admin/runs", admin.Key);   // flagged is the default
        Assert.Equal("many_runs", flagged.EnumerateArray().Single(r => r.GetProperty("id").GetString() == rejected.GetProperty("id").GetString()).GetProperty("flag").GetString());
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/admin/runs?kind=everything", admin.Key)).Status);
    }
}
