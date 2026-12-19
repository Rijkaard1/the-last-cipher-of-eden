using System.IO.Compression;
using System.Net;
using System.Net.Http.Json;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Eden.Server.Data;

namespace Eden.Server.Tests;

/// <summary>Step S7: the backup without pg_dump (<see cref="DatabaseBackup"/>), against a real PostgreSQL.</summary>
[Collection("database")]
public sealed class BackupTests(RunFixture fx) : IClassFixture<RunFixture>
{
    private static string NewKey() => Convert.ToBase64String(RandomNumberGenerator.GetBytes(32)).TrimEnd('=').Replace('+', '-').Replace('/', '_');
    private static readonly DateTimeOffset Start = DateTimeOffset.UtcNow.AddMinutes(-30).ToOffset(TimeSpan.FromHours(7));

    private async Task<(HttpStatusCode Status, JsonElement Body)> Call(HttpMethod method, string path, string key, object? body = null)
    {
        var request = new HttpRequestMessage(method, "/api/v1" + path);
        request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + key);
        request.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        if (body is not null) request.Content = JsonContent.Create(body);
        var response = await fx.Client.SendAsync(request);
        var text = await response.Content.ReadAsStringAsync();
        return (response.StatusCode, text.Length > 0 && text[0] is '{' or '[' ? JsonDocument.Parse(text).RootElement.Clone() : default);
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

    /// <summary>The number of rows and a checksum of the text of the rows, for each table: two databases with the same fingerprint hold the same data.</summary>
    private async Task<Dictionary<string, string>> Fingerprint()
    {
        var result = new Dictionary<string, string>();
        await using var conn = await fx.Data!.OpenConnectionAsync();
        var tables = new List<string>();
        await using (var cmd = new Npgsql.NpgsqlCommand("SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename <> 'schema_migrations' ORDER BY tablename", conn))
        await using (var reader = await cmd.ExecuteReaderAsync())
            while (await reader.ReadAsync()) tables.Add(reader.GetString(0));
        foreach (var table in tables)
        {
            await using var cmd = new Npgsql.NpgsqlCommand($"SELECT count(*) || ':' || coalesce(md5(string_agg(t::text, '|' ORDER BY t::text)), '') FROM \"{table}\" t", conn);
            result[table] = (string)(await cmd.ExecuteScalarAsync())!;
        }
        return result;
    }

