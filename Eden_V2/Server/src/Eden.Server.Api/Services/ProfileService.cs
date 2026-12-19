using System.Text;
using System.Text.Json;
using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Content;
using Eden.Server.Data.Runs;
using Eden.Server.Domain;

namespace Eden.Server.Api.Services;

/// <summary>The pages of the profile: run history, statistics, inventory and the cloud saves of the Story.</summary>
public sealed class ProfileService(DatabaseGate gate, TimeProvider clock)
{
    private const int PageSize = 20;
    private const int MaxStateBytes = 16 * 1024;

    private RunStore Runs => new(gate.Require());
    private ProfileStore Profile => new(gate.Require());

    // ---- history -------------------------------------------------------------------------------------------------------------
    public async Task<HistoryPage> HistoryAsync(PlayerRow player, string? cursor)
    {
        DateTimeOffset? beforeStarted = null;
        Guid? beforeId = null;
        if (!string.IsNullOrEmpty(cursor))
        {
            try
            {
                var parts = Encoding.UTF8.GetString(Convert.FromBase64String(cursor.Replace('-', '+').Replace('_', '/').PadRight((cursor.Length + 3) / 4 * 4, '='))).Split('|');
                beforeStarted = new DateTimeOffset(long.Parse(parts[0]), TimeSpan.Zero);
                beforeId = Guid.Parse(parts[1]);
            }
            catch (Exception e) when (e is FormatException or IndexOutOfRangeException or ArgumentOutOfRangeException)
            {
                throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["cursor"] = "Use the nextCursor of the page before." });
            }
        }

        var rows = await Runs.HistoryAsync(player.Id, beforeStarted, beforeId, PageSize + 1);
        var more = rows.Count > PageSize;
        if (more) rows.RemoveAt(PageSize);
        string? next = null;
        if (more)
        {
            var last = rows[^1];
            next = Convert.ToBase64String(Encoding.UTF8.GetBytes($"{last.StartedAt.UtcTicks}|{last.Id}")).Replace('+', '-').Replace('/', '_').TrimEnd('=');
        }
        return new HistoryPage(rows.Select(r => new RunSummaryBody(r.Id, r.Mode, r.Language, r.Result, r.Score, r.FinishedAt, r.Verified)).ToList(), next);
    }

    // ---- statistics and inventory -------------------------------------------------------------------------------------------------
    public async Task<StatsBody> StatsAsync(PlayerRow player, string? language)
    {
        if (language is null || !ContentCatalog.LanguageCodes.Contains(language))
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["language"] = "Give a language, for example python." });
        var topics = await Profile.TopicStatsAsync(player.Id, language);
        return new StatsBody(language, topics.Select(t => new TopicStatBody(t.Topic, t.Answered, t.Correct, t.AccuracyPercent ?? 0, t.AverageSeconds ?? 0)).ToList(),
            await Profile.WeakestTopicAsync(player.Id, language));
    }

    public async Task<IReadOnlyList<InventoryBody>> InventoryAsync(PlayerRow player) =>
        (await Profile.InventoryAsync(player.Id)).Select(i => new InventoryBody(i.ItemCode, i.Kind, i.Quantity)).ToList();

    // ---- saves -------------------------------------------------------------------------------------------------------------------
    private static SaveBody ToBody(SaveRow r) => new(r.Language, r.RegionId, r.Bugs, JsonDocument.Parse(r.StateJson).RootElement.Clone(), r.UpdatedAt);

    public async Task<IReadOnlyList<SaveBody>> SavesAsync(PlayerRow player) => (await Profile.SavesAsync(player.Id)).Select(ToBody).ToList();

    public async Task<SaveBody> GetSaveAsync(PlayerRow player, string language)
    {
        CheckLanguage(language);
        var row = await Profile.SaveAsync(player.Id, language.ToLowerInvariant()) ?? throw ApiException.NotFound("There is no save for this language.");
        return ToBody(row);
    }

    /// <summary>Stores the save. Returns the save of the server and false when the server holds a newer one (the game then asks the player which to keep).</summary>
    public async Task<(SaveBody Save, bool Stored)> PutSaveAsync(PlayerRow player, string language, SavePayload p)
    {
        CheckLanguage(language);
        var f = new Dictionary<string, string>();
        if (p.Language is not null && !string.Equals(p.Language, language, StringComparison.OrdinalIgnoreCase)) f["language"] = "The language must be the one of the address.";
        if (p.RegionId is null or < 0 or > 7) f["regionId"] = "Use 0 to 7.";
        if (p.Bugs is null or < 0 or > 4) f["bugs"] = "Use 0 to 4 (a save is made at a camp).";
        if (p.State.ValueKind != JsonValueKind.Object) f["state"] = "The state must be a JSON object.";
        else if (Encoding.UTF8.GetByteCount(p.State.GetRawText()) > MaxStateBytes) f["state"] = "The state may have at most 16 KB.";
        if (p.UpdatedAt is null) f["updatedAt"] = "This field is required.";
        if (f.Count > 0) throw ApiException.Validation("The request was refused.", f);

        // a clock that is ahead must not make the save win for ever
        var now = clock.GetUtcNow();
        var updated = p.UpdatedAt!.Value > now.AddMinutes(5) ? now : p.UpdatedAt.Value;
        var row = new SaveRow { Language = language.ToLowerInvariant(), RegionId = p.RegionId!.Value, Bugs = p.Bugs!.Value, StateJson = p.State.GetRawText(), UpdatedAt = updated };
        var newer = await Profile.PutSaveAsync(player.Id, row);
        return newer is null ? (ToBody(row), true) : (ToBody(newer), false);
    }

    private static void CheckLanguage(string language)
    {
        if (!ContentCatalog.LanguageCodes.Contains(language.ToLowerInvariant())) throw ApiException.NotFound("This language is not known.");
    }
}
