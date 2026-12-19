using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Runs;
using Eden.Server.Domain;
using Microsoft.Extensions.Caching.Memory;

namespace Eden.Server.Api.Services;

/// <summary>The leaderboards (section 11.1 of the server design): top 50 and the position of the player, even below 50.</summary>
public sealed class BoardService(DatabaseGate gate, LanguageAccess languages, TimeProvider clock, IMemoryCache cache)
{
    private static readonly string[] Modes = ["time_attack", "survival", "boss_rush", "code_fixer"];
    private static readonly TimeSpan CacheFor = TimeSpan.FromSeconds(30);

    public async Task<BoardBody> GetAsync(PlayerRow? player, string mode, string language, int? band, string? scopeText)
    {
        var f = new Dictionary<string, string>();
        if (!Modes.Contains(mode)) f["mode"] = "Use time_attack, survival, boss_rush or code_fixer.";
        var parsed = (scopeText ?? "all").ToLowerInvariant() switch
        {
            "all" => BoardScope.All, "today" => BoardScope.Today, "week" => BoardScope.Week, "friends" => BoardScope.Friends, _ => (BoardScope?)null,
        };
        if (parsed is null) f["scope"] = "Use all, today, week or friends.";
        if (mode == "time_attack" && band is not (>= 1 and <= 3)) f["band"] = "Time Attack has the bands 1 to 3.";
        else if (mode != "time_attack" && band is not (null or 0)) f["band"] = "Only Time Attack has bands.";
        if (f.Count > 0) throw ApiException.Validation("The request was refused.", f);
        var scope = parsed!.Value;
        if (scope == BoardScope.Friends && player is null) throw new ApiException(new(401, PlayerErrorCodes.UnknownKey, "The board of friends needs the key of a player."));

        var code = await languages.RequireAsync(language);
        var theBand = mode == "time_attack" ? band!.Value : 0;
        var today = BangkokTime.Today(clock);
        DateTimeOffset? from = scope switch
        {
            BoardScope.Today => BangkokTime.DayStart(today),
            BoardScope.Week => BangkokTime.DayStart(BangkokTime.WeekStart(today)),
            _ => null,
        };
        var store = new BoardStore(gate.Require());
        var me = player?.Id ?? Guid.Empty;

        // the top 50 is kept for 30 seconds, so a busy board costs one query every 30 seconds and not one for each viewer; the board of friends is for one player
        List<BoardRow> top;
        if (scope == BoardScope.Friends) top = await store.RowsAsync(mode, code, theBand, scope, me, from, false);
        else
        {
            // 200 players that ask for the same board in the same moment make (nearly always) ONE query: the others wait for it (the load test showed the stampede without this)
            var lazy = cache.GetOrCreate($"board|{mode}|{code}|{theBand}|{scope}|{today:yyyy-MM-dd}", entry =>
            {
                entry.AbsoluteExpirationRelativeToNow = CacheFor;
                return new Lazy<Task<List<BoardRow>>>(() => store.RowsAsync(mode, code, theBand, scope, me, from, false), LazyThreadSafetyMode.ExecutionAndPublication);
            })!;
            try { top = await lazy.Value; }
            catch { cache.Remove($"board|{mode}|{code}|{theBand}|{scope}|{today:yyyy-MM-dd}"); throw; }   // a failure is not kept for 30 seconds
        }

        var mine = player is null ? null : top.FirstOrDefault(r => r.PlayerId == me) ?? (await store.RowsAsync(mode, code, theBand, scope, me, from, true)).FirstOrDefault();
        var survival = mode == "survival";
        return new BoardBody(mode, code, theBand, scope.ToString().ToLowerInvariant(),
            top.Select(r => Entry(r, survival)).ToList(), mine is null ? null : new BoardMeBody(mine.Position, Score(mine.Score, survival), Answers(mine.Score, survival)));
    }

    // Survival keeps the number of answers first and the points second in one number (answers x 1,000,000 + points)
    private static int Score(int stored, bool survival) => survival ? stored % 1_000_000 : stored;
    private static int? Answers(int stored, bool survival) => survival ? stored / 1_000_000 : null;
    private static BoardEntryBody Entry(BoardRow r, bool survival) => new(r.Position, r.Name, r.Level, Score(r.Score, survival), Answers(r.Score, survival), null);
}