    [FactIfRealPostgres]
    public async Task A_backup_can_be_restored_and_gives_back_every_table_exactly()
    {
        await Run("UPDATE languages SET is_released = true WHERE code = 'python'");
        // data of many kinds: players, keys, friends, a teacher with a class whose name has a comma, quotes, a new line and letters outside ASCII, a run with answers, an empty text
        var teacherKey = NewKey(); var studentKey = NewKey();
        var (_, teacher) = await Call(HttpMethod.Post, "/me", teacherKey, new { name = "Backup_T" + Guid.NewGuid().ToString("N")[..6] });
        var (_, student) = await Call(HttpMethod.Post, "/me", studentKey, new { name = "Backup_S" + Guid.NewGuid().ToString("N")[..6] });
        await Run("UPDATE players SET role = 'teacher' WHERE id = @p", ("p", Guid.Parse(teacher.GetProperty("id").GetString()!)));
        await Call(HttpMethod.Post, "/friends", teacherKey, new { friendCode = student.GetProperty("friendCode").GetString() });
        var strange = "Class \"A\", 1;\nline two\t\u00e9\u0e44\u0e17\u0e22 '--";
        var (made, cls) = await Call(HttpMethod.Post, "/classes", teacherKey, new { name = strange, language = "python", regionFrom = 1, regionTo = 2, questionCount = 5 });
        Assert.True(made == HttpStatusCode.Created, "class: " + cls);
        await Call(HttpMethod.Post, "/classes/join", studentKey, new { code = cls.GetProperty("code").GetString() });
        var (ran, ranBody) = await Call(HttpMethod.Post, "/runs", studentKey, new Dictionary<string, object?>
        {
            ["id"] = Guid.NewGuid(), ["mode"] = "practice", ["language"] = "python", ["regionId"] = 1, ["result"] = "finished", ["clientVersion"] = "2.0.0", ["startedAt"] = Start,
            ["finishedAt"] = Start.AddSeconds(60), ["answers"] = new[] { new { seq = 1, questionId = RunFixture.Q(1, 0), given = 1, timeMs = 5000, usedHint = false } },
        });
        Assert.True(ran == HttpStatusCode.Created, "run: " + ranBody);
        await Run("INSERT INTO saves (player_id, language_id, region_id, bugs, state) SELECT id, 1, 1, 2, '{\"map\":[1,2,3],\"note\":\"a, \\\"b\\\"\"}'::jsonb FROM players WHERE name LIKE 'Backup_S%' LIMIT 1");

        var before = await Fingerprint();
        Assert.True(before.Count >= 25);
        using var file = new MemoryStream();
        var manifest = await DatabaseBackup.BackupAsync(fx.Data!, file);
        Assert.Equal(before.Count, manifest.Tables.Count);
        Assert.Contains("005_question_tags", manifest.Migrations);
        Assert.Contains("006_scorpion_programs", manifest.Migrations);
        Assert.Equal(manifest.Tables.Where(t => t.Name == "players").Single().Rows, long.Parse(before["players"].Split(':')[0]));

        // the file holds hashes only: no key of a player is in it
        file.Position = 0;
        using (var zip = new ZipArchive(file, ZipArchiveMode.Read, leaveOpen: true))
            foreach (var entry in zip.Entries)
            {
                using var reader = new StreamReader(entry.Open());
                var text = reader.ReadToEnd();
                Assert.DoesNotContain(teacherKey, text);
                Assert.DoesNotContain(studentKey, text);
            }

        // damage the database: remove people, change a class, add a row
        await Run("DELETE FROM players WHERE name LIKE 'Backup_%'");
        await Run("UPDATE classes SET name = 'changed'");
        await Run("UPDATE players SET coins = coins + 1");
        Assert.NotEqual(before["players"], (await Fingerprint())["players"]);

        file.Position = 0;
        var restored = await DatabaseBackup.RestoreAsync(fx.Data!, file);
        Assert.Equal(manifest.Tables.Count, restored.Tables.Count);
        var after = await Fingerprint();
        foreach (var (table, fingerprint) in before) Assert.True(fingerprint == after[table], $"{table} differs: {fingerprint} and {after[table]}");

        // the strange text came back exactly, and a player of the backup can play again with the same key
        var (_, classes) = await Call(HttpMethod.Get, "/classes", teacherKey);
        Assert.Equal(strange, classes[0].GetProperty("name").GetString());
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", studentKey)).Status);

        // the numbers that the database gives go on after the highest: a new Daily Challenge or question does not clash with the restored ones
        await Run("INSERT INTO daily_challenges (challenge_date, language_id, seed, question_ids) VALUES ('2030-01-01', 1, 1, (SELECT array_agg(id) FROM (SELECT id FROM questions LIMIT 10) q))");
    }

    [FactIfRealPostgres]
    public async Task A_restore_that_fails_changes_nothing()
    {
        await Call(HttpMethod.Post, "/me", NewKey(), new { name = "Backup_F" + Guid.NewGuid().ToString("N")[..6] });
        using var file = new MemoryStream();
        await DatabaseBackup.BackupAsync(fx.Data!, file);

        // a backup with a table file missing
        var broken = new MemoryStream();
        file.Position = 0;
        using (var source = new ZipArchive(file, ZipArchiveMode.Read, leaveOpen: true))
        using (var target = new ZipArchive(broken, ZipArchiveMode.Create, leaveOpen: true))
            foreach (var entry in source.Entries.Where(e => e.FullName != "runs.csv"))
            {
                using var from = entry.Open();
                using var to = target.CreateEntry(entry.FullName).Open();
                from.CopyTo(to);
            }
        var before = await Fingerprint();
        broken.Position = 0;
        await Assert.ThrowsAsync<InvalidDataException>(() => DatabaseBackup.RestoreAsync(fx.Data!, broken));
        Assert.Equal(before, await Fingerprint());   // the target was emptied inside the transaction, which was undone

        // a file that is not a backup
        var other = new MemoryStream();
        using (var zip = new ZipArchive(other, ZipArchiveMode.Create, leaveOpen: true)) zip.CreateEntry("hello.txt");
        other.Position = 0;
        await Assert.ThrowsAsync<InvalidDataException>(() => DatabaseBackup.RestoreAsync(fx.Data!, other));
        Assert.Equal(before, await Fingerprint());
    }

