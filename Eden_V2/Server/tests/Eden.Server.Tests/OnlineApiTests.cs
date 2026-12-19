using System.Net;
using System.Net.Http.Json;
using System.Security.Cryptography;
using System.Text.Json;
using Eden.Server.Data.Content;
using Npgsql;

namespace Eden.Server.Tests;

/// <summary>Step S5: the shop, the leaderboards, the Daily Challenge and the achievements, against a real database (the fixture of the run tests: Python with synthetic questions).</summary>
[Collection("database")]
public sealed class OnlineApiTests(RunFixture fx) : IClassFixture<RunFixture>
{
    private static string NewKey() => Convert.ToBase64String(RandomNumberGenerator.GetBytes(32)).TrimEnd('=').Replace('+', '-').Replace('/', '_');
    // the game sends Bangkok time (+07:00), so the tests do too
    private static readonly DateTimeOffset Start = DateTimeOffset.UtcNow.AddMinutes(-30).ToOffset(TimeSpan.FromHours(7));

    private async Task<(HttpStatusCode Status, JsonElement Body)> Call(HttpMethod method, string path, string? key, object? body = null)
    {
        var request = new HttpRequestMessage(method, "/api/v1" + path);
        if (key is not null) request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + key);
        request.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        if (body is not null) request.Content = JsonContent.Create(body);
        var response = await fx.Client.SendAsync(request);
        var text = await response.Content.ReadAsStringAsync();
        return (response.StatusCode, text.Length > 0 ? JsonDocument.Parse(text).RootElement.Clone() : default);
    }

    private sealed record Player(string Key, Guid Id);

    private async Task<Player> NewPlayer()
    {
        var key = NewKey();
        var (status, me) = await Call(HttpMethod.Post, "/me", key, new { name = "P" + Guid.NewGuid().ToString("N")[..10] });
        Assert.Equal(HttpStatusCode.Created, status);
        return new Player(key, Guid.Parse(me.GetProperty("id").GetString()!));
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

    private Task Coins(Player p, int coins) => Run("UPDATE players SET coins = @c WHERE id = @p", ("c", coins), ("p", p.Id));
    private Task Release(string code) => Run("UPDATE languages SET is_released = true WHERE code = @c", ("c", code));
    private Task Unlock(Player p, params int[] regions) => regions.Aggregate(Task.CompletedTask, async (previous, region) =>
    {
        await previous;
        await Run("""
            INSERT INTO runs (id, player_id, mode_id, language_id, region_id, started_at, result, client_version, verified)
            VALUES (gen_random_uuid(), @p, (SELECT id FROM modes WHERE code = 'story'), (SELECT id FROM languages WHERE code = 'python'), @r, now() - interval '2 days', 'won', '2.0.0', true)
            """, ("p", p.Id), ("r", region));
    });

    private static object A(int seq, int qid, object? given, int ms, string? powerUp = null) => new { seq, questionId = qid, given, timeMs = ms, usedHint = false, powerUp };

    private static Dictionary<string, object?> RunBody(Guid id, string mode, int? region, string result, IEnumerable<object> answers, int band = 0, int? bugs = null, string? dailyDate = null, int durationSeconds = 600) => new()
    {
        ["id"] = id, ["mode"] = mode, ["language"] = "python", ["regionId"] = region, ["band"] = band, ["result"] = result, ["clientVersion"] = "2.0.0", ["contentVersion"] = 1,
        ["bugsAtEnd"] = bugs, ["dailyDate"] = dailyDate, ["startedAt"] = Start, ["finishedAt"] = Start.AddSeconds(durationSeconds), ["answers"] = answers,
    };

    private static IEnumerable<object> Right(int region, int count, int ms = 40000, int from = 0) => Enumerable.Range(0, count).Select(i => A(i + 1, RunFixture.Q(region, from + i), 1, ms));

    private async Task<JsonElement> Post(Player p, object run, HttpStatusCode expected = HttpStatusCode.Created)
    {
        var (status, body) = await Call(HttpMethod.Post, "/runs", p.Key, run);
        Assert.Equal(expected, status);
        return body;
    }

    private static string[] Codes(JsonElement list) => list.EnumerateArray().Select(a => a.GetProperty("code").GetString()!).ToArray();

    // ---------------------------------------------------------------------------------------------------------------- the shop
    [FactIfDb]
    public async Task The_shop_lists_what_is_for_sale_with_what_the_player_owns()
    {
        var p = await NewPlayer();
        var (status, items) = await Call(HttpMethod.Get, "/shop", p.Key);
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal(11, items.GetArrayLength());   // the Golden Cipher is not for sale
        var shield = items.EnumerateArray().Single(i => i.GetProperty("code").GetString() == "shield");
        Assert.Equal((60, 0, 3, "power_up"), (shield.GetProperty("price").GetInt32(), shield.GetProperty("owned").GetInt32(), shield.GetProperty("maxCarry").GetInt32(), shield.GetProperty("kind").GetString()));
        Assert.DoesNotContain("golden_cipher", items.EnumerateArray().Select(i => i.GetProperty("code").GetString()));
        Assert.Equal(JsonValueKind.Null, items.EnumerateArray().Single(i => i.GetProperty("code").GetString() == "explorer").GetProperty("maxCarry").ValueKind);
    }

    [FactIfDb]
    public async Task A_purchase_takes_the_price_from_the_table_and_the_same_purchase_twice_counts_once()
    {
        var p = await NewPlayer();
        await Coins(p, 100);
        var clientId = Guid.NewGuid();
        var (s1, b1) = await Call(HttpMethod.Post, "/shop/purchases", p.Key, new { clientId, itemCode = "shield" });
        Assert.Equal(HttpStatusCode.Created, s1);
        Assert.Equal((1, 40), (b1.GetProperty("quantity").GetInt32(), b1.GetProperty("coins").GetInt32()));

        var (s2, b2) = await Call(HttpMethod.Post, "/shop/purchases", p.Key, new { clientId, itemCode = "shield" });   // the answer of the first call was lost: the game asks again
        Assert.Equal(HttpStatusCode.OK, s2);
        Assert.Equal((1, 40), (b2.GetProperty("quantity").GetInt32(), b2.GetProperty("coins").GetInt32()));
        Assert.Equal(1, await Scalar<int>("SELECT count(*)::int FROM purchases WHERE player_id = @p", ("p", p.Id)));

        var (_, inventory) = await Call(HttpMethod.Get, "/me/inventory", p.Key);
        Assert.Equal(("shield", 1), (inventory[0].GetProperty("itemCode").GetString(), inventory[0].GetProperty("quantity").GetInt32()));
        var (_, shop) = await Call(HttpMethod.Get, "/shop", p.Key);
        Assert.Equal(1, shop.EnumerateArray().Single(i => i.GetProperty("code").GetString() == "shield").GetProperty("owned").GetInt32());

        // another player cannot use the same id
        var other = await NewPlayer();
        await Coins(other, 100);
        var (s3, b3) = await Call(HttpMethod.Post, "/shop/purchases", other.Key, new { clientId, itemCode = "shield" });
        Assert.Equal(HttpStatusCode.Conflict, s3);
        Assert.Equal("purchase_id_taken", b3.GetProperty("code").GetString());
    }

    [FactIfDb]
    public async Task The_shop_refuses_what_the_rules_do_not_allow()
    {
        var p = await NewPlayer();
        async Task<string> Code(string item) { var (_, b) = await Call(HttpMethod.Post, "/shop/purchases", p.Key, new { clientId = Guid.NewGuid(), itemCode = item }); return b.GetProperty("code").GetString()!; }

        Assert.Equal("insufficient_coins", await Code("shield"));         // no coins
        Assert.Equal("not_for_sale", await Code("golden_cipher"));
        Assert.Equal("not_found", await Code("unicorn"));
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/shop/purchases", p.Key, new { itemCode = "shield" })).Status);   // no clientId

        await Coins(p, 1000);
        for (var i = 0; i < 3; i++) Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/shop/purchases", p.Key, new { clientId = Guid.NewGuid(), itemCode = "shield" })).Status);
        Assert.Equal("carry_limit", await Code("shield"));                // 3 of a power-up at most
        Assert.Equal(1000 - 180, await Scalar<int>("SELECT coins FROM players WHERE id = @p", ("p", p.Id)));   // a refused purchase costs nothing

        Assert.Equal(HttpStatusCode.Created, (await Call(HttpMethod.Post, "/shop/purchases", p.Key, new { clientId = Guid.NewGuid(), itemCode = "explorer" })).Status);
        Assert.Equal("already_owned", await Code("explorer"));            // a costume only once
    }

    [FactIfDb]
    public async Task A_costume_can_be_worn_only_when_it_is_owned()
    {
        var p = await NewPlayer();
        var (s1, b1) = await Call(HttpMethod.Put, "/me/profile", p.Key, new { costumeCode = "explorer" });
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s1);
        Assert.Equal("not_owned", b1.GetProperty("code").GetString());
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Put, "/me/profile", p.Key, new { costumeCode = "shield" })).Status);   // a power-up is not a costume

        await Coins(p, 300);
        await Call(HttpMethod.Post, "/shop/purchases", p.Key, new { clientId = Guid.NewGuid(), itemCode = "explorer" });
        var (s2, b2) = await Call(HttpMethod.Put, "/me/profile", p.Key, new { costumeCode = "explorer" });
        Assert.Equal(HttpStatusCode.OK, s2);
        Assert.Equal("explorer", b2.GetProperty("costumeCode").GetString());
        var (_, none) = await Call(HttpMethod.Put, "/me/profile", p.Key, new { costumeCode = (string?)null });
        Assert.Equal(JsonValueKind.Null, none.GetProperty("costumeCode").ValueKind);
    }

    [FactIfDb]
    public async Task Spending_2000_coins_earns_Big_Spender_and_the_shop_tells_the_game()
    {
        var p = await NewPlayer();
        await Coins(p, 5000);
        JsonElement last = default;
        foreach (var costume in new[] { "explorer", "hoodie_hacker", "knight", "wizard", "astronaut" })   // 300 + 400 + 600 + 600 + 800 = 2700
            (_, last) = await Call(HttpMethod.Post, "/shop/purchases", p.Key, new { clientId = Guid.NewGuid(), itemCode = costume });
        Assert.Equal(new[] { "big_spender" }, Codes(last.GetProperty("newAchievements")));
        Assert.Equal(5000 - 2700 + 40, last.GetProperty("coins").GetInt32());   // the reward of 40 coins is added
        Assert.Equal(2700, await Scalar<long>("SELECT value FROM player_counters WHERE player_id = @p AND counter = 'coins_spent'", ("p", p.Id)));

        var (_, list) = await Call(HttpMethod.Get, "/me/achievements", p.Key);
        var collector = list.EnumerateArray().Single(a => a.GetProperty("code").GetString() == "collector");
        Assert.Equal((5, 6), (collector.GetProperty("progress").GetInt32(), collector.GetProperty("target").GetInt32()));   // the Golden Cipher cannot be bought
        Assert.Equal(JsonValueKind.Null, collector.GetProperty("earnedAt").ValueKind);
    }

    // ---------------------------------------------------------------------------------------------------------------- achievements
    [FactIfDb]
    public async Task A_run_earns_achievements_once_and_pays_their_coins()
    {
        var p = await NewPlayer();
        var prologue = () => RunBody(Guid.NewGuid(), "story", 0, "won", Right(0, 5, 15000), bugs: 0, durationSeconds: 200);
        var first = await Post(p, prologue());
        Assert.Equal(new[] { "first_steps" }, Codes(first.GetProperty("newAchievements")));
        Assert.Equal(15 + 20, first.GetProperty("player").GetProperty("coins").GetInt32());   // 15 coins of the answers, 20 of the achievement
        var second = await Post(p, prologue());
        Assert.Equal(0, second.GetProperty("newAchievements").GetArrayLength());              // not given twice
        Assert.Equal(15 + 20 + 15, second.GetProperty("player").GetProperty("coins").GetInt32());

        var (_, list) = await Call(HttpMethod.Get, "/me/achievements", p.Key);
        Assert.Equal(30, list.GetArrayLength());
        var firstSteps = list.EnumerateArray().Single(a => a.GetProperty("code").GetString() == "first_steps");
        Assert.Equal("story", firstSteps.GetProperty("group").GetString());
        Assert.Equal(20, firstSteps.GetProperty("coinReward").GetInt32());
        Assert.EndsWith("+07:00", firstSteps.GetProperty("earnedAt").GetString());
        Assert.Equal(1, list.EnumerateArray().Count(a => a.GetProperty("earnedAt").ValueKind != JsonValueKind.Null));
    }

    [FactIfDb]
    public async Task A_clean_region_earns_the_skill_achievements()
    {
        var p = await NewPlayer();
        var result = await Post(p, RunBody(Guid.NewGuid(), "story", 1, "won", Right(1, 24), bugs: 0, durationSeconds: 1000));
        var earned = Codes(result.GetProperty("newAchievements")).Order().ToArray();
        Assert.Equal(new[] { "flawless_region", "garden_keeper", "perfect_stage", "streak_10" }, earned);   // 24 in a row: Streak 10 but not Streak 25
        Assert.Equal(228, result.GetProperty("coinsEarned").GetInt32());                                   // the run itself; the achievements are paid on top
        Assert.Equal(228 + 100 + 50 + 30 + 30, result.GetProperty("player").GetProperty("coins").GetInt32());
    }

    [FactIfDb]
    public async Task The_counters_grow_with_the_runs_and_show_the_progress()
    {
        var p = await NewPlayer();
        // 2 wrong answers and then 3 correct in a row: one Bug leaves the cage; the 3 answers at 2 s are fast
        var answers = new object[] { A(1, RunFixture.Q(1, 0), 0, 5000), A(2, RunFixture.Q(1, 1), 1, 2000), A(3, RunFixture.Q(1, 2), 1, 2000), A(4, RunFixture.Q(1, 3), 1, 2000) };
        await Post(p, RunBody(Guid.NewGuid(), "story", 1, "abandoned", answers, bugs: 0, durationSeconds: 60));
        Assert.Equal(1, await Scalar<long>("SELECT value FROM player_counters WHERE player_id = @p AND counter = 'bugs_driven_out'", ("p", p.Id)));
        Assert.Equal(3, await Scalar<long>("SELECT value FROM player_counters WHERE player_id = @p AND counter = 'fast_correct_answers'", ("p", p.Id)));

        var (_, list) = await Call(HttpMethod.Get, "/me/achievements", p.Key);
        var hunter = list.EnumerateArray().Single(a => a.GetProperty("code").GetString() == "bug_hunter");
        Assert.Equal((1, 50), (hunter.GetProperty("progress").GetInt32(), hunter.GetProperty("target").GetInt32()));
        var lightning = list.EnumerateArray().Single(a => a.GetProperty("code").GetString() == "lightning");
        Assert.Equal((3, 10), (lightning.GetProperty("progress").GetInt32(), lightning.GetProperty("target").GetInt32()));
    }

    // ---------------------------------------------------------------------------------------------------------------- leaderboards
    [FactIfDb]
    public async Task A_board_shows_the_best_scores_with_the_position_of_the_player_and_hides_the_banned()
    {
        await Release("python");
        var a = await NewPlayer(); var b = await NewPlayer(); var c = await NewPlayer();
        foreach (var p in new[] { a, b, c }) await Unlock(p, 2, 5);
        await Post(a, RunBody(Guid.NewGuid(), "time_attack", 0, "finished", Right(1, 5), band: 1, durationSeconds: 205));                 // 650 points
        await Post(b, RunBody(Guid.NewGuid(), "time_attack", 0, "finished", Right(1, 9, 20000), band: 1, durationSeconds: 190));          // more points
        await Post(c, RunBody(Guid.NewGuid(), "time_attack", 0, "finished", Right(1, 5, 40000, 10), band: 1, durationSeconds: 210));      // 650 points, later than a

        var (status, board) = await Call(HttpMethod.Get, "/leaderboards/time_attack/python?band=1", a.Key);
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal((1, "python", "all", "time_attack"), (board.GetProperty("band").GetInt32(), board.GetProperty("language").GetString(), board.GetProperty("scope").GetString(), board.GetProperty("mode").GetString()));
        var entries = board.GetProperty("entries").EnumerateArray().ToList();
        Assert.Equal(3, entries.Count);
        Assert.Equal(new[] { 1, 2, 3 }, entries.Select(e => e.GetProperty("position").GetInt32()).ToArray());
        Assert.True(entries[0].GetProperty("score").GetInt32() > 650);
        Assert.Equal(new[] { 650, 650 }, entries.Skip(1).Select(e => e.GetProperty("score").GetInt32()).ToArray());
        Assert.Equal(2, board.GetProperty("me").GetProperty("position").GetInt32());                   // a reached 650 before c
        Assert.Equal(650, board.GetProperty("me").GetProperty("score").GetInt32());

        // no key: the same board, without a position
        var (s2, anonymous) = await Call(HttpMethod.Get, "/leaderboards/time_attack/python?band=1", null);
        Assert.Equal(HttpStatusCode.OK, s2);
        Assert.Equal(JsonValueKind.Null, anonymous.GetProperty("me").ValueKind);

        // a banned player disappears (the board is read again after the 30 seconds of memory; a new band of the board is not in memory)
        await Run("UPDATE players SET banned_at = now() WHERE id = @p", ("p", b.Id));
        var (_, other) = await Call(HttpMethod.Get, "/leaderboards/time_attack/python?band=1&scope=today", a.Key);
        Assert.Equal(2, other.GetProperty("entries").GetArrayLength());
        Assert.Equal(1, other.GetProperty("me").GetProperty("position").GetInt32());
    }

    [FactIfDb]
    public async Task The_boards_of_today_and_this_week_follow_the_Bangkok_clock()
    {
        await Release("python");
        var p = await NewPlayer();
        await Unlock(p, 2);
        var recent = Guid.NewGuid();
        var old = Guid.NewGuid();
        await Post(p, RunBody(recent, "time_attack", 0, "finished", Right(3, 6, 32000), band: 2, durationSeconds: 200));   // band 2: the regions 3 and 4 (6 x 32 s use up the clock)
        await Post(p, RunBody(old, "time_attack", 0, "finished", Right(5, 8, 25000), band: 3, durationSeconds: 205));   // band 3: the regions 5 and 6
        await Run("UPDATE runs SET finished_at = now() WHERE id = @id", ("id", recent));
        await Run("UPDATE runs SET started_at = now() - interval '10 days', finished_at = now() - interval '10 days' WHERE id = @id", ("id", old));   // ten days ago

        // (the top of a board is kept for 30 seconds, so each check reads a board that was not read before)
        foreach (var scope in new[] { "today", "week" })
        {
            var (_, fresh) = await Call(HttpMethod.Get, $"/leaderboards/time_attack/python?band=2&scope={scope}", p.Key);
            Assert.Equal(1, fresh.GetProperty("me").GetProperty("position").GetInt32());      // today's run is in the board of today and of this week
            var (_, stale) = await Call(HttpMethod.Get, $"/leaderboards/time_attack/python?band=3&scope={scope}", p.Key);
            Assert.Equal(JsonValueKind.Null, stale.GetProperty("me").ValueKind);                // the run of ten days ago is in neither
            Assert.Equal(0, stale.GetProperty("entries").GetArrayLength());
        }
        var (_, all) = await Call(HttpMethod.Get, "/leaderboards/time_attack/python?band=3", p.Key);
        Assert.NotEqual(JsonValueKind.Null, all.GetProperty("me").ValueKind);                   // the best of all time stays
    }

    [FactIfDb]
    public async Task The_board_of_friends_has_the_accepted_friends_and_the_player()
    {
        await Release("python");
        var a = await NewPlayer(); var b = await NewPlayer(); var c = await NewPlayer();
        foreach (var p in new[] { a, b, c }) { await Unlock(p, 2); await Post(p, RunBody(Guid.NewGuid(), "time_attack", 0, "finished", Right(1, 5), band: 1, durationSeconds: 205)); }
        await Run("INSERT INTO friend_links (player_id, friend_id, status) VALUES (@a, @b, 'accepted'), (@b, @a, 'accepted'), (@a, @c, 'pending')", ("a", a.Id), ("b", b.Id), ("c", c.Id));

        var (_, friends) = await Call(HttpMethod.Get, "/leaderboards/time_attack/python?band=1&scope=friends", a.Key);
        Assert.Equal(2, friends.GetProperty("entries").GetArrayLength());   // a and b, not c (a request is not a friend)
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Get, "/leaderboards/time_attack/python?band=1&scope=friends", null)).Status);
    }

    [FactIfDb]
    public async Task The_board_of_survival_shows_the_points_and_the_number_of_answers()
    {
        await Release("python");
        var p = await NewPlayer();
        await Unlock(p, 5);
        var wrong = Enumerable.Range(0, 5).Select(i => A(i + 1, RunFixture.Q(1, i), 0, 5000));
        await Post(p, RunBody(Guid.NewGuid(), "survival", null, "finished", wrong, bugs: 5, durationSeconds: 60));
        var (_, board) = await Call(HttpMethod.Get, "/leaderboards/survival/python", p.Key);
        var mine = board.GetProperty("entries").EnumerateArray().Single(e => e.GetProperty("answers").GetInt32() == 5);
        Assert.Equal(0, mine.GetProperty("score").GetInt32());
        Assert.Equal(5, board.GetProperty("me").GetProperty("answers").GetInt32());
    }

    [FactIfDb]
    public async Task A_board_refuses_a_bad_request_and_a_language_that_is_not_released()
    {
        await Release("python");
        var p = await NewPlayer();
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/leaderboards/time_attack/python", p.Key)).Status);              // no band
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/leaderboards/time_attack/python?band=4", p.Key)).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/leaderboards/survival/python?band=2", p.Key)).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/leaderboards/chess/python", p.Key)).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/leaderboards/survival/python?scope=forever", p.Key)).Status);
        var (status, body) = await Call(HttpMethod.Get, "/leaderboards/survival/php", p.Key);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, status);
        Assert.Equal("language_not_released", body.GetProperty("code").GetString());
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Get, "/leaderboards/survival/cobol", p.Key)).Status);
    }

    // ---------------------------------------------------------------------------------------------------------------- the Daily Challenge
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

    /// <summary>The questions of the Daily Challenge answered rightly (the synthetic questions have the right answer 1, the shipped ones are read from the files).</summary>
    private static IEnumerable<object> DailyAnswers(IEnumerable<int> ids, int ms = 5000, bool right = true) =>
        ids.Select((id, i) => A(i + 1, id, id >= 1000 ? (right ? 1 : 0) : ShippedGiven(id, right), ms));

    private static string Today() => DateTimeOffset.UtcNow.ToOffset(TimeSpan.FromHours(7)).ToString("yyyy-MM-dd");

    [FactIfDb]
    public async Task Everybody_gets_the_same_ten_questions_of_the_day()
    {
        await Release("python");
        var a = await NewPlayer(); var b = await NewPlayer();
        var (s1, first) = await Call(HttpMethod.Get, "/daily/python", a.Key);
        Assert.Equal(HttpStatusCode.OK, s1);
        var ids = first.GetProperty("questionIds").EnumerateArray().Select(x => x.GetInt32()).ToArray();
        Assert.Equal(10, ids.Length);
        Assert.Equal(10, ids.Distinct().Count());
        Assert.Equal(Today(), first.GetProperty("date").GetString());
        Assert.False(first.GetProperty("alreadyPlayed").GetBoolean());
        Assert.Equal(0, first.GetProperty("streak").GetInt32());

        var (_, second) = await Call(HttpMethod.Get, "/daily/python", b.Key);
        Assert.Equal(ids, second.GetProperty("questionIds").EnumerateArray().Select(x => x.GetInt32()).ToArray());   // the same set for another player
        Assert.Equal(first.GetProperty("dailyId").GetInt32(), second.GetProperty("dailyId").GetInt32());
        Assert.Equal(1, await Scalar<int>("SELECT count(*)::int FROM daily_challenges WHERE challenge_date = @d::date", ("d", Today())));

        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/daily/php", a.Key)).Status);   // not released
    }

    [FactIfDb]
    public async Task A_Daily_run_pays_the_coins_of_the_day_once_and_goes_into_the_board()
    {
        await Release("python");
        var p = await NewPlayer();
        var (_, daily) = await Call(HttpMethod.Get, "/daily/python", p.Key);
        var ids = daily.GetProperty("questionIds").EnumerateArray().Select(x => x.GetInt32()).ToArray();

        var result = await Post(p, RunBody(Guid.NewGuid(), "daily", null, "finished", DailyAnswers(ids), dailyDate: Today(), durationSeconds: 120));
        Assert.Equal("verified", result.GetProperty("status").GetString());
        Assert.True(result.GetProperty("score").GetInt32() > 0);
        Assert.Equal(10 * 3 + 50, result.GetProperty("coinsEarned").GetInt32());   // 3 coins for each answer under half the time, and the 50 of the day (first day of a streak)
        Assert.Equal(1, await Scalar<int>("SELECT daily_streak::int FROM players WHERE id = @p", ("p", p.Id)));

        var (_, after) = await Call(HttpMethod.Get, "/daily/python", p.Key);
        Assert.True(after.GetProperty("alreadyPlayed").GetBoolean());
        Assert.Equal(result.GetProperty("score").GetInt32(), after.GetProperty("myScore").GetInt32());
        Assert.Equal(1, after.GetProperty("streak").GetInt32());

        // the second attempt of the day is refused and pays nothing
        var again = await Post(p, RunBody(Guid.NewGuid(), "daily", null, "finished", DailyAnswers(ids), dailyDate: Today(), durationSeconds: 120));
        Assert.Equal("rejected", again.GetProperty("status").GetString());
        Assert.Equal("daily_already_played", again.GetProperty("rejectReason").GetString());

        var (_, board) = await Call(HttpMethod.Get, "/daily/python/board", p.Key);
        Assert.Equal(result.GetProperty("score").GetInt32(), board.GetProperty("entries")[0].GetProperty("score").GetInt32());
        Assert.True(board.GetProperty("entries")[0].GetProperty("totalTimeMs").GetInt32() == 50000);
        Assert.Equal(1, board.GetProperty("me").GetProperty("position").GetInt32());
    }

    [FactIfDb]
    public async Task A_Daily_run_must_be_of_today_and_of_the_questions_of_the_challenge()
    {
        await Release("python");
        var p = await NewPlayer();
        var (_, daily) = await Call(HttpMethod.Get, "/daily/python", p.Key);
        var ids = daily.GetProperty("questionIds").EnumerateArray().Select(x => x.GetInt32()).ToArray();
        async Task<string> Rejected(Dictionary<string, object?> run) { var b = await Post(p, run); Assert.Equal("rejected", b.GetProperty("status").GetString()); return b.GetProperty("rejectReason").GetString()!; }

        Assert.Equal("daily_date_mismatch", await Rejected(RunBody(Guid.NewGuid(), "daily", null, "finished", DailyAnswers(ids), dailyDate: "2020-01-01")));
        var other = Enumerable.Range(0, 10).Select(i => RunFixture.Q(1, 20 + i)).Where(q => !ids.Contains(q)).ToArray();
        Assert.Equal("set_mismatch", await Rejected(RunBody(Guid.NewGuid(), "daily", null, "abandoned", DailyAnswers(other.Take(3)), dailyDate: Today())));
        Assert.Equal("power_up_not_allowed", await Rejected(RunBody(Guid.NewGuid(), "daily", null, "abandoned", new[] { A(1, ids[0], 1, 5000, "shield") }, dailyDate: Today())));
        Assert.Equal("replay_mismatch", await Rejected(RunBody(Guid.NewGuid(), "daily", null, "finished", DailyAnswers(ids.Take(4)), dailyDate: Today())));   // 4 answers are not a finished challenge
        var (status, body) = await Call(HttpMethod.Post, "/runs", p.Key, RunBody(Guid.NewGuid(), "daily", null, "finished", DailyAnswers(ids)));   // no date
        Assert.Equal(HttpStatusCode.UnprocessableEntity, status);
        Assert.True(body.GetProperty("fields").TryGetProperty("dailyDate", out _));
    }

    [FactIfDb]
    public async Task The_streak_counts_days_in_a_row_and_seven_of_them_earn_Daily_Seven()
    {
        await Release("python");
        var p = await NewPlayer();
        var (_, daily) = await Call(HttpMethod.Get, "/daily/python", p.Key);
        var ids = daily.GetProperty("questionIds").EnumerateArray().Select(x => x.GetInt32()).ToArray();

        // the player played yesterday and the 6 days before: today is the seventh day
        await Run("UPDATE players SET daily_streak = 6, last_daily_on = (now() AT TIME ZONE 'Asia/Bangkok')::date - 1 WHERE id = @p", ("p", p.Id));
        var (_, before) = await Call(HttpMethod.Get, "/daily/python", p.Key);
        Assert.Equal(6, before.GetProperty("streak").GetInt32());   // alive until the end of today

        var result = await Post(p, RunBody(Guid.NewGuid(), "daily", null, "finished", DailyAnswers(ids), dailyDate: Today(), durationSeconds: 120));
        Assert.Equal(10 * 3 + 50 + 60, result.GetProperty("coinsEarned").GetInt32());                     // 50 and 10 for each earlier day of the streak
        Assert.Contains("daily_seven", Codes(result.GetProperty("newAchievements")));
        Assert.Equal(7, await Scalar<int>("SELECT daily_streak::int FROM players WHERE id = @p", ("p", p.Id)));
    }

    [FactIfDb]
    public async Task A_missed_day_starts_the_streak_again()
    {
        await Release("python");
        var p = await NewPlayer();
        var (_, daily) = await Call(HttpMethod.Get, "/daily/python", p.Key);
        var ids = daily.GetProperty("questionIds").EnumerateArray().Select(x => x.GetInt32()).ToArray();
        await Run("UPDATE players SET daily_streak = 9, last_daily_on = (now() AT TIME ZONE 'Asia/Bangkok')::date - 3 WHERE id = @p", ("p", p.Id));
        var (_, dead) = await Call(HttpMethod.Get, "/daily/python", p.Key);
        Assert.Equal(0, dead.GetProperty("streak").GetInt32());
        var result = await Post(p, RunBody(Guid.NewGuid(), "daily", null, "finished", DailyAnswers(ids), dailyDate: Today(), durationSeconds: 120));
        Assert.Equal(10 * 3 + 50, result.GetProperty("coinsEarned").GetInt32());
        Assert.Equal(1, await Scalar<int>("SELECT daily_streak::int FROM players WHERE id = @p", ("p", p.Id)));
    }

    [FactIfDb]
    public async Task The_board_of_an_earlier_day_can_be_read_and_a_bad_date_is_refused()
    {
        await Release("python");
        var p = await NewPlayer();
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/daily/python/board?date=yesterday", p.Key)).Status);
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Get, "/daily/python/board?date=2020-01-01", p.Key)).Status);   // no challenge on that day
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Get, "/daily/python/board?date=2099-01-01", p.Key)).Status);   // not yet
        await Run("""
            INSERT INTO daily_challenges (challenge_date, language_id, seed, question_ids)
            SELECT '2026-01-02', l.id, 1, (SELECT array_agg(id) FROM (SELECT id FROM questions WHERE language_id = l.id LIMIT 10) q) FROM languages l WHERE l.code = 'python'
            ON CONFLICT DO NOTHING
            """);
        var (status, board) = await Call(HttpMethod.Get, "/daily/python/board?date=2026-01-02", p.Key);
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal(0, board.GetProperty("entries").GetArrayLength());
    }

    [FactIfDb]
    public async Task These_calls_need_a_key()
    {
        foreach (var path in new[] { "/shop", "/me/achievements", "/daily/python", "/daily/python/board" })
            Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Get, path, null)).Status);
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Post, "/shop/purchases", null, new { clientId = Guid.NewGuid(), itemCode = "shield" })).Status);
    }

    [FactIfDb]
    public async Task Sync_carries_purchases_and_a_refused_purchase_does_not_stop_the_next_line()
    {
        var p = await NewPlayer();
        await Coins(p, 70);
        var (_, body) = await Call(HttpMethod.Post, "/sync", p.Key, new
        {
            items = new object[]
            {
                new { outboxId = 1, kind = "purchase", payload = new { clientId = Guid.NewGuid(), itemCode = "shield" } },        // 60 coins: bought
                new { outboxId = 2, kind = "purchase", payload = new { clientId = Guid.NewGuid(), itemCode = "shield" } },        // 10 coins left: refused for good
                new { outboxId = 3, kind = "purchase", payload = new { clientId = Guid.NewGuid(), itemCode = "fifty_fifty" } },   // 30 coins: refused (10 left)
            },
        });
        var results = body.GetProperty("results").EnumerateArray().ToList();
        Assert.Equal(new[] { "done", "rejected", "rejected" }, results.Select(r => r.GetProperty("status").GetString()).ToArray());
        Assert.Equal("insufficient_coins", results[1].GetProperty("code").GetString());
        Assert.Equal(10, body.GetProperty("player").GetProperty("coins").GetInt32());
    }
}

