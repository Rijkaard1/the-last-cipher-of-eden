using System.Text.Json;
using Eden.Server.Data;
using Eden.Server.Domain;
using Microsoft.AspNetCore.Http.Json;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Services;

/// <summary>
/// POST /sync: up to 20 lines of the outbox of the game in one call, in order (section 10 of the server design). Each line is its own piece of work: a line that
/// is refused for a reason of its own does not stop the next lines; a failure of the server stops the batch (the game sends the rest later).
/// </summary>
public sealed class SyncService(RunService runs, ProfileService profile, ShopService shop, PlayerService players, IOptions<JsonOptions> json, ILogger<SyncService> log)
{
    public const int MaxLines = 20;

    public async Task<SyncResponse> RunAsync(PlayerRow player, SyncRequest request)
    {
        if (request.Items is null || request.Items.Count == 0)
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["items"] = "Send 1 to " + MaxLines + " lines." });
        if (request.Items.Count > MaxLines)
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["items"] = "At most " + MaxLines + " lines." });

        var results = new List<SyncLineResult>();
        foreach (var item in request.Items)
        {
            try
            {
                results.Add(await OneAsync(player, item));
            }
            catch (ApiException e) when (e.Problem.Status < 500)
            {
                results.Add(new SyncLineResult(item.OutboxId, "rejected", e.Problem.Code, null));   // this line will never be accepted: the game drops it
            }
            catch (Exception e) when (e is not OperationCanceledException)
            {
                log.LogWarning(e, "A line of the outbox failed ({Kind})", item.Kind);
                results.Add(new SyncLineResult(item.OutboxId, "retry", ErrorCodes.ServerError, null));
                break;   // the lines after it wait: their order matters
            }
            if (results[^1].Status == "retry") break;
        }
        return new SyncResponse(results, await players.ReloadAsync(player.Id));
    }

    private async Task<SyncLineResult> OneAsync(PlayerRow player, SyncItem item)
    {
        var options = json.Value.SerializerOptions;
        switch (item.Kind)
        {
            case "run":
            {
                var run = Read<RunSubmission>(item.Payload, options);
                var (body, _) = await runs.SubmitAsync(player, run);
                return new SyncLineResult(item.OutboxId, "done", null, body);   // verified and rejected are both final
            }
            case "save":
            {
                var save = Read<SavePayload>(item.Payload, options);
                if (save.Language is null) throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["language"] = "This field is required." });
                var (body, stored) = await profile.PutSaveAsync(player, save.Language, save);
                return new SyncLineResult(item.OutboxId, stored ? "done" : "conflict", stored ? null : "newer_save", body);
            }
            case "purchase":
            {
                // an order that the shop refuses (not enough coins, too many of an item) is refused for good: the game takes the item back and tells the player
                var purchase = Read<PurchaseRequest>(item.Payload, options);
                var (body, _) = await shop.BuyAsync(player, purchase);
                return new SyncLineResult(item.OutboxId, "done", null, body);
            }
            default:
                throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["kind"] = "Use run, save or purchase." });
        }
    }

    private static T Read<T>(JsonElement payload, JsonSerializerOptions options) where T : class
    {
        try { return payload.Deserialize<T>(options) ?? throw new JsonException("empty"); }
        catch (JsonException)
        {
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["payload"] = "The payload could not be read." });
        }
    }
}