    [FactIfRealPostgres]
    public async Task A_backup_is_read_in_one_snapshot_while_the_game_goes_on()
    {
        for (var i = 0; i < 3; i++) await Call(HttpMethod.Post, "/me", NewKey(), new { name = "Backup_C" + Guid.NewGuid().ToString("N")[..6] });
        using var file = new MemoryStream();
        var writes = Task.Run(async () =>
        {
            for (var i = 0; i < 15; i++) await Call(HttpMethod.Post, "/me", NewKey(), new { name = "Backup_W" + Guid.NewGuid().ToString("N")[..6] });
        });
        var manifest = await DatabaseBackup.BackupAsync(fx.Data!, file);
        await writes;
        // every player in the file has its key in the file (a player and its key are written together, so a half-written profile would show here)
        file.Position = 0;
        using var zip = new ZipArchive(file, ZipArchiveMode.Read);
        int Lines(string name) { using var r = new StreamReader(zip.GetEntry(name)!.Open()); return r.ReadToEnd().Split('\n', StringSplitOptions.RemoveEmptyEntries).Length - 1; }
        Assert.Equal(manifest.Tables.Single(t => t.Name == "players").Rows, Lines("players.csv"));
        string Text(string name) { using var r = new StreamReader(zip.GetEntry(name)!.Open()); return r.ReadToEnd(); }
        var keys = Text("player_keys.csv");
        var written = Text("players.csv").Split('\n').Where(l => l.Contains("Backup_W")).Select(l => l.Split(',')[0]).ToList();
        Assert.All(written, id => Assert.Contains(id, keys));   // a profile that is in the file has its key in the file
    }

    private static string PurgeScript()
    {
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir is not null; dir = dir.Parent)
            foreach (var candidate in new[] { Path.Combine(dir.FullName, "ops", "purge_old_runs.sql"), Path.Combine(dir.FullName, "Server", "ops", "purge_old_runs.sql") })
                if (File.Exists(candidate)) return File.ReadAllText(candidate);
        throw new FileNotFoundException("ops/purge_old_runs.sql was not found above the test folder.");
    }

    [FactIfRealPostgres]
    public async Task The_purge_script_removes_runs_older_than_two_years_and_keeps_the_statistics()
    {
        var key = NewKey();
        var (_, me) = await Call(HttpMethod.Post, "/me", key, new { name = "Backup_P" + Guid.NewGuid().ToString("N")[..6] });
        var player = Guid.Parse(me.GetProperty("id").GetString()!);
        var oldRun = Guid.NewGuid(); var newRun = Guid.NewGuid();
        foreach (var (id, age) in new[] { (oldRun, "3 years"), (newRun, "1 month") })
        {
            await Run($"""
                INSERT INTO runs (id, player_id, mode_id, language_id, region_id, started_at, result, client_version, verified, created_at)
                VALUES (@id, @p, (SELECT id FROM modes WHERE code = 'practice'), 1, 1, now() - interval '{age}', 'finished', '2.0.0', true, now() - interval '{age}')
                """, ("id", id), ("p", player));
            await Run("INSERT INTO run_answers (run_id, seq, question_id, given, is_correct, time_ms, points) SELECT @id, 1, id, '1'::jsonb, true, 5000, 100 FROM questions LIMIT 1", ("id", id));
        }
        await Run("INSERT INTO topic_stats (player_id, language_id, topic_id, answered, correct, total_time_ms) VALUES (@p, 1, 1, 2, 2, 10000)", ("p", player));
        await Run("INSERT INTO leaderboard_best (mode_id, language_id, band, player_id, score, run_id, achieved_at) VALUES ((SELECT id FROM modes WHERE code = 'time_attack'), 1, 1, @p, 500, @r, now() - interval '3 years')", ("p", player), ("r", oldRun));

        await Run(PurgeScript());

        async Task<long> Count(string sql, Guid arg) { await using var cmd = fx.Data!.CreateCommand(sql); cmd.Parameters.AddWithValue("a", arg); return (long)(await cmd.ExecuteScalarAsync())!; }
        Assert.Equal(0, await Count("SELECT count(*) FROM runs WHERE id = @a", oldRun));
        Assert.Equal(0, await Count("SELECT count(*) FROM run_answers WHERE run_id = @a", oldRun));
        Assert.Equal(0, await Count("SELECT count(*) FROM leaderboard_best WHERE run_id = @a", oldRun));   // the entry of the board goes with its run
        Assert.Equal(1, await Count("SELECT count(*) FROM runs WHERE id = @a", newRun));
        Assert.Equal(1, await Count("SELECT count(*) FROM run_answers WHERE run_id = @a", newRun));
        Assert.Equal(1, await Count("SELECT count(*) FROM topic_stats WHERE player_id = @a", player));      // the statistics stay
    }
}
